"""
run.py — Punto de entrada de la aplicación
==========================================
Este archivo es el único que se ejecuta directamente con:
    python run.py

¿Por qué separar run.py de app/__init__.py?
--------------------------------------------
Principio de separación:
    - app/__init__.py DEFINE la aplicación (fábrica)
    - run.py EJECUTA la aplicación

Ventajas:
    1. En producción, el servidor (Gunicorn, uWSGI) importa 'app'
       sin ejecutar el servidor de desarrollo.
    2. En tests, se puede importar create_app() sin arrancar el servidor.
    3. Queda claro cuál es el punto de entrada del sistema.

Uso:
    python run.py
    → http://localhost:5000
"""

from app import create_app

# Crear la instancia de la aplicación usando la fábrica
app = create_app()

if __name__ == "__main__":
    # Mostrar información de inicio en la consola
    print("=" * 55)
    print("  CRUD INVENTARIO — Flask + SQLite + SQLAlchemy")
    print("=" * 55)
    print("  URL:      http://localhost:5000")
    print("  Admin:    usuario=admin  |  password=admin123")
    print("=" * 55)

    # debug=True:
    #   - Recarga automáticamente al guardar cambios en el código
    #   - Muestra errores detallados en el navegador
    #   - NUNCA usar debug=True en producción
    app.run(debug=True)
