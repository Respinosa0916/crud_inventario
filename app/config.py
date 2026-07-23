"""
config.py — Configuración centralizada del proyecto
=====================================================
Archivo que concentra TODA la configuración de la aplicación en un solo lugar.

¿Por qué usar una clase Config?
- Principio de Responsabilidad Única (SRP): un archivo, un propósito.
- Facilita cambiar la configuración sin tocar el código de la aplicación.
- Permite tener múltiples entornos (Development, Testing, Production).
- Evita valores hardcodeados dispersos por el código.

Patrón utilizado: Clase de configuración de Flask (estándar oficial).
"""

import os

# Obtenemos la ruta absoluta de la carpeta donde vive este archivo (app/).
# Esto es importante para construir la ruta a la base de datos de forma
# independiente al sistema operativo (Windows / Linux / macOS).
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """
    Clase de configuración principal de la aplicación Flask.

    Flask lee estas variables automáticamente cuando se llama a:
        app.config.from_object(Config)

    Atributos de clase:
    --------------------
    SECRET_KEY : str
        Clave secreta usada para cifrar la sesión del usuario.
        En producción debe ser una cadena aleatoria larga y guardarse
        en una variable de entorno, no en el código fuente.

    SQLALCHEMY_DATABASE_URI : str
        Cadena de conexión a la base de datos.
        Formato SQLite: 'sqlite:///ruta/al/archivo.db'
        Flask-SQLAlchemy usará este valor para conectarse automáticamente.

    SQLALCHEMY_TRACK_MODIFICATIONS : bool
        Desactiva el sistema de seguimiento de modificaciones de SQLAlchemy.
        Se establece en False para mejorar el rendimiento y evitar advertencias.
    """

    # -------------------------------------------------------------------------
    # Seguridad: clave secreta para firmar las cookies de sesión
    # -------------------------------------------------------------------------
    # En un proyecto real, esto se cargaría desde una variable de entorno:
    # SECRET_KEY = os.environ.get("SECRET_KEY", "valor_por_defecto")
    SECRET_KEY = "clave_secreta_crud_inventario_2024"

    # -------------------------------------------------------------------------
    # Base de datos: SQLite almacenada dentro de app/database/
    # -------------------------------------------------------------------------
    # os.path.join construye la ruta correctamente en cualquier sistema operativo.
    # BASE_DIR apunta a la carpeta app/, entonces:
    #   app/ + database/ + database.db = app/database/database.db
    SQLALCHEMY_DATABASE_URI = (
        "sqlite:///" + os.path.join(BASE_DIR, "database", "database.db")
    )

    # Desactivar el sistema de eventos de SQLAlchemy (innecesario para este proyecto)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
