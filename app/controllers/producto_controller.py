"""
app/controllers/producto_controller.py — Controlador de Productos
=================================================================
Maneja toda la lógica de negocio del CRUD de productos.

CRUD es el acrónimo de las 4 operaciones básicas sobre datos:
    C - Create  (Crear)   → crear_producto()
    R - Read    (Leer)    → listar_productos()
    U - Update  (Editar)  → editar_producto()
    D - Delete  (Eliminar)→ eliminar_producto()

Flujo MVC completo (ejemplo para CREATE):
    1. Usuario llena el formulario y hace POST a /productos/nuevo
    2. La ruta (producto_routes.py) recibe la petición HTTP
    3. La ruta llama a crear_producto() (este archivo)
    4. El controlador valida los datos y crea el objeto Producto
    5. El controlador guarda en BD via SQLAlchemy
    6. El controlador registra en auditoría
    7. El controlador redirige al listado con un mensaje flash
"""

from flask import session, flash, redirect, url_for, render_template, request, jsonify
from app.extensions import db
from app.models.producto import Producto
from app.models.usuario import Usuario
from app.models.categoria import Categoria
from app.utils.auditoria import registrar_auditoria
from app.models.auditoria import Auditoria

def listar_productos(busqueda: str = "", categoria: str = ""):
    query = Producto.query.join(
        Usuario,
        Producto.creado_por == Usuario.id
    )

    if session.get("rol") != "admin":
        query = query.filter(Producto.creado_por == session["usuario_id"])

    if busqueda:
        patron = f"%{busqueda}%"
        query = query.filter(
            (Producto.nombre.ilike(patron)) |
            (Producto.descripcion.ilike(patron))
        )

    if categoria:
        query = query.filter(Producto.categoria == categoria)

    productos_lista = query.order_by(Producto.fecha_creacion.desc()).all()

    todas_categorias = Categoria.query.order_by(Categoria.nombre.asc()).all()
    categorias_lista = [c.nombre for c in todas_categorias]

    return productos_lista, categorias_lista


def crear_producto(nombre: str, descripcion: str, precio: float,
                   cantidad: int, categoria: str):
    """
    Crea un nuevo producto en la base de datos y registra la acción en auditoría.

    Args:
        nombre (str): Nombre del producto. Requerido.
        descripcion (str): Descripción del producto. Puede estar vacía.
        precio (float): Precio del producto. Mínimo 0.
        cantidad (int): Cantidad en stock. Mínimo 0.
        categoria (str): Categoría del producto. Puede estar vacía.

    Returns:
        redirect: Redirige al listado de productos con mensaje de éxito.
    """
    # Crear el objeto Producto con los datos recibidos
    nuevo_producto = Producto(
        nombre=nombre,
        descripcion=descripcion if descripcion else None,
        precio=precio,
        cantidad=cantidad,
        categoria=categoria if categoria else None,
        creado_por=session["usuario_id"]    # El usuario actual es el creador
    )

    # Guardar en la base de datos
    db.session.add(nuevo_producto)
    db.session.commit()

    # Registrar la acción en el log de auditoría
    registrar_auditoria(
        usuario_id=session["usuario_id"],
        accion=Auditoria.ACCION_CREAR,
        tabla="productos",
        registro_id=nuevo_producto.id,
        detalle=(
            f"Creó producto '{nombre}' | "
            f"Precio: ${precio:.2f} | "
            f"Cantidad: {cantidad} | "
            f"Categoría: {categoria or 'Sin categoría'}"
        )
    )

    flash(f"Producto '{nombre}' creado exitosamente.", "success")
    return redirect(url_for("productos.lista"))


def obtener_producto_para_editar(producto_id: int):
    """
    Busca un producto por ID y verifica que el usuario tenga permiso para editarlo.

    Reglas de acceso:
    -----------------
    - ADMIN: puede editar cualquier producto.
    - APRENDIZ: solo puede editar sus propios productos.

    Args:
        producto_id (int): ID del producto a editar.

    Returns:
        Producto: El objeto Producto si existe y el usuario tiene permiso.
        redirect: Redirección con error si no existe o sin permisos.
    """
    # get_or_404 busca por clave primaria; si no existe, Flask lanza error 404
    producto = Producto.query.get(producto_id)

    if not producto:
        flash("Producto no encontrado.", "danger")
        return None, redirect(url_for("productos.lista"))

    # Verificar permisos: solo el creador o un admin puede editar
    es_admin = session.get("rol") == "admin"
    es_creador = producto.creado_por == session["usuario_id"]

    if not es_admin and not es_creador:
        flash("No tienes permiso para editar este producto.", "danger")
        return None, redirect(url_for("productos.lista"))

    return producto, None


def editar_producto(producto_id: int, nombre: str, descripcion: str,
                    precio: float, cantidad: int, categoria: str):
    """
    Actualiza los datos de un producto existente y registra el cambio en auditoría.

    Nota sobre SQLAlchemy:
    ----------------------
    No necesitamos escribir UPDATE SQL manualmente. SQLAlchemy detecta
    automáticamente que el objeto fue modificado y genera el UPDATE
    cuando se llama a db.session.commit().

    Args:
        producto_id (int): ID del producto a editar.
        nombre, descripcion, precio, cantidad, categoria: Nuevos valores.

    Returns:
        redirect: Al listado con mensaje de éxito o error.
    """
    producto, error_redirect = obtener_producto_para_editar(producto_id)
    if error_redirect:
        return error_redirect

    # Guardar nombre anterior para el registro de auditoría
    nombre_anterior = producto.nombre

    # Actualizar los atributos del objeto (SQLAlchemy detecta los cambios)
    producto.nombre       = nombre
    producto.descripcion  = descripcion if descripcion else None
    producto.precio       = precio
    producto.cantidad     = cantidad
    producto.categoria    = categoria if categoria else None

    # Confirmar los cambios en la base de datos
    db.session.commit()

    # Registrar la edición con detalle de cambios para el instructor
    registrar_auditoria(
        usuario_id=session["usuario_id"],
        accion=Auditoria.ACCION_EDITAR,
        tabla="productos",
        registro_id=producto_id,
        detalle=(
            f"Editó producto ID {producto_id} "
            f"(antes: '{nombre_anterior}' → ahora: '{nombre}') | "
            f"Precio: ${precio:.2f} | "
            f"Cantidad: {cantidad} | "
            f"Categoría: {categoria or 'Sin categoría'}"
        )
    )

    flash(f"Producto '{nombre}' actualizado correctamente.", "success")
    return redirect(url_for("productos.lista"))


def eliminar_producto(producto_id: int):
    """
    Elimina un producto de la base de datos y registra la eliminación en auditoría.

    Nota de seguridad:
    ------------------
    Esta función solo debe ser llamada desde una ruta que acepta POST,
    nunca desde GET. Esto previene que un enlace (GET) elimine datos
    accidentalmente o por ataques CSRF de terceros.

    Args:
        producto_id (int): ID del producto a eliminar.

    Returns:
        redirect: Al listado con mensaje de éxito o error.
    """
    producto = Producto.query.get(producto_id)

    if not producto:
        flash("Producto no encontrado.", "danger")
        return redirect(url_for("productos.lista"))

    # Verificar permisos
    es_admin  = session.get("rol") == "admin"
    es_creador = producto.creado_por == session["usuario_id"]

    if not es_admin and not es_creador:
        flash("No tienes permiso para eliminar este producto.", "danger")
        return redirect(url_for("productos.lista"))

    # Guardar datos para el registro de auditoría ANTES de eliminar
    nombre_eliminado = producto.nombre
    precio_eliminado = producto.precio
    cantidad_eliminada = producto.cantidad

    # Eliminar el objeto de la base de datos
    db.session.delete(producto)
    db.session.commit()

    # Registrar la eliminación (el producto ya no existe en la BD)
    registrar_auditoria(
        usuario_id=session["usuario_id"],
        accion=Auditoria.ACCION_ELIMINAR,
        tabla="productos",
        registro_id=producto_id,
        detalle=(
            f"Eliminó producto '{nombre_eliminado}' (ID: {producto_id}) | "
            f"Precio: ${precio_eliminado:.2f} | "
            f"Cantidad: {cantidad_eliminada}"
        )
    )

    flash(f"Producto '{nombre_eliminado}' eliminado.", "warning")
    return redirect(url_for("productos.lista"))

def editar_categoria_ctrl(viejo_nombre: str, nuevo_nombre: str):
    if not viejo_nombre or not nuevo_nombre:
        flash("Nombres de categoría inválidos.", "danger")
        return redirect(url_for("productos.lista"))

    categoria = Categoria.query.filter_by(nombre=viejo_nombre).first()
    if not categoria:
        flash("Categoría no encontrada.", "danger")
        return redirect(url_for("productos.lista"))

    # Check if the new name already exists
    if Categoria.query.filter_by(nombre=nuevo_nombre).first():
        flash("Ya existe una categoría con ese nombre.", "warning")
        return redirect(url_for("productos.lista"))

    categoria.nombre = nuevo_nombre
    
    # Update all products with this category
    Producto.query.filter_by(categoria=viejo_nombre).update({"categoria": nuevo_nombre})
    
    db.session.commit()
    
    registrar_auditoria(
        usuario_id=session["usuario_id"],
        accion=Auditoria.ACCION_EDITAR,
        tabla="categorias",
        registro_id=categoria.id,
        detalle=f"Editó categoría '{viejo_nombre}' a '{nuevo_nombre}'"
    )

    flash(f"Categoría '{viejo_nombre}' actualizada a '{nuevo_nombre}'.", "success")
    return redirect(url_for("productos.lista"))

def eliminar_categoria_ctrl(nombre_categoria: str):
    categoria = Categoria.query.filter_by(nombre=nombre_categoria).first()
    if not categoria:
        flash("Categoría no encontrada.", "danger")
        return redirect(url_for("productos.lista"))

    cat_id = categoria.id
    db.session.delete(categoria)
    
    # Set to None for products that had this category
    Producto.query.filter_by(categoria=nombre_categoria).update({"categoria": None})
    
    db.session.commit()
    
    registrar_auditoria(
        usuario_id=session["usuario_id"],
        accion=Auditoria.ACCION_ELIMINAR,
        tabla="categorias",
        registro_id=cat_id,
        detalle=f"Eliminó categoría '{nombre_categoria}'"
    )

    flash(f"Categoría '{nombre_categoria}' eliminada.", "success")
    return redirect(url_for("productos.lista"))
