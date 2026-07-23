# Guía de Desarrollo Paso a Paso — CRUD Inventario con Flask y SQLite

¡Bienvenido! Esta guía está diseñada para estudiantes de Programación de Software que desean aprender a construir aplicaciones web completas utilizando **Python, Flask, SQLite, SQLAlchemy y la Arquitectura MVC**.

A lo largo de 26 capítulos, desglosaremos cada concepto, tecnología y archivo del proyecto para que no solo sepas *cómo* funciona el código, sino *por qué* está estructurado de esta manera.

---

## 1. Introducción al proyecto

El "CRUD Inventario" es un sistema web diseñado para gestionar productos. **CRUD** es el acrónimo de las cuatro operaciones fundamentales que todo sistema de información debe poder realizar:
- **C**reate (Crear): Agregar nuevos registros.
- **R**ead (Leer): Consultar y listar registros existentes.
- **U**pdate (Actualizar): Modificar registros existentes.
- **D**elete (Eliminar): Borrar registros que ya no se necesitan.

Este proyecto va más allá de un simple CRUD. Incorpora un sistema de usuarios con roles (Administrador y Aprendiz) y un sistema de auditoría que registra cada movimiento en el inventario.

---

## 2. Objetivos del sistema

1. **Gestión de Productos**: Permitir a los usuarios mantener un catálogo de productos con su precio, cantidad y categoría.
2. **Autenticación**: Asegurar que solo usuarios registrados puedan acceder al sistema.
3. **Roles y Permisos**:
   - *Aprendices*: Pueden gestionar únicamente los productos que ellos mismos han creado.
   - *Administradores*: Tienen control total sobre todos los productos y acceso a herramientas de supervisión.
4. **Auditoría**: Mantener un historial inmutable de todas las acciones (creación, edición y eliminación) para control y seguimiento.

---

## 3. Tecnologías utilizadas

Este proyecto utiliza un conjunto de tecnologías modernas, muy demandadas en la industria:

*   **Python**: El lenguaje de programación principal. Elegido por su sintaxis clara y su enorme ecosistema.
*   **Flask**: El framework web. Nos proporciona las herramientas para construir la aplicación.
*   **SQLite**: El motor de base de datos.
*   **SQLAlchemy**: La librería que hace de puente (ORM) entre Python y la base de datos.
*   **HTML/CSS/Jinja2**: Las tecnologías para construir la interfaz de usuario (lo que el usuario ve en el navegador).

---

## 4. ¿Qué es Flask?

Flask es un **micro-framework** para Python. "Micro" no significa que sea para proyectos pequeños, sino que su núcleo es simple y minimalista. Flask te da las herramientas básicas (enrutamiento de URLs, peticiones HTTP, plantillas) y te permite elegir qué extensiones agregar a medida que tu proyecto crece (como bases de datos, autenticación, etc.).

A diferencia de frameworks más grandes como Django, Flask te obliga a entender cómo encajan las piezas, lo cual lo hace excelente para aprender la arquitectura web.

---

## 5. ¿Qué es SQLite?

SQLite es un **motor de base de datos relacional** muy particular. A diferencia de MySQL o PostgreSQL, SQLite no funciona como un servicio separado (un servidor) al que te conectas por red. En cambio, SQLite es una pequeña librería en C que guarda **toda la base de datos (tablas, índices, datos) en un solo archivo normal** en tu disco duro (`database.db`).

**¿Por qué SQLite es perfecto para aprender?**
- Viene incluido en Python por defecto. ¡No hay que instalar nada!
- Cero configuración: no hay usuarios, contraseñas, hosts ni puertos de base de datos que configurar.
- Fácil de compartir: para pasarle el proyecto a un compañero, solo copias la carpeta.

---

## 6. ¿Qué es SQLAlchemy?

SQLAlchemy es un **ORM (Object-Relational Mapper)**. Un ORM es una herramienta que traduce las tablas de una base de datos relacional en clases de Python, y los registros de esas tablas en objetos.

Imagina que quieres obtener un usuario.
*   **Sin ORM (SQL Puro):**
    `cursor.execute("SELECT * FROM usuarios WHERE nombre = 'Juan'")`
*   **Con ORM (SQLAlchemy):**
    `Usuario.query.filter_by(nombre='Juan').first()`

**Beneficios:**
- Trabajas directamente con objetos Python (orientación a objetos real).
- El código es más limpio y fácil de leer.
- SQLAlchemy se encarga de escribir el SQL correcto (previniendo inyecciones SQL).
- Si mañana decides cambiar SQLite por PostgreSQL, no tienes que reescribir tus consultas SQL; SQLAlchemy hace la traducción automáticamente.

---

## 7. Librerías utilizadas y explicación

Si abres el archivo `requirements.txt`, verás que el proyecto es muy ligero:

```text
flask==3.1.0
flask-sqlalchemy==3.1.1
```

*   **`flask`**: El framework principal. Al instalarlo, también instala otras librerías esenciales como:
    *   *Werkzeug*: Maneja la comunicación HTTP a bajo nivel.
    *   *Jinja2*: El motor que nos permite meter variables de Python dentro del HTML.
*   **`flask-sqlalchemy`**: Es una extensión oficial que facilita la integración de SQLAlchemy dentro de una aplicación Flask. Nos da herramientas como `db.Model` y simplifica la configuración.

---

## 8. Arquitectura MVC

Este proyecto ha sido estructurado siguiendo el patrón de diseño **MVC (Modelo-Vista-Controlador)**. Este patrón divide la aplicación en tres partes interconectadas, separando la representación interna de la información de las formas en que se presenta al usuario.

1.  **M (Modelos - `app/models/`)**: Representan la estructura de los datos (las tablas de la BD). Aquí se define qué datos existen (Usuario, Producto) y las reglas básicas sobre ellos.
2.  **V (Vistas - `app/templates/`)**: Es la interfaz de usuario (HTML/CSS). Es lo que se envía al navegador. Solo debe mostrar datos, no debe contener lógica compleja.
3.  **C (Controladores - `app/controllers/`)**: Es el "cerebro". Contiene la **lógica de negocio**. Recibe las peticiones del usuario (vía las rutas), procesa la información consultando a los Modelos, y luego le pasa los datos listos a las Vistas para que se dibujen.

Además, usamos **Rutas (`app/routes/`)** (a través de Flask Blueprints) para definir los "caminos" o URLs que conectan el navegador web con los controladores correspondientes.

---

## 9. Estructura de carpetas

Una buena estructura es fundamental para que un proyecto pueda crecer sin volverse un caos. El proyecto está organizado así:

```text
crud_inventario/
├── app/                  (Directorio principal de la aplicación)
│   ├── controllers/      (Lógica de negocio)
│   ├── database/         (Donde vive el archivo .db)
│   ├── models/           (Definición de tablas y objetos)
│   ├── routes/           (Definición de URLs)
│   ├── static/           (Archivos CSS, imágenes, JS)
│   ├── templates/        (Archivos HTML)
│   ├── utils/            (Herramientas generales)
│   ├── __init__.py       (Fábrica de la app)
│   ├── config.py         (Configuración global)
│   └── extensions.py     (Instancias de librerías)
├── docs/                 (Documentación del proyecto)
├── README.md             (Portada del proyecto)
├── requirements.txt      (Lista de dependencias)
└── run.py                (Archivo para encender el servidor)
```

---

## 10. Explicación de cada carpeta

*   **`app/`**: Contiene todo el código fuente de nuestra aplicación.
*   **`app/controllers/`**: Aquí viven las funciones que realizan el trabajo duro (validar login, crear producto, listar usuarios).
*   **`app/database/`**: Carpeta destinada a guardar la base de datos SQLite (`database.db`). Se mantiene separada del código.
*   **`app/models/`**: Contiene las clases ORM que definen nuestras tablas (`usuario.py`, `producto.py`, `auditoria.py`).
*   **`app/routes/`**: Contiene los "Blueprints" de Flask. Aquí asociamos una URL (ej. `/login`) con la función que debe manejarla.
*   **`app/static/`**: Archivos estáticos que se envían directamente al navegador sin procesar (hojas de estilo CSS, imágenes, scripts de JavaScript).
*   **`app/templates/`**: Las plantillas HTML procesadas por Jinja2. Están organizadas en subcarpetas (`auth/`, `productos/`, `admin/`) para mayor orden.
*   **`app/utils/`**: Funciones auxiliares que se usan en varias partes del proyecto (como el decorador de login o la función de registrar auditoría).
*   **`docs/`**: Manuales y guías (como este documento que estás leyendo).

---

## 11. Explicación de cada archivo principal

*   **`run.py`**: Es el archivo más simple. Su único propósito es importar la aplicación y ejecutar el servidor web de pruebas. Es el punto de entrada: siempre inicias el proyecto escribiendo `python run.py`.
*   **`app/__init__.py`**: Es la "Fábrica" (*Application Factory*). Contiene la función `create_app()`. Aquí es donde Flask nace, se le inyecta la configuración, se conecta a la base de datos y se registran todas las rutas.
*   **`app/config.py`**: Centraliza todas las configuraciones (como la clave secreta y la ruta a la base de datos).
*   **`app/extensions.py`**: Simplemente crea el objeto `db` de SQLAlchemy para que pueda ser importado por los modelos sin causar errores de importación circular.

---

## 12. Flujo completo de una petición HTTP

¿Qué pasa cuando escribes `http://localhost:5000/productos` y presionas Enter?

1.  **Petición (Request):** Tu navegador envía una petición HTTP `GET` a la ruta `/productos`.
2.  **Rutas (`routes/producto_routes.py`):** Flask busca en los Blueprints qué función está asociada a `/productos`. Encuentra la función `lista()`.
3.  **Seguridad (`utils/auth.py`):** La ruta tiene el decorador `@login_requerido`. Flask revisa si tu navegador envió una *cookie de sesión* válida. Si la tienes, continúa.
4.  **Controlador (`controllers/producto_controller.py`):** La ruta llama a la función `listar_productos()` en el controlador.
5.  **Modelo y BD (`models/producto.py`):** El controlador usa SQLAlchemy (`Producto.query...`) para pedirle a SQLite los productos, aplicando los filtros de búsqueda y rol.
6.  **Controlador:** La base de datos devuelve los datos. El controlador los prepara (junto con las categorías) y los devuelve a la ruta.
7.  **Vista (`templates/productos/lista.html`):** La ruta llama a `render_template()`, pasándole los datos. Jinja2 toma el HTML base, inyecta la lista de productos (generando filas de tabla `<tr>` dinámicamente) y produce un documento HTML final.
8.  **Respuesta (Response):** Flask envía ese HTML final a tu navegador, y tú ves la lista de productos en pantalla.

---

## 13. Modelos (Capa de Datos)

Revisa el archivo `app/models/usuario.py`. Verás que hereda de `db.Model`.
Cada atributo de la clase representa una columna de la tabla.

Fíjate en las relaciones:
```python
productos = db.relationship("Producto", back_populates="creador")
```
Esta magia de SQLAlchemy nos permite, más adelante, tener un usuario y escribir `usuario.productos` para obtener instantáneamente una lista de todos los productos que él creó, sin necesidad de escribir un comando `JOIN` en SQL.

Además, el modelo `Usuario` es "inteligente": contiene métodos propios como `set_password` y `check_password` para manejar la encriptación de su propia contraseña.

---

## 14. Controladores (Lógica de Negocio)

Abre `app/controllers/producto_controller.py` y mira la función `eliminar_producto(producto_id)`.

Observa cómo el controlador **orquesta** la operación:
1. Pide al modelo el producto (`Producto.query.get`).
2. Implementa las reglas de negocio: ¿Existe? ¿El usuario que pide eliminarlo es Admin o es el dueño del producto? Si no, bloquea la acción.
3. Guarda los datos (nombre, precio) *antes* de borrarlo.
4. Le dice a SQLAlchemy que borre el registro (`db.session.delete`).
5. Llama a la utilidad de auditoría (`registrar_auditoria`) para dejar constancia del borrado.
6. Devuelve un comando de redirección (volver a la lista) con un mensaje flash ("Producto eliminado").

Esta es la responsabilidad de un controlador.

---

## 15. Rutas (Blueprints)

En Flask, los **Blueprints** son una forma de organizar grupos de rutas relacionadas.
Revisa `app/routes/auth_routes.py`.

```python
auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    # ...
```
Esta ruta maneja el login. Fíjate que acepta métodos `GET` (cuando el usuario pide ver el formulario) y `POST` (cuando el usuario hace clic en el botón "Iniciar Sesión" y envía los datos).

La ruta *no* verifica contraseñas directamente. Su trabajo es extraer los datos del formulario (`request.form["usuario"]`) y pasárselos al Controlador (`login_usuario(...)`). Esto mantiene el código extremadamente limpio y separado.

---

## 16. Vistas (Plantillas HTML con Jinja2)

La capa de vista usa **Jinja2**. Esta herramienta permite "inyectar" variables de Python en el HTML.

Mira el archivo `app/templates/base.html`.
*   Usa `{% block content %}{% endblock %}`. Esto define un "hueco".
*   Las demás páginas (como `login.html`) inician con `{% extends "base.html" %}`. Esto significa que heredan todo el diseño (menús, pies de página) y solo rellenan ese "hueco" con su contenido específico. ¡Reutilización de código en HTML!

Mira `app/templates/productos/lista.html`.
*   Usa bucles `{% for p in productos %}` para generar la tabla de productos automáticamente según los datos que envió el controlador.
*   Usa condicionales `{% if p.cantidad == 0 %}` para cambiar el color de la etiqueta (badge) si no hay stock.

---

## 17. Archivos Estáticos

Todo lo que es CSS, JavaScript (en archivos separados) e imágenes va en la carpeta `app/static/`. Estos archivos no son procesados por Python, se envían tal cual al usuario.
Para enlazarlos en el HTML, SIEMPRE se usa la función `url_for` de Flask:
```html
<link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
```
Esto asegura que la ruta siempre sea correcta, sin importar cómo se haya desplegado la aplicación en el servidor.

---

## 18. Configuración del Proyecto

En `app/config.py` definimos la clase `Config`.
Aquí se encuentra la `SECRET_KEY`. Flask la necesita obligatoriamente para usar el objeto `session` (que guarda los datos de login). La sesión de Flask funciona enviando una "Cookie" firmada criptográficamente al navegador. La clave secreta es la "llave" que se usa para crear esa firma, garantizando que el usuario no pueda alterar la cookie para hacerse pasar por administrador.

También definimos la URI (Uniform Resource Identifier) de la base de datos:
`sqlite:///.../database.db`

---

## 19. Base de Datos SQLite y SQLAlchemy

Como SQLite usa un archivo, no necesitamos crear las tablas a mano en un gestor.
En `app/__init__.py`, dentro de `create_app()`, llamamos a `db.create_all()`.
SQLAlchemy lee todos nuestros Modelos (Usuario, Producto, Auditoria) y, si el archivo `database.db` no existe, lo crea y ejecuta automáticamente los comandos `CREATE TABLE` necesarios por detrás. Si el archivo ya existe, ignora el comando.

---

## 20. Migraciones (Nota sobre Alembic)

*Nota: En este proyecto educativo usamos `db.create_all()` por simplicidad.*
En proyectos reales profesionales, las bases de datos cambian (se agregan columnas, se cambian nombres). Usar `db.create_all()` no sirve para alterar tablas existentes.
En la industria, se usan herramientas de **Migración** como *Flask-Migrate* (basado en *Alembic*). Estas herramientas llevan un historial de control de versiones de tu base de datos, permitiéndote actualizar la estructura de la base de datos en producción sin perder información.

---

## 21. Buenas prácticas implementadas

Este proyecto ha sido refactorizado para enseñarte buenas prácticas:
*   **Separación de responsabilidades:** Rutas, Lógica y Datos no se mezclan.
*   **No usar SQL crudo:** Se usa un ORM para mayor seguridad (evita SQL Injection) y legibilidad.
*   **Contraseñas seguras:** NUNCA se guardan contraseñas legibles. Se utiliza un hash unidireccional (SHA-256).
*   **Protección CSRF básica:** Las rutas que modifican datos (como eliminar un producto) **solo** aceptan peticiones `POST`, evitando que un enlace malicioso (que haría una petición `GET`) borre información.
*   **Application Factory:** No hay variables globales que estorben la arquitectura.

---

## 22. Principios SOLID aplicados

El código refleja varios principios SOLID del diseño de software, principalmente el **SRP (Single Responsibility Principle - Principio de Responsabilidad Única)**.

En la versión monolítica original (un solo archivo `app.py`), una función de ruta hacía todo. Ahora:
*   El archivo `routes/` *solo* maneja el tráfico web.
*   El archivo `controllers/` *solo* maneja las reglas del negocio.
*   El modelo `Usuario` *solo* representa la estructura del usuario y sabe cómo cifrar su contraseña, no sabe de HTML ni de rutas web.

---

## 23. Clean Code (Código Limpio)

*   **Nombres descriptivos:** Las variables se llaman `productos_lista`, no `x` o `lst`. Las funciones expresan acciones: `registrar_auditoria`, `eliminar_producto`.
*   **Docstrings (Documentación):** Absolutamente todas las clases, funciones y archivos comienzan con un texto explicativo (docstring) que detalla qué hace, cómo lo hace y qué parámetros necesita.
*   **Manejo de errores centralizado:** Se utiliza el sistema de mensajes `flash` de Flask para dar retroalimentación al usuario (alertas verdes, rojas, amarillas) de forma consistente en toda la aplicación.

---

## 24. Modularización del proyecto

La modularización (dividir en paquetes como `controllers`, `routes`, etc.) hace que el proyecto sea escalable.
Si mañana tuvieras que agregar un módulo de "Proveedores", la ruta es clara:
1.  Creas `app/models/proveedor.py`
2.  Creas `app/controllers/proveedor_controller.py`
3.  Creas `app/routes/proveedor_routes.py` y lo registras en el `__init__.py`.
4.  Creas los HTML en `app/templates/proveedores/`.
El resto de la aplicación ni se entera de los cambios y sigue funcionando perfectamente.

---

## 25. Comparación: Monolito vs. MVC Refactorizado

| Característica | Antes (app.py monolítico) | Después (Arquitectura MVC) |
| :--- | :--- | :--- |
| **Organización** | 1 archivo gigante de +600 líneas. | Múltiples archivos pequeños y especializados. |
| **Base de Datos** | Conexión a MySQL externa con credenciales quemadas en el código. | Base de datos local SQLite, sin contraseñas expuestas. |
| **Consultas SQL** | SQL crudo mezclado con HTML y lógica web. | SQLAlchemy ORM orientado a objetos. |
| **Mantenibilidad** | Difícil. Cambiar algo podría romper partes desconectadas. | Fácil. Si la vista falla, buscas en `templates`. Si la lógica falla, buscas en `controllers`. |
| **Rutas (URLs)** | Todas juntas creando un archivo infinito. | Separadas lógicamente en Blueprints por temática. |

---

## 26. Mejoras de UI/UX (Fase 2)

Durante la segunda fase del proyecto, se implementaron mejoras sustanciales enfocadas en la Experiencia de Usuario (UX) y el Diseño (UI):

1. **Bootstrap 5**: Se integró el framework Bootstrap 5 para proporcionar una interfaz moderna, responsive y estandarizada, abandonando el CSS manual clásico.
2. **Modales (Modals)**: En lugar de usar páginas separadas (`formulario.html`) para crear o editar productos, ahora estas acciones ocurren en "ventanas emergentes" (Modales). Esto mantiene al usuario en la página principal (`/productos`) sin recargar completamente el contexto.
3. **AJAX y Fetch API**: Se añadió la posibilidad de crear nuevas categorías "al vuelo" directamente desde el modal de productos usando JavaScript (`fetch`). La petición se envía en formato JSON a la ruta `/categorias/crear` y la lista de categorías se actualiza sin recargar la página.
4. **Gestión de Perfil**: Se creó la ruta `/perfil` para permitir a cada aprendiz actualizar su propio nombre o contraseña de forma autónoma.
5. **Visibilidad de Contraseñas (Propósito Educativo)**: Se añadió un campo `password_plana` en la base de datos para que los administradores (instructores) puedan ver las contraseñas de los aprendices directamente desde la vista de usuarios. *Nota: Esto es exclusivamente para facilitar el aprendizaje y asistencia en el aula; en la vida real, las contraseñas jamás deben almacenarse ni mostrarse en texto plano*.

---

## 27. Conclusiones

Desarrollar software no se trata solo de "hacer que funcione". Un código de 645 líneas en un solo archivo "funciona", pero es una pesadilla de mantener para un equipo de desarrolladores.

Esta refactorización a la arquitectura MVC con Flask te demuestra cómo los desarrolladores profesionales organizan las aplicaciones reales. Este patrón (separar los Datos, de la Interfaz, de la Lógica) lo encontrarás en casi cualquier lenguaje de programación moderna y framework (Spring en Java, Laravel en PHP, .NET en C#, etc.).

¡Explora el código, rompe cosas (tienes tu propia copia de SQLite que puedes borrar y se regenera) y diviértete programando!
