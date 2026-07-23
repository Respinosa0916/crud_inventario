"""
app/controllers/__init__.py
============================
Paquete de controladores de la aplicación.

En la arquitectura MVC, los controladores (Controllers) son la capa
que contiene la lógica de negocio del sistema.

Responsabilidad de un controlador:
    - Recibir datos validados desde las rutas (vía request.form / request.args)
    - Interactuar con los modelos (consultar/modificar la base de datos)
    - Preparar los datos para ser enviados a las vistas (plantillas HTML)
    - Redirigir o responder según el resultado de la operación

Lo que un controlador NO hace:
    - No define rutas HTTP (eso es responsabilidad de routes/)
    - No renderiza HTML directamente con lógica de presentación
    - No accede a la base de datos sin pasar por los modelos
"""
