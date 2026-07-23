"""
app/models/categoria.py — Modelo de Categoría
==============================================
Define la tabla 'categorias' de la base de datos.
"""

from app.extensions import db

class Categoria(db.Model):
    """
    Modelo que representa una categoría de producto.
    """
    __tablename__ = "categorias"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre = db.Column(db.String(80), nullable=False, unique=True)

    def __repr__(self) -> str:
        return f"<Categoria id={self.id} nombre='{self.nombre}'>"
