"""
extensions.py — Inicialización de extensiones de Flask
=======================================================
Este archivo crea las instancias de las extensiones que usa la aplicación
(en este caso, SQLAlchemy), pero SIN asociarlas todavía a ninguna app Flask.

¿Por qué separar las extensiones?
----------------------------------
Cuando Flask usa el patrón "Application Factory" (fábrica de aplicación),
la instancia de Flask no existe en el momento en que se importan los módulos.

Si hiciéramos esto en __init__.py:
    app = Flask(__name__)
    db = SQLAlchemy(app)          ← funciona, pero limita la estructura

El problema surge cuando los modelos necesitan importar `db` y `db` depende
de `app`: esto crea IMPORTS CIRCULARES que hacen que Python falle.

La solución es el patrón "init_app":
    1. Crear la instancia de SQLAlchemy SIN aplicación (en este archivo).
    2. En create_app(), llamar a db.init_app(app) para asociarla.

Este patrón es el estándar recomendado por la documentación oficial de Flask.
"""

from flask_sqlalchemy import SQLAlchemy

# Instancia global de SQLAlchemy.
# Se crea aquí (sin app) y se inicializa en app/__init__.py.
# Todos los modelos importarán 'db' desde este archivo.
db = SQLAlchemy()
