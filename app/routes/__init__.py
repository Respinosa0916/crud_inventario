"""
app/routes/__init__.py
======================
Paquete de rutas (Blueprints) de la aplicación.

¿Qué son los Blueprints de Flask?
-----------------------------------
Un Blueprint es un "plano" o "módulo" de Flask que agrupa rutas relacionadas.
Es equivalente a tener sub-aplicaciones organizadas por funcionalidad.

Ventajas de usar Blueprints:
    1. Organización: cada Blueprint agrupa rutas de un mismo dominio
    2. Modularidad: se pueden activar/desactivar Blueprints sin afectar otros
    3. Escalabilidad: fácil agregar nuevas funcionalidades sin tocar lo existente
    4. Prefijos de URL: se puede dar un prefijo común a todas las rutas del Blueprint

Blueprints de este proyecto:
    - auth_bp    : rutas de autenticación (/login, /registro, /logout)
    - producto_bp: rutas CRUD de productos (/productos/...)
    - admin_bp   : rutas de administración (/auditoria, /usuarios)
"""
