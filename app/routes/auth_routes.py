"""
app/routes/auth_routes.py — Rutas de Autenticación
====================================================
Define las rutas HTTP para el sistema de autenticación:
    GET  /           → Redirige al login o al listado según sesión
    GET  /login      → Muestra el formulario de login
    POST /login      → Procesa las credenciales
    GET  /registro   → Muestra el formulario de registro
    POST /registro   → Crea un nuevo usuario
    GET  /logout     → Cierra la sesión

¿Por qué separar rutas de controladores?
-----------------------------------------
Las RUTAS solo definen:
    - ¿Qué URL responde? (el decorador @blueprint.route)
    - ¿Qué métodos HTTP acepta? (GET, POST)
    - ¿Cómo obtiene los datos del formulario? (request.form)
    - ¿Qué renderizar? (render_template)

Los CONTROLADORES hacen el trabajo real:
    - Validar credenciales
    - Interactuar con la base de datos
    - Gestionar la sesión
    - Generar mensajes flash

Esta separación cumple el principio SRP: cada archivo tiene UNA razón para cambiar.
"""

from flask import Blueprint, render_template, request, redirect, url_for, session
from app.controllers.auth_controller import login_usuario, registrar_usuario, cerrar_sesion

# Crear el Blueprint de autenticación
# Parámetros:
#   "auth"      → nombre interno del blueprint (usado en url_for: "auth.login")
#   __name__    → Python usa esto para encontrar las plantillas y recursos
auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/")
def index():
    """
    Ruta raíz — Página de inicio.

    Comportamiento:
        - Si el usuario ya tiene sesión activa → redirige a /productos
        - Si no tiene sesión → redirige al login

    No renderiza contenido propio; solo actúa como puerta de entrada inteligente.
    """
    if "usuario_id" in session:
        return redirect(url_for("productos.lista"))
    return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """
    Ruta de login — Muestra el formulario y procesa las credenciales.

    GET  → Muestra el formulario de login (login.html)
    POST → Extrae los datos del formulario y delega al controlador

    request.form es un diccionario que contiene los datos del formulario HTML.
    .strip() elimina espacios al inicio y al final que el usuario pudo escribir.
    """
    if request.method == "POST":
        nombre_usuario = request.form["usuario"].strip()
        password_plano = request.form["password"]

        # Delegar la lógica al controlador
        resultado = login_usuario(nombre_usuario, password_plano)

        # Si el controlador retornó una redirección, la seguimos
        if resultado:
            return resultado

    # GET o login fallido: mostrar el formulario
    return render_template("auth/login.html")


@auth_bp.route("/registro", methods=["GET", "POST"])
def registro():
    """
    Ruta de registro — Muestra el formulario y crea un nuevo usuario.

    GET  → Muestra el formulario de registro (registro.html)
    POST → Extrae los datos y delega la creación al controlador
    """
    if request.method == "POST":
        nombre         = request.form["nombre"].strip()
        nombre_usuario = request.form["usuario"].strip()
        password_plano = request.form["password"]

        resultado = registrar_usuario(nombre, nombre_usuario, password_plano)

        if resultado:
            return resultado

    return render_template("auth/registro.html")


@auth_bp.route("/logout")
def logout():
    return cerrar_sesion()

from app.utils.auth import login_requerido

@auth_bp.route("/perfil", methods=["GET", "POST"])
@login_requerido
def perfil():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        password = request.form.get("password", "")
        
        from app.controllers.auth_controller import actualizar_perfil
        return actualizar_perfil(nombre, password)
        
    from app.models.usuario import Usuario
    usuario = Usuario.query.get(session.get("usuario_id"))
    return render_template("auth/perfil.html", usuario=usuario)
