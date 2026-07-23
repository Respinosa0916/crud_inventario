"""
app/utils/auditoria.py — Utilidad de registro de auditoría
============================================================
Proporciona la función centralizada para registrar acciones CRUD
en la tabla de auditoría.

¿Por qué separar la auditoría en utils/?
-----------------------------------------
La función registrar_auditoria() es llamada desde MÚLTIPLES controladores:
    - Desde producto_controller al crear un producto
    - Desde producto_controller al editar un producto
    - Desde producto_controller al eliminar un producto

Al colocarla en utils/, la definimos UNA SOLA VEZ y la importamos donde
se necesite. Esto cumple el principio DRY (Don't Repeat Yourself).

Si en el futuro se cambia la lógica de auditoría (por ejemplo, enviar
también un email), solo hay que modificar ESTE archivo.
"""

from datetime import datetime
from app.extensions import db
from app.models.auditoria import Auditoria


def registrar_auditoria(
    usuario_id: int,
    accion: str,
    tabla: str,
    registro_id: int,
    detalle: str
) -> None:
    """
    Registra una acción CRUD en la tabla de auditoría.

    Esta función se llama automáticamente después de cada operación de
    creación, edición o eliminación de un producto. Crea un registro
    permanente e inmutable de la acción realizada.

    Flujo de ejecución:
    -------------------
    1. Se crea un nuevo objeto Auditoria con los datos de la acción.
    2. Se agrega a la sesión de SQLAlchemy (en memoria).
    3. Se confirma (commit) para escribirlo en la base de datos.

    Args:
        usuario_id (int):
            ID del usuario que realizó la acción.
            Viene de session["usuario_id"] en el contexto de Flask.

        accion (str):
            Tipo de acción. Usar las constantes del modelo:
            - Auditoria.ACCION_CREAR    → "CREAR"
            - Auditoria.ACCION_EDITAR   → "EDITAR"
            - Auditoria.ACCION_ELIMINAR → "ELIMINAR"

        tabla (str):
            Nombre de la tabla afectada (ej: "productos").

        registro_id (int):
            ID del registro que fue modificado o eliminado.

        detalle (str):
            Descripción legible de los cambios. Se muestra en la vista
            de auditoría para que el instructor pueda entender qué pasó.

    Returns:
        None

    Ejemplo de uso:
        registrar_auditoria(
            usuario_id=3,
            accion=Auditoria.ACCION_CREAR,
            tabla="productos",
            registro_id=12,
            detalle="Creó producto 'Laptop Dell' | Precio: $1200 | Cantidad: 5"
        )
    """
    # Crear el objeto de auditoría con todos los datos de la acción
    registro = Auditoria(
        usuario_id=usuario_id,
        accion=accion,
        tabla_afectada=tabla,
        registro_id=registro_id,
        detalle=detalle,
        fecha=datetime.now()
    )

    # Agregar a la sesión y confirmar en la base de datos
    db.session.add(registro)
    db.session.commit()
