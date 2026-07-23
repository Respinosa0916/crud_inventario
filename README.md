# 📦 CRUD Inventario — Flask + SQLite + SQLAlchemy + MVC

Sistema de gestión de inventario desarrollado con Flask y SQLite como proyecto modelo
para estudiantes de Programación de Software del SENA.

---

## 📋 Descripción

Aplicación web CRUD completa que permite:
- **Gestionar productos** del inventario (crear, listar, editar, eliminar)
- **Autenticación de usuarios** con roles (admin / aprendiz)
- **Auditoría de acciones**: registro de quién hizo qué y cuándo
- **Filtros de búsqueda** por nombre, descripción y categoría

---

## 🛠️ Tecnologías Utilizadas

| Tecnología | Versión | Uso |
|---|---|---|
| Python | 3.10+ | Lenguaje de programación |
| Flask | 3.1.0 | Framework web |
| SQLAlchemy | (incluido en Flask-SQLAlchemy) | ORM para base de datos |
| SQLite | (incluido en Python) | Motor de base de datos |
| HTML5 + CSS3 | — | Interfaz de usuario |
| Jinja2 | (incluido en Flask) | Motor de plantillas |

---

## 📂 Estructura del Proyecto

```
crud_inventario/
│
├── app/                          ← Paquete principal de la aplicación
│   ├── __init__.py               ← Application Factory (create_app)
│   ├── config.py                 ← Configuración centralizada
│   ├── extensions.py             ← Inicialización de SQLAlchemy
│   │
│   ├── models/                   ← Capa Modelo (M del MVC)
│   │   ├── __init__.py
│   │   ├── usuario.py            ← Modelo de usuario
│   │   ├── producto.py           ← Modelo de producto
│   │   └── auditoria.py          ← Modelo de auditoría
│   │
│   ├── controllers/              ← Capa Controlador (C del MVC)
│   │   ├── __init__.py
│   │   ├── auth_controller.py    ← Lógica de autenticación
│   │   ├── producto_controller.py← Lógica CRUD de productos
│   │   └── admin_controller.py   ← Lógica de administración
│   │
│   ├── routes/                   ← Definición de URLs (Blueprints)
│   │   ├── __init__.py
│   │   ├── auth_routes.py        ← Rutas: /, /login, /registro, /logout
│   │   ├── producto_routes.py    ← Rutas: /productos/*
│   │   └── admin_routes.py       ← Rutas: /auditoria, /usuarios
│   │
│   ├── utils/                    ← Utilidades reutilizables
│   │   ├── __init__.py
│   │   ├── auth.py               ← Decorador @login_requerido
│   │   └── auditoria.py          ← Función registrar_auditoria()
│   │
│   ├── templates/                ← Capa Vista (V del MVC)
│   │   ├── base.html             ← Plantilla base (navbar, alertas, footer)
│   │   ├── auth/
│   │   │   ├── login.html        ← Formulario de login
│   │   │   └── registro.html     ← Formulario de registro
│   │   ├── productos/
│   │   │   ├── lista.html        ← Listado con filtros (READ)
│   │   │   └── formulario.html   ← Crear/Editar producto (CREATE/UPDATE)
│   │   └── admin/
│   │       ├── auditoria.html    ← Log de auditoría
│   │       └── usuarios.html     ← Lista de usuarios
│   │
│   ├── static/
│   │   └── css/
│   │       └── style.css         ← Estilos visuales de la aplicación
│   │
│   └── database/
│       └── database.db           ← Base de datos SQLite (se crea automáticamente)
│
├── docs/
│   ├── guia_estudiantes.md       ← Guía paso a paso para aprendices
│   └── refactorizacion.md        ← Decisiones técnicas del proyecto
│
├── run.py                        ← Punto de entrada (python run.py)
├── requirements.txt              ← Dependencias del proyecto
└── README.md                     ← Este archivo
```

---

## ⚡ Instalación y Ejecución

### Requisitos previos
- Python 3.10 o superior instalado
- pip (viene con Python)

### Paso 1: Clonar o descargar el proyecto

```bash
# Si tienes Git:
git clone <url-del-repositorio>
cd crud_inventario

# O descomprime el ZIP y entra a la carpeta
```

### Paso 2: Crear el entorno virtual

```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

> 💡 El entorno virtual es una carpeta que aisla las dependencias del proyecto
> del resto de tu sistema. Buena práctica obligatoria en proyectos Python.

### Paso 3: Instalar dependencias

```bash
pip install -r requirements.txt
```

Esto instala:
- `flask` — el framework web
- `flask-sqlalchemy` — integración ORM con Flask

### Paso 4: Ejecutar la aplicación

```bash
python run.py
```

### Paso 5: Abrir en el navegador

```
http://localhost:5000
```

La base de datos SQLite (`app/database/database.db`) se crea **automáticamente**
al primer arranque, junto con el usuario administrador por defecto.

---

## 🔑 Credenciales por Defecto

| Campo | Valor |
|---|---|
| Usuario | `admin` |
| Contraseña | `admin123` |
| Rol | Administrador |

Para crear aprendices adicionales, usa el formulario en `/registro`.

---

## 🗃️ Esquema de la Base de Datos

### Tabla `usuarios`
| Campo | Tipo | Descripción |
|---|---|---|
| id | INTEGER | Clave primaria autoincremental |
| nombre | TEXT | Nombre completo |
| usuario | TEXT | Username único para login |
| password | TEXT | Hash SHA-256 de la contraseña |
| rol | TEXT | `'admin'` o `'aprendiz'` |
| fecha_registro | DATETIME | Fecha y hora de registro |

### Tabla `productos`
| Campo | Tipo | Descripción |
|---|---|---|
| id | INTEGER | Clave primaria |
| nombre | TEXT | Nombre del producto |
| descripcion | TEXT | Descripción opcional |
| precio | REAL | Precio en pesos/dólares |
| cantidad | INTEGER | Stock disponible |
| categoria | TEXT | Categoría del producto |
| creado_por | INTEGER | FK → usuarios.id |
| fecha_creacion | DATETIME | Fecha de creación |
| fecha_actualizacion | DATETIME | Última modificación |

### Tabla `auditoria`
| Campo | Tipo | Descripción |
|---|---|---|
| id | INTEGER | Clave primaria |
| usuario_id | INTEGER | FK → usuarios.id |
| accion | TEXT | `'CREAR'`, `'EDITAR'` o `'ELIMINAR'` |
| tabla_afectada | TEXT | Nombre de la tabla modificada |
| registro_id | INTEGER | ID del registro afectado |
| detalle | TEXT | Descripción detallada del cambio |
| fecha | DATETIME | Fecha y hora de la acción |

---

## 🔄 Tabla de Rutas HTTP

| Método | URL | Descripción | Acceso |
|---|---|---|---|
| GET | `/` | Redirección inteligente | Público |
| GET | `/login` | Formulario de login | Público |
| POST | `/login` | Procesa credenciales | Público |
| GET | `/registro` | Formulario de registro | Público |
| POST | `/registro` | Crea nuevo usuario | Público |
| GET | `/logout` | Cierra sesión | Autenticado |
| GET | `/productos/` | Lista productos | Autenticado |
| GET | `/productos/nuevo` | Formulario nuevo producto | Autenticado |
| POST | `/productos/nuevo` | Crea producto | Autenticado |
| GET | `/productos/editar/<id>` | Formulario edición | Autenticado + dueño |
| POST | `/productos/editar/<id>` | Guarda cambios | Autenticado + dueño |
| POST | `/productos/eliminar/<id>` | Elimina producto | Autenticado + dueño |
| GET | `/auditoria` | Log de auditoría | Solo admin |
| GET | `/usuarios` | Lista de usuarios | Solo admin |

---

## 🏗️ Arquitectura MVC

```
┌─────────────┐    HTTP Request    ┌─────────────┐
│  Navegador  │ ──────────────────▶│   Routes    │ (Blueprints)
│  (Cliente)  │                    │  auth_bp    │
└─────────────┘                    │  producto_bp│
       ▲                           │  admin_bp   │
       │                           └──────┬──────┘
       │                                  │ Llama
       │                          ┌───────▼──────┐
       │                          │ Controllers  │
       │                          │  auth_ctrl   │
       │ render_template()        │  prod_ctrl   │
       │                          │  admin_ctrl  │
       │                          └──────┬───────┘
       │                                 │ Consulta
       │                         ┌───────▼───────┐
       │                         │    Models     │
       │                         │   Usuario     │
       │                         │   Producto    │
       │                         │   Auditoria   │
       │                         └───────┬───────┘
       │                                 │
       │                         ┌───────▼───────┐
       │                         │    SQLite     │
       │                         │  database.db  │
       │                         └───────────────┘
       │
┌──────┴──────┐
│  Templates  │ (Vistas HTML)
│  base.html  │
│  lista.html │
│  ...        │
└─────────────┘
```

---

## 👀 Sistema de Auditoría

Cada vez que un aprendiz realiza una operación:

| Acción | Registro generado |
|---|---|
| **Crea** un producto | `accion='CREAR'` con nombre, precio y cantidad |
| **Edita** un producto | `accion='EDITAR'` con nombre anterior y nuevo |
| **Elimina** un producto | `accion='ELIMINAR'` con nombre y precio |

El **administrador** puede ver el historial completo en `/auditoria` y filtrar por:
- Aprendiz específico
- Tipo de acción (CREAR / EDITAR / ELIMINAR)

---

## 📝 Ejercicios para Aprendices

1. **Básico:** Regístrate y crea 3 productos en distintas categorías
2. **Medio:** Edita un producto y observa el registro en auditoría
3. **Avanzado:** Agrega el campo `proveedor` a la tabla `productos`
4. **Reto:** Implementa una vista de "detalle de producto" en `/productos/<id>`

---

## 📚 Documentación Adicional

- 📖 [Guía paso a paso para estudiantes](docs/guia_estudiantes.md)
- 🔧 [Decisiones técnicas de refactorización](docs/refactorizacion.md)
