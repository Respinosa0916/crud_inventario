"""
app/__init__.py — Fábrica de la aplicación Flask (Application Factory)
======================================================================
Este es el corazón de la arquitectura del proyecto.

¿Qué es el patrón Application Factory?
-----------------------------------------
En lugar de crear la instancia de Flask directamente (app = Flask(__name__)),
la creamos dentro de una función llamada create_app().

Ventajas:
    1. Permite crear múltiples instancias con distintas configuraciones
       (útil para tests: una app de testing, una de producción, etc.)
    2. Evita importaciones circulares: los módulos pueden importarse
       sin que la app exista todavía
    3. Separación clara entre configuración e inicialización
    4. Es el patrón oficial recomendado por la documentación de Flask

Flujo de inicialización:
    run.py
        → from app import create_app
        → create_app()
            → Flask(__name__)           # Crear la instancia
            → app.config.from_object()  # Cargar configuración
            → db.init_app(app)          # Inicializar SQLAlchemy
            → registrar Blueprints      # Registrar rutas
            → crear tablas BD           # Crear esquema si no existe
            → return app                # Devolver la app lista para usar
"""

import hashlib
from flask import Flask
from app.config import Config
from app.extensions import db


def create_app(config_class=Config):
    """
    Crea y configura la instancia principal de la aplicación Flask.

    Esta función es llamada desde run.py para iniciar el servidor.
    También puede ser llamada en tests con una config diferente.

    Args:
        config_class: Clase de configuración a usar.
                      Por defecto: Config (configuración estándar).
                      En tests se podría pasar TestingConfig.

    Returns:
        Flask: La instancia de la aplicación completamente configurada.
    """
    # -------------------------------------------------------------------------
    # 1. Crear la instancia de Flask
    # -------------------------------------------------------------------------
    # __name__ le dice a Flask dónde está la aplicación para encontrar
    # los archivos de plantillas y estáticos.
    app = Flask(__name__)

    # -------------------------------------------------------------------------
    # 2. Cargar la configuración desde la clase Config
    # -------------------------------------------------------------------------
    # Esto carga SECRET_KEY, SQLALCHEMY_DATABASE_URI, etc.
    app.config.from_object(config_class)

    # -------------------------------------------------------------------------
    # 3. Inicializar las extensiones con la app
    # -------------------------------------------------------------------------
    # db fue creado en extensions.py sin app. Aquí lo "conectamos" a esta app.
    # Este es el patrón init_app que previene importaciones circulares.
    db.init_app(app)

    # -------------------------------------------------------------------------
    # 4. Registrar los Blueprints
    # -------------------------------------------------------------------------
    # Los Blueprints contienen las rutas. Al registrarlos aquí, Flask
    # los asocia con esta instancia de la aplicación.
    from app.routes.auth_routes    import auth_bp
    from app.routes.producto_routes import producto_bp
    from app.routes.admin_routes   import admin_bp

    app.register_blueprint(auth_bp)      # Rutas: /, /login, /registro, /logout
    app.register_blueprint(producto_bp)  # Rutas: /productos/*
    app.register_blueprint(admin_bp)     # Rutas: /auditoria, /usuarios

    # -------------------------------------------------------------------------
    # 5. Crear las tablas de la base de datos (si no existen)
    # -------------------------------------------------------------------------
    # app_context() es necesario porque SQLAlchemy necesita saber qué app
    # está activa cuando trabaja fuera del contexto de una petición HTTP.
    with app.app_context():
        # Importar los modelos ANTES de create_all() para que SQLAlchemy
        # los conozca y pueda crear sus tablas correspondientes.
        from app.models import Usuario, Producto, Auditoria  # noqa: F401

        # Crear todas las tablas que no existan todavía
        # Si las tablas ya existen, este comando no hace nada.
        db.create_all()

        # Crear el usuario administrador por defecto si no existe
        _crear_admin_por_defecto()

    return app


def _crear_admin_por_defecto():
    """
    Función interna que crea el usuario admin si no existe.

    Se llama una sola vez durante el arranque de la aplicación.
    Si el usuario admin ya existe, no hace nada (idempotente).

    Credenciales por defecto:
        usuario:  admin
        password: admin123

    NOTA: En producción real, las credenciales por defecto deben
    cambiarse después del primer inicio de sesión.
    """
    from app.models.usuario import Usuario

    # Verificar si ya existe el usuario admin
    admin_existente = Usuario.query.filter_by(usuario="admin").first()

    if not admin_existente:
        # Crear el usuario administrador con hash SHA-256 de "admin123"
        admin = Usuario(
            nombre="Administrador",
            usuario="admin",
            password=hashlib.sha256("admin123".encode()).hexdigest(),
            password_plana="admin123",
            rol="admin"
        )
        db.session.add(admin)
        db.session.commit()
        print("[INFO] Usuario administrador creado: admin / admin123")
