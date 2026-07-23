"""
app/models/producto.py — Modelo de Producto
============================================
Define la tabla 'productos' de la base de datos usando SQLAlchemy ORM.

Este modelo representa el recurso principal del sistema de inventario.
Cada producto pertenece a un usuario (el que lo creó) y tiene:
    - Información básica: nombre, descripción, categoría
    - Información de precio y stock
    - Metadatos: quién lo creó y cuándo

Relaciones con otras tablas:
    - productos.creado_por → usuarios.id  (muchos-a-uno: muchos productos, un creador)
"""

from datetime import datetime
from app.extensions import db


class Producto(db.Model):
    """
    Modelo que representa un producto del inventario.

    Hereda de db.Model para ser reconocido por SQLAlchemy como tabla.

    Columnas:
    ---------
    id : int
        Clave primaria autoincremental.

    nombre : str
        Nombre del producto (máx. 150 caracteres). Requerido.

    descripcion : str | None
        Descripción opcional del producto. Puede ser NULL.

    precio : float
        Precio del producto. Valor mínimo 0. Por defecto 0.0.

    cantidad : int
        Cantidad disponible en inventario (stock). Por defecto 0.

    categoria : str | None
        Categoría a la que pertenece el producto. Opcional.

    creado_por : int
        Clave foránea (FK) → usuarios.id
        Indica qué usuario creó este producto.

    fecha_creacion : datetime
        Fecha y hora de creación. Se asigna automáticamente.

    fecha_actualizacion : datetime | None
        Fecha y hora de la última modificación. NULL hasta que se edite.

    Relaciones:
    -----------
    creador : Usuario
        El objeto Usuario que creó este producto.
        Acceso: producto.creador.nombre
    """

    __tablename__ = "productos"

    # -------------------------------------------------------------------------
    # Columnas
    # -------------------------------------------------------------------------

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    nombre = db.Column(db.String(150), nullable=False)

    # nullable=True es el valor por defecto, lo ponemos explícito para claridad pedagógica
    descripcion = db.Column(db.Text, nullable=True)

    precio = db.Column(
        db.Float,
        nullable=False,
        default=0.0
    )

    cantidad = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    categoria = db.Column(db.String(80), nullable=True)

    # db.ForeignKey crea la restricción de integridad referencial
    # Garantiza que 'creado_por' siempre apunte a un usuario existente
    creado_por = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id"),
        nullable=False
    )

    fecha_creacion = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.now
    )

    # onupdate: SQLAlchemy actualiza este campo automáticamente al hacer UPDATE
    fecha_actualizacion = db.Column(
        db.DateTime,
        nullable=True,
        onupdate=datetime.now
    )

    # -------------------------------------------------------------------------
    # Relaciones
    # -------------------------------------------------------------------------

    # Relación muchos-a-uno: muchos productos → un creador (Usuario)
    # 'back_populates' debe coincidir con el nombre de la relación en Usuario
    creador = db.relationship(
        "Usuario",
        back_populates="productos"
    )

    def __repr__(self) -> str:
        """Representación para depuración."""
        return f"<Producto id={self.id} nombre='{self.nombre}' precio={self.precio}>"
