"""
app/utils/auth.py — Utilidades de autenticación
================================================
Contiene el decorador de protección de rutas y la función de hash.

¿Qué es un decorador Python?
-----------------------------
Un decorador es una función que envuelve a otra función para
modificar su comportamiento sin cambiar su código interno.

Sintaxis:
    @login_requerido
    def mi_ruta():
        ...

Es equivalente a escribir:
    def mi_ruta():
        ...
    mi_ruta = login_requerido(mi_ruta)

¿Por qué separar esto en utils/auth.py?
----------------------------------------
Principio DRY (Don't Repeat Yourself): el decorador se usa en MÚLTIPLES
rutas de diferentes módulos. Al definirlo aquí, se importa desde un único lugar.

Principio SRP (Single Responsibility Principle): este archivo solo maneja
la lógica de autenticación/autorización, no rutas ni modelos.
"""

import hashlib
from functools import wraps
from flask import session, redirect, url_for, flash


def login_requerido(f):
    """
    Decorador que protege rutas que requieren autenticación.

    ¿Cómo funciona?
    ---------------
    1. El usuario intenta acceder a una ruta protegida (ej: /productos).
    2. Este decorador intercepta la solicitud ANTES de ejecutar la ruta.
    3. Verifica si 'usuario_id' existe en la sesión de Flask.
    4. Si no existe → redirige al login con un mensaje de advertencia.
    5. Si existe → ejecuta la función original normalmente.

    El objeto 'session' de Flask guarda datos del usuario entre peticiones
    usando una cookie firmada con la SECRET_KEY.

    Args:
        f: La función de la ruta que se está decorando.

    Returns:
        wrapper: La función envuelta con la verificación de sesión.

    Uso:
        @login_requerido
        def mi_ruta_protegida():
            return "Solo usuarios logueados ven esto"
    """
    @wraps(f)
    def wrapper(*args, **kwargs):
        # Verificar si hay una sesión activa
        if "usuario_id" not in session:
            flash("Debes iniciar sesión para acceder.", "warning")
            return redirect(url_for("auth.login"))
        # Si hay sesión, ejecutar la función original con sus argumentos
        return f(*args, **kwargs)
    return wrapper


def hash_password(password_plano: str) -> str:
    """
    Convierte una contraseña en texto plano a su hash SHA-256.

    SHA-256 es un algoritmo de hash criptográfico que:
    - Siempre produce una cadena de 64 caracteres hexadecimales
    - Es determinístico: la misma entrada siempre produce la misma salida
    - Es unidireccional: no se puede "deshacer" el hash para obtener la contraseña
    - Pequeños cambios en la entrada producen salidas completamente diferentes

    Por qué usamos SHA-256:
    -------------------------
    Nunca guardamos contraseñas en texto plano. Si la base de datos es
    comprometida, el atacante solo ve hashes, no contraseñas reales.

    En producción real se usaría bcrypt o argon2 (más seguros),
    pero SHA-256 es suficiente para este contexto educativo.

    Args:
        password_plano (str): La contraseña en texto plano.

    Returns:
        str: Hash SHA-256 en formato hexadecimal (64 caracteres).

    Ejemplo:
        hash_password("admin123")
        → "240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9"
    """
    return hashlib.sha256(password_plano.encode()).hexdigest()
