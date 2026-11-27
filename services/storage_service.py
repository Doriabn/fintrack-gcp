from google.cloud import storage
from config.settings import PROJECT_ID, BUCKET_NAME
import uuid
import os

# Inicializar conexión con Cloud Storage
client = storage.Client(project=PROJECT_ID)

bucket = client.bucket(BUCKET_NAME)


def subir_comprobante(archivo, nombre_archivo=None):
    """
    Sube un comprobante al bucket de GCP.
    """
    extension = os.path.splitext(archivo.name)[1].lower()

    nombre_unico = f"comprobantes/{uuid.uuid4().hex}{extension}"

    blob = bucket.blob(nombre_unico)

    blob.upload_from_file(
        archivo,
        content_type=archivo.type
    )

    return nombre_unico


def listar_comprobantes():
    """
    Lista los comprobantes almacenados.
    """
    archivos = bucket.list_blobs(prefix="comprobantes/")

    return [archivo.name for archivo in archivos]


def eliminar_comprobante(nombre_archivo):
    """
    Elimina un comprobante del bucket.
    """
    blob = bucket.blob(nombre_archivo)

    if blob.exists():
        blob.delete()

def descargar_comprobante(nombre_archivo):
    """
    Descarga un comprobante desde Cloud Storage.
    """
    blob = bucket.blob(nombre_archivo)

    if not blob.exists():
        return None

    return blob.download_as_bytes()

