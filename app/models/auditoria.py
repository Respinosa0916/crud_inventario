"""
app/models/auditoria.py — Modelo de Auditoría
==============================================
Define la tabla 'auditoria' de la base de datos usando SQLAlchemy ORM.

¿Para qué sirve la auditoría?
-------------------------------
La auditoría es un registro inmutable de QUIÉN hizo QUÉ y CUÁNDO.
En este sistema educativo, permite al instructor ver las acciones
de cada aprendiz sobre el inventario.

Cada vez que un usuario:
    - CREA un producto  → se inserta un registro con accion='CREAR'
    - EDITA un producto → se inserta un registro con accion='EDITAR'
    - ELIMINA un producto → se inserta con accion='ELIMINAR'

Los registros de auditoría NUNCA se editan ni eliminan.
Son solo de lectura (append-only log).
"""

from datetime import datetime
from app.extensions import db


class Auditoria(db.Model):
    """
    Modelo que representa un registro de auditoría.

    Columnas:
    ---------
    id : int
        Clave primaria.

    usuario_id : int
        FK → usuarios.id. Quién realizó la acción.

    accion : str
        Tipo de acción realizada. Valores posibles: 'CREAR', 'EDITAR', 'ELIMINAR'.

    tabla_afectada : str
        Nombre de la tabla sobre la que se realizó la acción (ej: 'productos').

    registro_id : int | None
        ID del registro afectado en la tabla correspondiente.

    detalle : str | None
        Descripción detallada de los cambios realizados.

    fecha : datetime
        Fecha y hora exacta de la acción.

    Relaciones:
    -----------
    usuario : Usuario
        El usuario que realizó la acción.
        Acceso: registro.usuario.nombre
    """

    __tablename__ = "auditoria"

    # -------------------------------------------------------------------------
    # Columnas
    # -------------------------------------------------------------------------

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id"),
        nullable=False
    )

    # Las acciones posibles son solo 3, definidas como constantes de clase
    ACCION_CREAR    = "CREAR"
    ACCION_EDITAR   = "EDITAR"
    ACCION_ELIMINAR = "ELIMINAR"

    accion = db.Column(db.String(10), nullable=False)

    tabla_afectada = db.Column(db.String(60), nullable=False)

    registro_id = db.Column(db.Integer, nullable=True)

    detalle = db.Column(db.Text, nullable=True)

    fecha = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.now
    )

    # -------------------------------------------------------------------------
    # Relaciones
    # -------------------------------------------------------------------------

    # Relación muchos-a-uno: muchos registros de auditoría → un usuario
    usuario = db.relationship(
        "Usuario",
        back_populates="registros_auditoria"
    )

    def __repr__(self) -> str:
        """Representación para depuración."""
        return (
            f"<Auditoria id={self.id} "
            f"accion='{self.accion}' "
            f"usuario_id={self.usuario_id}>"
        )
