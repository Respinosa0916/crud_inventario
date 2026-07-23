"""
app/models/__init__.py
======================
Paquete de modelos de la aplicación.

Al importar este módulo, Python reconoce la carpeta 'models/' como un paquete.
También re-exportamos los modelos para facilitar su importación desde otros módulos.

Ejemplo de uso:
    from app.models import Usuario, Producto, Auditoria
"""

from app.models.usuario import Usuario
from app.models.producto import Producto
from app.models.auditoria import Auditoria
from app.models.categoria import Categoria

# Lista de los modelos disponibles en el paquete (para documentación y autocompletion)
__all__ = ["Usuario", "Producto", "Auditoria", "Categoria"]
