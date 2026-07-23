"""
app/controllers/admin_controller.py — Controlador de Administración
====================================================================
Maneja la lógica de negocio para las funciones exclusivas del rol admin:
    - Ver el registro completo de auditoría con filtros
    - Ver la lista de todos los usuarios registrados

Nota sobre autorización:
-------------------------
Aunque el decorador @login_requerido verifica que el usuario esté
autenticado, la verificación de ROL (admin) se hace dentro del controlador.
Esto es correcto: la autenticación va en el middleware (decorador),
la autorización de negocio va en el controlador.
"""

from flask import session, flash, redirect, url_for
from app.models.auditoria import Auditoria
from app.models.usuario import Usuario
from app.extensions import db


def listar_auditoria(filtro_usuario_id: str = "", filtro_accion: str = ""):
    """
    Obtiene todos los registros de auditoría con filtros opcionales.

    Solo puede ser llamada por usuarios con rol 'admin'.

    Lógica de consulta:
    -------------------
    Realiza un JOIN entre auditoria y usuarios para obtener el nombre
    y username del aprendiz que realizó cada acción.

    Se construye la consulta dinámicamente según los filtros activos:
    - filtro_usuario_id: filtra por ID de usuario específico
    - filtro_accion: filtra por tipo de acción (CREAR, EDITAR, ELIMINAR)

    Args:
        filtro_usuario_id (str): ID del usuario a filtrar. Vacío = todos.
        filtro_accion (str): Acción a filtrar. Vacío = todas.

    Returns:
        tuple: (registros, usuarios, error_redirect)
            - registros: Lista de objetos Auditoria con datos del usuario
            - usuarios: Lista de usuarios para el dropdown de filtro
            - error_redirect: Redirección si no es admin, None si es admin
    """
    # Verificar que el usuario sea administrador
    if session.get("rol") != "admin":
        flash("Solo los administradores pueden ver la auditoría.", "danger")
        return None, None, redirect(url_for("productos.lista"))

    # Construir consulta base con JOIN al modelo Usuario
    query = Auditoria.query.join(
        Usuario,
        Auditoria.usuario_id == Usuario.id
    )

    # Aplicar filtro por usuario si se especificó
    if filtro_usuario_id:
        query = query.filter(Auditoria.usuario_id == int(filtro_usuario_id))

    # Aplicar filtro por tipo de acción si se especificó
    if filtro_accion:
        query = query.filter(Auditoria.accion == filtro_accion)

    # Ordenar del registro más reciente al más antiguo
    registros = query.order_by(Auditoria.fecha.desc()).all()

    # Obtener todos los usuarios para el dropdown de filtro (solo para el formulario)
    usuarios = Usuario.query.order_by(Usuario.nombre).all()

    return registros, usuarios, None


def listar_usuarios():
    """
    Obtiene la lista de todos los usuarios registrados en el sistema.

    Solo puede ser llamada por usuarios con rol 'admin'.

    Returns:
        tuple: (usuarios_lista, error_redirect)
            - usuarios_lista: Lista de objetos Usuario ordenados por fecha
            - error_redirect: Redirección si no es admin, None si es admin
    """
    # Verificar rol de administrador
    if session.get("rol") != "admin":
        flash("Acceso denegado. Solo administradores pueden ver los usuarios.", "danger")
        return None, redirect(url_for("productos.lista"))

    # Obtener todos los usuarios ordenados del más reciente al más antiguo
    usuarios_lista = Usuario.query.order_by(
        Usuario.fecha_registro.desc()
    ).all()

    return usuarios_lista, None
