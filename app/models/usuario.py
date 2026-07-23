"""
app/models/usuario.py — Modelo de Usuario
==========================================
Define la tabla 'usuarios' de la base de datos usando SQLAlchemy ORM.

¿Qué es un ORM (Object-Relational Mapper)?
-------------------------------------------
Un ORM permite trabajar con la base de datos usando OBJETOS Python en lugar
de escribir SQL directamente. SQLAlchemy traduce automáticamente:

    Python:                          SQL equivalente:
    db.session.add(usuario)    →     INSERT INTO usuarios ...
    Usuario.query.all()        →     SELECT * FROM usuarios
    usuario.nombre = "Ana"     →     UPDATE usuarios SET nombre='Ana' ...

¿Por qué usar ORM?
- Código más limpio y legible
- Menos propenso a errores de SQL
- Independiente del motor de BD (SQLite, PostgreSQL, etc.)
- Soporta relaciones entre tablas de forma natural

Principio SOLID aplicado:
    SRP (Single Responsibility Principle): Este archivo SOLO define el modelo
    de usuario. No contiene lógica de rutas ni de negocio.
"""

import hashlib
from datetime import datetime
from app.extensions import db


class Usuario(db.Model):
    """
    Modelo que representa a un usuario del sistema.

    Hereda de db.Model, lo que le indica a SQLAlchemy que esta clase
    corresponde a una tabla en la base de datos.

    Atributos (columnas de la tabla):
    ----------------------------------
    id : int
        Clave primaria autoincremental. SQLite la gestiona automáticamente.

    nombre : str
        Nombre completo del usuario (máx. 120 caracteres). Requerido.

    usuario : str
        Nombre de usuario único para el login (máx. 60 caracteres). Requerido.

    password : str
        Hash SHA-256 de la contraseña (64 caracteres). NUNCA se guarda en
        texto plano por seguridad.

    rol : str
        Rol del usuario en el sistema. Solo puede ser 'admin' o 'aprendiz'.
        Por defecto: 'aprendiz'.

    fecha_registro : datetime
        Fecha y hora en que el usuario se registró. Se asigna automáticamente.

    Relaciones:
    -----------
    productos : List[Producto]
        Todos los productos creados por este usuario.

    registros_auditoria : List[Auditoria]
        Todos los registros de auditoría generados por este usuario.
    """

    # Nombre explícito de la tabla en la BD (opcional; SQLAlchemy lo inferiría como 'usuario')
    __tablename__ = "usuarios"

    # -------------------------------------------------------------------------
    # Columnas de la tabla
    # -------------------------------------------------------------------------

    id = db.Column(
        db.Integer,
        primary_key=True,      # Clave primaria
        autoincrement=True      # SQLite la incrementa automáticamente
    )

    nombre = db.Column(
        db.String(120),
        nullable=False          # No puede ser NULL (campo obligatorio)
    )

    usuario = db.Column(
        db.String(60),
        nullable=False,
        unique=True             # No pueden existir dos usuarios con el mismo nombre
    )

    password = db.Column(
        db.String(64),
        nullable=False          # Almacena el hash SHA-256 (siempre 64 caracteres)
    )

    password_plana = db.Column(
        db.String(60),
        nullable=True           # EDUCACIONAL: Guarda la contraseña en texto plano para el Admin
    )

    rol = db.Column(
        db.String(10),
        nullable=False,
        default="aprendiz"      # Valor por defecto para nuevos registros
    )

    fecha_registro = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.now    # Se asigna la fecha actual automáticamente
    )

    # -------------------------------------------------------------------------
    # Relaciones con otras tablas
    # -------------------------------------------------------------------------

    # Un usuario puede tener MUCHOS productos (relación uno a muchos)
    # 'back_populates' crea la relación inversa en el modelo Producto
    productos = db.relationship(
        "Producto",
        back_populates="creador",
        lazy="dynamic"          # No carga los productos hasta que se soliciten
    )

    # Un usuario puede tener MUCHOS registros de auditoría
    registros_auditoria = db.relationship(
        "Auditoria",
        back_populates="usuario",
        lazy="dynamic"
    )

    # -------------------------------------------------------------------------
    # Métodos del modelo
    # -------------------------------------------------------------------------

    def set_password(self, password_plano: str) -> None:
        """
        Genera el hash SHA-256 de la contraseña y lo guarda en self.password.
        Adicionalmente (como caso educativo), guarda la contraseña plana.

        Args:
            password_plano (str): La contraseña en texto plano ingresada por el usuario.
        """
        self.password = hashlib.sha256(password_plano.encode()).hexdigest()
        self.password_plana = password_plano

    def check_password(self, password_plano: str) -> bool:
        """
        Verifica si una contraseña en texto plano coincide con el hash guardado.

        Proceso:
            1. Tomamos la contraseña ingresada.
            2. La convertimos a hash SHA-256.
            3. Comparamos con el hash guardado en la BD.

        Args:
            password_plano (str): La contraseña a verificar.

        Returns:
            bool: True si la contraseña es correcta, False si no.
        """
        hash_ingresado = hashlib.sha256(password_plano.encode()).hexdigest()
        return self.password == hash_ingresado

    def __repr__(self) -> str:
        """
        Representación legible del objeto para depuración.
        Aparece cuando se imprime el objeto en consola.
        """
        return f"<Usuario id={self.id} usuario='{self.usuario}' rol='{self.rol}'>"
