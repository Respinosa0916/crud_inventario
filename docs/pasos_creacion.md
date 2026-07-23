# Guía Paso a Paso: Construcción del CRUD de Inventario desde Cero

Este documento detalla la secuencia lógica y cronológica para replicar el proyecto "CRUD Inventario" desde un entorno vacío hasta la versión final con MVC, SQLite, y Bootstrap. Sigue estos pasos en orden para comprender cómo se construye una aplicación web profesional con Flask.

---

## Fase 1: Preparación del Entorno

1. **Crear el directorio del proyecto**
   Crea una carpeta llamada `crud_inventario` y ábrela en tu editor de código (VS Code recomendado).
2. **Crear el entorno virtual**
   Ejecuta `python -m venv venv` para aislar las librerías del proyecto.
3. **Activar el entorno virtual**
   - En Windows: `venv\Scripts\activate`
   - En Mac/Linux: `source venv/bin/activate`
4. **Instalar dependencias**
   Crea un archivo `requirements.txt` con:
   ```text
   flask==3.1.0
   flask-sqlalchemy==3.1.1
   ```
   Y ejecuta `pip install -r requirements.txt`.

---

## Fase 2: Arquitectura Base (MVC)

1. **Crear la estructura de carpetas**
   Dentro del directorio principal, crea la carpeta `app/` y dentro de ella:
   - `models/` (Base de datos)
   - `controllers/` (Lógica)
   - `routes/` (URLs)
   - `templates/` (Vistas HTML)
   - `static/` (CSS, JS)
   - `utils/` (Herramientas extra)
2. **Configuración Inicial (`app/config.py`)**
   Define la clase `Config` con la `SECRET_KEY` y la URI para SQLite (`sqlite:///database.db`).
3. **Extensiones (`app/extensions.py`)**
   Instancia SQLAlchemy (`db = SQLAlchemy()`) sin conectarlo aún a la app para evitar errores circulares.
4. **La Fábrica de la Aplicación (`app/__init__.py`)**
   Crea la función `create_app()` que inicialice Flask, cargue la configuración y registre `db.init_app(app)`.
5. **Punto de Entrada (`run.py`)**
   En la raíz del proyecto, crea `run.py` que importe `create_app` y ejecute `app.run(debug=True)`.

---

## Fase 3: Modelado de Datos (Models)

1. **Modelo Usuario (`app/models/usuario.py`)**
   Crea la clase `Usuario` heredando de `db.Model`. Define `id`, `nombre`, `usuario`, `password_hash`, `password_plana`, y `rol`. Agrega los métodos `set_password` y `check_password`.
2. **Modelo Categoria (`app/models/categoria.py`)**
   Crea la clase `Categoria` con `id` y `nombre`.
3. **Modelo Producto (`app/models/producto.py`)**
   Crea la clase `Producto`. Define los campos y establece las relaciones ForeignKey con `Usuario` y `Categoria`.
4. **Modelo Auditoria (`app/models/auditoria.py`)**
   Crea el registro de eventos para rastrear las acciones.
5. **Importar modelos**
   En `app/models/__init__.py`, importa todos los modelos para que SQLAlchemy los detecte al crear las tablas.

---

## Fase 4: Lógica Central y Autenticación (Controllers & Utils)

1. **Herramientas de Seguridad y Auditoría (`app/utils/`)**
   - `auth.py`: Crea el decorador `@login_requerido` para proteger las rutas y controlar los accesos por rol (Admin/Aprendiz).
   - `auditoria.py`: Crea la función `registrar_auditoria()` que guardará cada movimiento de los usuarios en la base de datos.
2. **Controlador de Autenticación (`app/controllers/auth_controller.py`)**
   Escribe las funciones `login_usuario()`, `registrar_usuario()`, `actualizar_perfil()` y `cerrar_sesion()`. Usa `session` de Flask para mantener al usuario conectado.
3. **Controlador de Productos (`app/controllers/producto_controller.py`)**
   Crea el CRUD lógico: `listar_productos()`, `crear_producto()`, `editar_producto()`, `eliminar_producto()`, además de los controladores para gestionar las categorías. Recuerda añadir llamados a `registrar_auditoria()` en las acciones de creación, edición y eliminación.
4. **Controlador de Administración (`app/controllers/admin_controller.py`)**
   Crea las funciones `listar_usuarios()` y `listar_auditoria()` para que el administrador pueda supervisar el sistema.

---

## Fase 5: Conectando la Web (Rutas/Blueprints)

1. **Rutas de Autenticación (`app/routes/auth_routes.py`)**
   Crea el Blueprint `auth_bp`. Añade las rutas `@auth_bp.route('/login')`, `/registro` y `/perfil` conectando los formularios HTML con las funciones del controlador.
2. **Rutas de Productos (`app/routes/producto_routes.py`)**
   Crea el Blueprint `producto_bp`. Añade las rutas para el CRUD de productos y protege todas con `@login_requerido`. Incluye las rutas para gestionar categorías (`/categorias/crear`, `/categorias/editar`, `/categorias/eliminar`).
3. **Rutas de Administración (`app/routes/admin_routes.py`)**
   Crea el Blueprint `admin_bp`. Añade las rutas para acceder a la lista de usuarios y a la auditoría, y protégelas de modo que solo un administrador pueda visualizarlas.
4. **Registro de Blueprints**
   Regresa a `app/__init__.py` y registra los Blueprints creados (`auth_bp`, `producto_bp`, `admin_bp`) usando `app.register_blueprint()`. Aquí también creas la función que inyecta automáticamente un usuario Administrador por defecto cuando se crean las tablas.

---

## Fase 6: Vistas y Diseño (Templates & CSS)

1. **Plantilla Base (`app/templates/base.html`)**
   Crea la estructura HTML5 principal. Importa Bootstrap 5 desde su CDN. Diseña la barra de navegación (Navbar) interactiva y el contenedor para mensajes Flash (Toasts flotantes).
2. **Estilos Premium (`app/static/css/style.css`)**
   Crea estilos adicionales (efectos glassmorphism, gradientes, shadows) para darle un toque moderno sobre Bootstrap.
3. **Vistas de Autenticación (`app/templates/auth/`)**
   - `login.html`: Formulario de acceso centrado en pantalla.
   - `registro.html`: Formulario para nuevos aprendices.
   - `perfil.html`: Vista para cambiar nombre o contraseña.
4. **Vistas de Inventario (`app/templates/productos/`)**
   - `lista.html`: El núcleo del proyecto. Crea la tabla de productos, implementa la barra de búsqueda y añade los **Modales de Bootstrap** para crear, editar y confirmar la eliminación de productos sin salir de la página.
   - **AJAX Categorías**: En el modal, añade un script con la API `fetch` para enviar nuevas categorías en segundo plano.
5. **Vistas de Administrador (`app/templates/admin/`)**
   - `usuarios.html`: Tabla con los aprendices y sus credenciales (fines educativos).
   - `auditoria.html`: Historial inmutable de movimientos.

---

## Fase 7: Pruebas y Despliegue

1. **Iniciación de la Base de Datos**
   Ejecuta `python run.py`. Al arrancar, Flask llamará a `db.create_all()` y se generará automáticamente el archivo `database.db`.
2. **Prueba de Flujos**
   - Inicia sesión con el administrador por defecto.
   - Intenta crear una categoría y un producto nuevo.
   - Cierra sesión y registra un nuevo usuario (aprendiz).
   - Verifica que el aprendiz no pueda borrar productos de otros ni crear categorías.
3. **Revisión de Auditoría**
   Ingresa como Admin y verifica que todas las pruebas hayan quedado registradas en el panel de Auditoría.

¡Felicidades! Has reconstruido paso a paso una aplicación MVC robusta, segura y visualmente espectacular.
