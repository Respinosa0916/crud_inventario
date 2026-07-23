"""
app/routes/admin_routes.py — Rutas de Administración
======================================================
Define las rutas exclusivas para el rol de administrador:
    GET /auditoria   → Muestra el log de auditoría con filtros
    GET /usuarios    → Muestra la lista de todos los usuarios

Estas rutas tienen una doble protección:
    1. @login_requerido  → El usuario debe estar autenticado
    2. Verificación de rol en el controlador → El usuario debe ser 'admin'

Esto implementa el principio de defensa en profundidad (defense in depth):
múltiples capas de verificación de seguridad.
"""

from flask import Blueprint, render_template, request
from app.utils.auth import login_requerido
from app.controllers.admin_controller import listar_auditoria, listar_usuarios

# Blueprint de administración sin prefijo de URL
# Las rutas quedan: /auditoria y /usuarios (sin /admin/)
# Esto mantiene la misma URL que tenía el proyecto original
admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/auditoria")
@login_requerido
def auditoria():
    """
    Vista de auditoría — Solo accesible para administradores.

    Permite filtrar el log de acciones por:
        - usuario_id: ver solo las acciones de un aprendiz específico
        - accion: filtrar por tipo (CREAR, EDITAR o ELIMINAR)

    Los filtros se pasan como query parameters (?usuario_id=3&accion=CREAR).
    """
    filtro_usuario = request.args.get("usuario_id", "")
    filtro_accion  = request.args.get("accion", "")

    registros, usuarios, error_redirect = listar_auditoria(
        filtro_usuario, filtro_accion
    )

    # Si el controlador devolvió error (no es admin), redirigir
    if error_redirect:
        return error_redirect

    return render_template(
        "admin/auditoria.html",
        registros=registros,
        usuarios=usuarios,
        filtro_usuario=filtro_usuario,
        filtro_accion=filtro_accion
    )


@admin_bp.route("/usuarios")
@login_requerido
def usuarios():
    """
    Vista de usuarios — Solo accesible para administradores.

    Muestra todos los usuarios registrados en el sistema con su rol y fecha.
    El administrador puede ver quiénes son los aprendices registrados.
    """
    usuarios_lista, error_redirect = listar_usuarios()

    if error_redirect:
        return error_redirect

    return render_template("admin/usuarios.html", usuarios=usuarios_lista)
