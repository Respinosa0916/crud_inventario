"""
app/routes/producto_routes.py — Rutas CRUD de Productos
=========================================================
Define las rutas HTTP para el sistema de inventario de productos.

Tabla de rutas:
    GET  /productos                  → Lista productos (con filtros opcionales)
    GET  /productos/nuevo            → Muestra formulario vacío
    POST /productos/nuevo            → Crea un nuevo producto
    GET  /productos/editar/<id>      → Muestra formulario con datos existentes
    POST /productos/editar/<id>      → Guarda los cambios del producto
    POST /productos/eliminar/<id>    → Elimina el producto (solo POST, nunca GET)

¿Por qué eliminar solo acepta POST?
--------------------------------------
Si el eliminar aceptara GET, alguien podría enviarle a un admin un enlace
malicioso como: <img src="/productos/eliminar/5"> y el navegador haría
GET automáticamente, eliminando el producto. Con POST esto no es posible.
Este es un principio básico de seguridad web.

Uso del decorador @login_requerido:
-------------------------------------
Todas las rutas de productos están protegidas con @login_requerido,
lo que garantiza que solo usuarios autenticados puedan acceder.
"""

from flask import Blueprint, render_template, request, jsonify
from app.utils.auth import login_requerido
from app.extensions import db
from app.models.categoria import Categoria
from app.controllers.producto_controller import (
    listar_productos,
    crear_producto,
    obtener_producto_para_editar,
    editar_producto,
    eliminar_producto,
)

# Blueprint de productos
# url_prefix="/productos" aplica este prefijo a TODAS las rutas del blueprint
producto_bp = Blueprint("productos", __name__, url_prefix="/productos")


@producto_bp.route("/")
@login_requerido
def lista():
    busqueda  = request.args.get("buscar", "")
    categoria = request.args.get("categoria", "")

    productos_lista, categorias_lista = listar_productos(busqueda, categoria)

    return render_template(
        "productos/lista.html",
        productos=productos_lista,
        categorias=categorias_lista,
        busqueda=busqueda,
        categoria_sel=categoria
    )


@producto_bp.route("/nuevo", methods=["POST"])
@login_requerido
def nuevo():
    # Procesar creación (espera POST normal o AJAX si queremos)
    # Por simplicidad para aprendices, usaremos POST tradicional
    # desde el modal y recargaremos la página.
    nombre      = request.form["nombre"].strip()
    descripcion = request.form["descripcion"].strip()
    precio      = float(request.form["precio"] or 0)
    cantidad    = int(request.form["cantidad"] or 0)
    categoria   = request.form["categoria"].strip()

    return crear_producto(nombre, descripcion, precio, cantidad, categoria)


@producto_bp.route("/editar/<int:producto_id>", methods=["POST"])
@login_requerido
def editar(producto_id):
    nombre      = request.form["nombre"].strip()
    descripcion = request.form["descripcion"].strip()
    precio      = float(request.form["precio"] or 0)
    cantidad    = int(request.form["cantidad"] or 0)
    categoria   = request.form["categoria"].strip()

    return editar_producto(
        producto_id, nombre, descripcion, precio, cantidad, categoria
    )


@producto_bp.route("/eliminar/<int:producto_id>", methods=["POST"])
@login_requerido
def eliminar(producto_id):
    return eliminar_producto(producto_id)


@producto_bp.route("/categorias/crear", methods=["POST"])
@login_requerido
def crear_categoria_ajax():
    """
    Ruta para que el modal cree una categoría vía AJAX usando Fetch.
    Retorna JSON en lugar de redireccionar.
    Solo administradores pueden crear.
    """
    from flask import session
    if session.get("rol") != "admin":
        return jsonify({"success": False, "error": "Solo los administradores pueden crear categorías"}), 403

    data = request.get_json()
    nombre_cat = data.get("nombre", "").strip()
    if nombre_cat:
        # Poner la primera letra en mayúscula y el resto en minúscula
        nombre_cat = nombre_cat.capitalize()
    
    if not nombre_cat:
        return jsonify({"success": False, "error": "El nombre no puede estar vacío"}), 400
        
    existe = Categoria.query.filter_by(nombre=nombre_cat).first()
    if existe:
        return jsonify({"success": False, "error": "La categoría ya existe"}), 400
        
    nueva = Categoria(nombre=nombre_cat)
    db.session.add(nueva)
    db.session.commit()
    
    return jsonify({"success": True, "categoria": nueva.nombre})

@producto_bp.route("/categorias/editar", methods=["POST"])
@login_requerido
def editar_categoria():
    from flask import session, flash, redirect, url_for
    if session.get("rol") != "admin":
        flash("Acceso denegado.", "danger")
        return redirect(url_for("productos.lista"))

    viejo_nombre = request.form.get("viejo_nombre", "").strip()
    nuevo_nombre = request.form.get("nuevo_nombre", "").strip()
    
    if nuevo_nombre:
        nuevo_nombre = nuevo_nombre.capitalize()

    from app.controllers.producto_controller import editar_categoria_ctrl
    return editar_categoria_ctrl(viejo_nombre, nuevo_nombre)

@producto_bp.route("/categorias/eliminar", methods=["POST"])
@login_requerido
def eliminar_categoria():
    from flask import session, flash, redirect, url_for
    if session.get("rol") != "admin":
        flash("Acceso denegado.", "danger")
        return redirect(url_for("productos.lista"))

    nombre_categoria = request.form.get("nombre_categoria", "").strip()

    from app.controllers.producto_controller import eliminar_categoria_ctrl
    return eliminar_categoria_ctrl(nombre_categoria)
