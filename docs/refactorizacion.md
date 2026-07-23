# Decisiones Técnicas — Refactorización del CRUD Inventario

## Resumen Ejecutivo

Se refactorizó completamente el proyecto `crud_inventario` transformándolo de un monolito de 645 líneas en un único archivo `app.py` (con MySQL) hacia una arquitectura MVC modular usando Flask Blueprints, SQLAlchemy ORM y SQLite.

**No se cambió ninguna funcionalidad**: el sistema sigue siendo exactamente el mismo CRUD de inventario con autenticación y auditoría.

---

## Cambio 1: De MySQL a SQLite + SQLAlchemy

### Qué se hizo
- Se eliminó completamente `pymysql` y toda su infraestructura de compatibilidad (~100 líneas)
- Se adoptó SQLAlchemy con SQLite como único motor de base de datos
- Se crearon modelos ORM en lugar de usar SQL raw

### Por qué se hizo
El proyecto original se conectaba a una base de datos MySQL alojada en Railway (servidor externo). Esto introducía:
- Dependencia de internet para funcionar
- Credenciales MySQL expuestas en el código fuente
- Complejidad innecesaria (wrappers de compatibilidad)
- Barrera de entrada para estudiantes (necesitan una cuenta Railway)

### Qué problema solucionó
Ahora la base de datos es un archivo local (`database.db`) que se crea automáticamente. El proyecto funciona sin internet y sin configuración adicional.

### Qué ventaja aporta
SQLite es parte de la biblioteca estándar de Python; no requiere instalación de servidor. Es la opción correcta para desarrollo, aprendizaje y proyectos pequeños.

---

## Cambio 2: Eliminación de Clases de Compatibilidad

### Qué se hizo
Se eliminaron completamente las clases `MySQLCursorWrapper` y `MySQLConnectionWrapper` (~70 líneas de código)

### Por qué se hizo
Estas clases existían para hacer que `pymysql` se comportara como `sqlite3` (convirtiendo `?` a `%s` como marcadores de posición). Con SQLAlchemy, esto es completamente innecesario: el ORM maneja las diferencias entre motores de forma transparente.

### Qué problema solucionó
Eliminó código muerto que confundía a cualquier lector del proyecto.

### Qué ventaja aporta
Código más limpio, menos líneas, más fácil de entender.

---

## Cambio 3: Patrón Application Factory

### Qué se hizo
Se creó `app/__init__.py` con la función `create_app()` en lugar de definir `app = Flask(__name__)` a nivel de módulo.

### Por qué se hizo
El patrón Application Factory es el estándar oficial de Flask para proyectos medianos y grandes. Permite:
- Crear múltiples instancias de la app (útil en tests)
- Evitar importaciones circulares
- Inicializar extensiones de forma ordenada

### Qué problema solucionó
En el proyecto original, `app` era una variable global. Cuando los módulos la importaban, creaban dependencias circulares. La fábrica resuelve esto.

### Qué ventaja aporta
Arquitectura más robusta y escalable. Los estudiantes aprenden el patrón correcto desde el principio.

---

## Cambio 4: Arquitectura MVC con Blueprints

### Qué se hizo
Se dividió el monolito en capas separadas:
```
app.py (645 líneas) → fragmentado en:
  routes/      (3 archivos) ← Definición de URLs
  controllers/ (3 archivos) ← Lógica de negocio
  models/      (3 archivos) ← Acceso a datos
  utils/       (2 archivos) ← Utilidades compartidas
```

### Por qué se hizo
Un archivo de 645 líneas que mezcla rutas, lógica, acceso a BD y configuración viola el principio de Responsabilidad Única (SRP). Es difícil de mantener, de extender y de entender.

### Qué problema solucionó
Cada archivo ahora tiene exactamente UNA razón para cambiar:
- Si cambia la URL → modificar routes/
- Si cambia la lógica de negocio → modificar controllers/
- Si cambia la estructura de la BD → modificar models/

### Qué ventaja aporta
Mantenibilidad, legibilidad y modularidad. Los equipos pueden trabajar en paralelo en distintas capas.

---

## Cambio 5: Configuración Centralizada

### Qué se hizo
Se creó `app/config.py` con la clase `Config` que contiene todas las variables de configuración.

### Por qué se hizo
El `app.py` original tenía configuraciones dispersas:
- `app.secret_key` hardcodeada en el cuerpo principal
- Variables `DB_HOST`, `DB_PORT`, etc. también hardcodeadas
- No había un lugar único para cambiar la configuración

### Qué problema solucionó
Violación del principio DRY: la configuración estaba en múltiples lugares y mezclada con código.

### Qué ventaja aporta
Un solo archivo para cambiar cualquier configuración. Fácil de extender con `DevelopmentConfig`, `ProductionConfig`, etc.

---

## Cambio 6: Modelos SQLAlchemy ORM

### Qué se hizo
Se crearon tres clases Python que representan las tablas de la BD:
- `Usuario` → tabla `usuarios`
- `Producto` → tabla `productos`
- `Auditoria` → tabla `auditoria`

### Por qué se hizo
El proyecto original usaba SQL escrito a mano en cadenas de texto. Esto:
- Es propenso a errores de sintaxis
- No tiene autocompletado ni verificación de tipos
- Requiere conocer SQL de cada motor específico

### Qué problema solucionó
Con ORM, accedemos a los datos con objetos Python:
```python
# Antes (SQL raw):
conn.execute("SELECT * FROM usuarios WHERE usuario = ?", (username,))

# Después (ORM):
Usuario.query.filter_by(usuario=username).first()
```

### Qué ventaja aporta
Código más limpio, autocompletado en IDEs, validación de tipos, relaciones automáticas entre tablas, independencia del motor de BD.

---

## Cambio 7: Separación de Rutas y Controladores

### Qué se hizo
Las funciones que antes eran al mismo tiempo "la ruta" y "la lógica" se dividieron en dos capas:
- `routes/`: recibe la petición HTTP, extrae parámetros, renderiza respuesta
- `controllers/`: ejecuta la lógica de negocio, interactúa con modelos

### Por qué se hizo
En el `app.py` original, una función como `login()` hacía todo:
```python
@app.route("/login", methods=["GET", "POST"])
def login():
    # Extraía datos del formulario
    # Consultaba la base de datos
    # Creaba la sesión
    # Generaba mensajes flash
    # Redirigía
    # Todo mezclado en 20 líneas
```

### Qué problema solucionó
Violación del SRP. Una función con múltiples responsabilidades.

### Qué ventaja aporta
La lógica de negocio en los controladores puede reutilizarse o testearse independientemente de Flask.

---

## Cambio 8: Organización de Plantillas en Subcarpetas

### Qué se hizo
Las 7 plantillas que estaban en la raíz de `templates/` se organizaron en subcarpetas por dominio:
```
templates/
├── base.html
├── auth/
│   ├── login.html
│   └── registro.html
├── productos/
│   ├── lista.html
│   └── formulario.html
└── admin/
    ├── auditoria.html
    └── usuarios.html
```

### Por qué se hizo
Con 7 plantillas en la raíz no hay problema, pero a medida que el proyecto crece se vuelve un desorden. La organización en subcarpetas escala mejor.

### Qué problema solucionó
Encontrar plantillas relacionadas es inmediato. La estructura de carpetas documenta por sí misma la arquitectura del sistema.

### Qué ventaja aporta
Escalabilidad y claridad. Refleja la organización de las rutas y controladores.

---

## Cambio 9: Eliminación del Archivo SQL de MySQL

### Qué se hizo
Se eliminó `crud_inventario.sql` (script MySQL con `CREATE TABLE`, `ENGINE=InnoDB`, etc.)

### Por qué se hizo
Era un script para MySQL, incompatible con SQLite. Además, las tablas ahora se crean automáticamente via `db.create_all()` en `create_app()`.

### Qué problema solucionó
Archivo obsoleto e inconsistente con la tecnología elegida (SQLite).

### Qué ventaja aporta
Sin archivos huérfanos. La BD se inicializa automáticamente al arrancar.

---

## Cambio 10: Decorador `login_requerido` Mejorado

### Qué se hizo
El decorador se movió a `app/utils/auth.py` y se actualizó el `url_for` para usar Blueprints:
```python
# Antes:
return redirect(url_for("login"))

# Después:
return redirect(url_for("auth.login"))
```

### Por qué se hizo
Con Blueprints, los nombres de las rutas incluyen el nombre del blueprint como prefijo: `"auth.login"` en lugar de solo `"login"`. Esto evita conflictos de nombres entre Blueprints.

---

## Cambio 11: Hash de Contraseñas en el Modelo

### Qué se hizo
La función `hash_password()` se mantuvo en `utils/auth.py`, pero se añadieron métodos `set_password()` y `check_password()` directamente al modelo `Usuario`.

### Por qué se hizo
Encapsulación: el modelo sabe cómo manejar su propia contraseña. No es responsabilidad de quien crea el usuario saber cómo hashearla.

### Qué ventaja aporta
El modelo es autocontenido. Para crear un usuario:
```python
usuario = Usuario(nombre="Ana", usuario="ana")
usuario.set_password("mi_contraseña")  # hash automático
```

---

## Cambio 12: `requirements.txt` Minimalista

### Qué se hizo
Se creó `requirements.txt` con solo 2 dependencias:
```
flask==3.1.0
flask-sqlalchemy==3.1.1
```

### Por qué se hizo
El proyecto original no tenía `requirements.txt`. Con `pymysql` instalado, habría tenido al menos 3 dependencias sin ninguna siendo necesaria.

### Qué problema solucionó
Sin `requirements.txt`, cada desarrollador debía adivinar qué instalar. Ahora basta con `pip install -r requirements.txt`.

### Qué ventaja aporta
Reproducibilidad: cualquier persona puede instalar exactamente las mismas versiones.

---

## Resumen de Métricas

| Métrica | Antes | Después |
|---|---|---|
| Archivos Python | 1 | 12 |
| Líneas en archivo principal | 645 | ~30 (run.py) |
| Dependencias externas | Sin declarar (pymysql) | 2 (flask, flask-sqlalchemy) |
| Motor de BD | MySQL (externo) | SQLite (local, incluido en Python) |
| Clases de compatibilidad | 2 (MySQLCursorWrapper, MySQLConnectionWrapper) | 0 |
| Credenciales expuestas | Sí (en app.py) | No |
| Patrón arquitectónico | Ninguno | MVC + Blueprints + Application Factory |
| Documentación | Comentarios básicos | Docstrings completos en todos los archivos |
| Carpetas de templates | 1 (raíz plana) | 4 (organizadas por dominio) |
| Funciona sin internet | No | Sí (con CDN para Bootstrap) |

---

## Cambio 13: Integración de Bootstrap 5 y UI/UX (Fase 2)

### Qué se hizo
- Se reemplazó el CSS manual (`style.css`) por el framework Bootstrap 5 (vía CDN).
- Se implementaron modales (`Modal`) para las operaciones de Crear y Editar productos, evitando redirecciones innecesarias ("que no envíe a otra ventana").
- Se rediseñaron las tablas, formularios y la barra de navegación.

### Por qué se hizo
- Mejorar sustancialmente la apariencia (Aesthetics) y usabilidad de la aplicación.
- Proveer a los estudiantes un ejemplo de cómo integrar un framework CSS moderno con plantillas Jinja2.

---

## Cambio 14: Categorías Dinámicas con AJAX (Fase 2)

### Qué se hizo
- Se creó el modelo `Categoria` para la base de datos.
- Se añadió un endpoint en `producto_routes.py` (`/categorias/crear`) que procesa peticiones POST devolviendo JSON.
- Se utilizó la API `fetch` de JavaScript en `lista.html` para permitir crear categorías directamente desde el modal, sin recargar la página.

### Por qué se hizo
Para que el usuario pudiera añadir categorías on the fly ("al vuelo") sin perder el contexto del formulario en el que estaba trabajando, uniendo la experiencia del Modal con la de AJAX.

---

## Cambio 15: Perfil de Usuario y Contraseñas Visibles (Fase 2)

### Qué se hizo
- Se añadió el campo `password_plana` al modelo `Usuario`.
- Se modificó la vista del Administrador (`admin/usuarios.html`) para mostrar la contraseña plana únicamente de los usuarios de tipo aprendiz.
- Se implementó la vista y ruta de `/perfil` que permite a cualquier usuario actualizar su nombre o cambiar su contraseña.

### Por qué se hizo
- **Visibilidad de contraseña:** Como es un proyecto educativo, se solicitó que el instructor/administrador pudiera ver las credenciales de los aprendices para poder asistirlos si las olvidan. *Nota: En un entorno de producción real, esto es una mala práctica de seguridad, pero se acepta aquí por el contexto didáctico.*
- **Perfil:** Para que el usuario final tenga control de sus propios datos básicos sin depender de un administrador.
