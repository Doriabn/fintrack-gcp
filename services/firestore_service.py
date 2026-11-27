
from google.cloud import firestore
from config.settings import PROJECT_ID

# Inicializar conexión con Firestore
db = firestore.Client(project=PROJECT_ID)


def registrar_movimiento(datos):
    """
    Registra un movimiento en Firestore.
    """
    referencia = db.collection("movimientos").document()
    referencia.set(datos)

    return referencia.id


def obtener_movimientos():
    """
    Obtiene todos los movimientos registrados.
    """
    documentos = db.collection("movimientos").stream()

    return [
        {"id": documento.id, **documento.to_dict()}
        for documento in documentos
    ]

def probar_firestore():
    referencia = db.collection("pruebas").document("conexion")

    referencia.set({
        "estado": "conectado",
        "proyecto": PROJECT_ID
    })

    documento = referencia.get()

    if documento.exists:
        return documento.to_dict()

    return None


def actualizar_movimiento(movimiento_id, datos):
    """
    Actualiza un movimiento existente en Firestore.
    """
    referencia = db.collection("movimientos").document(movimiento_id)

    referencia.update(datos)


def eliminar_movimiento(movimiento_id):
    """
    Elimina un movimiento de Firestore.
    """
    referencia = db.collection("movimientos").document(movimiento_id)

    referencia.delete()


def obtener_resumen_mensual(periodo):
    """
    Obtiene el resumen financiero de un mes desde Firestore.
    """
    referencia = (
        db.collection("resumenes_mensuales")
        .document(periodo)
    )

    documento = referencia.get()

    if documento.exists:
        return documento.to_dict()

    return None
