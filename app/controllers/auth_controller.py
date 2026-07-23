"""
app/controllers/auth_controller.py — Controlador de Autenticación
==================================================================
Maneja la lógica de negocio relacionada con el login y el registro de usuarios.

Responsabilidades de este controlador:
    1. Verificar credenciales de login contra la base de datos
    2. Crear y destruir la sesión del usuario
    3. Registrar nuevos usuarios con validación de duplicados
    4. Preparar mensajes de retroalimentación (flash)

Flujo MVC para el login:
    [Navegador] → POST /login
        → [Ruta auth_routes.py] recibe la petición
            → [auth_controller.py] valida credenciales (este archivo)
                → [Modelo Usuario] consulta la BD
            → Redirige al navegador según resultado
"""

from flask import session, flash, redirect, url_for
from sqlalchemy.exc import IntegrityError
from app.models.usuario import Usuario
from app.extensions import db


def login_usuario(nombre_usuario: str, password_plano: str):
    """
    Verifica las credenciales y crea la sesión si son correctas.

    Proceso:
    --------
    1. Busca en la BD un usuario con el username dado.
    2. Verifica que la contraseña coincida con el hash guardado.
    3. Si es correcto: guarda los datos del usuario en la sesión de Flask.
    4. Si es incorrecto: muestra un mensaje de error.

    ¿Por qué guardar datos en session?
    ------------------------------------
    Flask session es como un "carnet de identificación" temporal.
    Cada vez que el navegador hace una petición, envía este carnet
    para que Flask sepa quién está conectado.

    Args:
        nombre_usuario (str): El username ingresado en el formulario.
        password_plano (str): La contraseña en texto plano ingresada.

    Returns:
        redirect: Redirige a /productos si el login es exitoso.
        None: Si el login falla (la función retorna None y la ruta
              se encarga de volver a mostrar el formulario).
    """
    # Buscar el usuario en la base de datos por su username
    # .filter_by() es equivalente a WHERE usuario = nombre_usuario
    usuario = Usuario.query.filter_by(usuario=nombre_usuario).first()

    # Verificar que el usuario exista Y que la contraseña sea correcta
    if usuario and usuario.check_password(password_plano):
        # Guardar datos esenciales en la sesión (NO guardar la contraseña)
        session["usuario_id"] = usuario.id
        session["usuario"]    = usuario.usuario
        session["nombre"]     = usuario.nombre
        session["rol"]        = usuario.rol

        flash(f"¡Bienvenido, {usuario.nombre}!", "success")
        return redirect(url_for("productos.lista"))

    # Si llegamos aquí, las credenciales son incorrectas
    flash("Usuario o contraseña incorrectos.", "danger")
    return None


def registrar_usuario(nombre: str, nombre_usuario: str, password_plano: str):
    """
    Crea un nuevo usuario con rol 'aprendiz' en la base de datos.

    Proceso:
    --------
    1. Crea un nuevo objeto Usuario con los datos del formulario.
    2. Usa set_password() para hashear la contraseña (nunca texto plano).
    3. Intenta guardarlo en la BD.
    4. Si el username ya existe (violación de UNIQUE), SQLAlchemy lanza
       IntegrityError, que capturamos para mostrar un mensaje apropiado.

    Args:
        nombre (str): Nombre completo del nuevo usuario.
        nombre_usuario (str): Username único para el login.
        password_plano (str): Contraseña en texto plano (se hashea antes de guardar).

    Returns:
        redirect: Redirige al login si el registro fue exitoso.
        None: Si el registro falla (username duplicado).
    """
    # Crear el nuevo objeto de usuario
    nuevo_usuario = Usuario(
        nombre=nombre,
        usuario=nombre_usuario,
        rol="aprendiz"          # Los usuarios registrados son siempre aprendices
    )

    # Hashear la contraseña antes de guardarla (nunca texto plano)
    nuevo_usuario.set_password(password_plano)

    try:
        # Agregar a la sesión de SQLAlchemy y confirmar
        db.session.add(nuevo_usuario)
        db.session.commit()

        flash("Registro exitoso. Ya puedes iniciar sesión.", "success")
        return redirect(url_for("auth.login"))

    except IntegrityError:
        # Si el username ya existe, SQLAlchemy lanza IntegrityError
        # Revertimos la transacción fallida para limpiar el estado de la sesión
        db.session.rollback()
        flash("Ese nombre de usuario ya existe. Elige otro.", "danger")
        return None


def cerrar_sesion():
    session.clear()
    flash("Sesión cerrada correctamente.", "info")
    return redirect(url_for("auth.login"))

def actualizar_perfil(nombre: str, password_plano: str):
    usuario_id = session.get("usuario_id")
    usuario = Usuario.query.get(usuario_id)
    
    if not usuario:
        flash("Usuario no encontrado.", "danger")
        return redirect(url_for("auth.login"))
        
    usuario.nombre = nombre
    if password_plano:
        usuario.set_password(password_plano)
        
    try:
        db.session.commit()
        session["nombre"] = usuario.nombre
        flash("Perfil actualizado correctamente.", "success")
    except Exception as e:
        db.session.rollback()
        flash("Error al actualizar el perfil.", "danger")
        
    return redirect(url_for("auth.perfil"))
