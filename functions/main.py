
import os
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

import functions_framework
from google.cloud import firestore
from google.cloud.firestore_v1.base_query import FieldFilter
from google.events.cloud import firestore as firestoredata


# --------------------------------------------------
# CONFIGURACION
# --------------------------------------------------

PROJECT_ID = (
    os.getenv("GOOGLE_CLOUD_PROJECT")
    or os.getenv("GCP_PROJECT")
)

if not PROJECT_ID:
    raise ValueError("No se encontró el ID del proyecto GCP.")

db = firestore.Client(project=PROJECT_ID)

COLECCION_MOVIMIENTOS = "movimientos"
COLECCION_RESUMENES = "resumenes_mensuales"


# --------------------------------------------------
# UTILIDADES
# --------------------------------------------------

def obtener_fecha_evento(documento):

    if documento is None:
        return None

    if "fecha" not in documento.fields:
        return None

    valor = documento.fields["fecha"]

    if valor.WhichOneof("value_type") != "timestamp_value":
        return None

    resultado = valor.timestamp_value.ToDatetime(
        tzinfo=timezone.utc
    )

    return resultado.astimezone(timezone.utc)


def obtener_periodo(fecha):

    return fecha.strftime("%Y-%m")


def obtener_rango_periodo(periodo):

    anio, mes = map(int, periodo.split("-"))

    fecha_inicio = datetime(
        anio, mes, 1, tzinfo=timezone.utc
    )

    if mes == 12:
        fecha_fin = datetime(
            anio + 1, 1, 1, tzinfo=timezone.utc
        )
    else:
        fecha_fin = datetime(
            anio, mes + 1, 1, tzinfo=timezone.utc
        )

    return fecha_inicio, fecha_fin


# --------------------------------------------------
# PROCESAR RESUMEN MENSUAL
# --------------------------------------------------

def procesar_resumen(periodo):

    fecha_inicio, fecha_fin = obtener_rango_periodo(periodo)

    consulta = (
        db.collection(COLECCION_MOVIMIENTOS)
        .where(filter=FieldFilter("fecha", ">=", fecha_inicio))
        .where(filter=FieldFilter("fecha", "<", fecha_fin))
    )

    transaccion = db.transaction(max_attempts=5)

    @firestore.transactional
    def recalcular(transaction):

        movimientos = transaction.get(consulta)

        ingresos = Decimal("0.00")
        gastos = Decimal("0.00")
        cantidad = 0

        for movimiento in movimientos:

            datos = movimiento.to_dict()

            try:
                monto = Decimal(str(datos.get("monto", 0)))
            except (InvalidOperation, ValueError):
                monto = Decimal("0.00")

            tipo = datos.get("tipo")

            if tipo == "ingreso":
                ingresos += monto

            elif tipo == "gasto":
                gastos += monto

            cantidad += 1

        resumen = {
            "periodo": periodo,
            "total_ingresos": float(ingresos.quantize(Decimal("0.01"))),
            "total_gastos": float(gastos.quantize(Decimal("0.01"))),
            "balance": float((ingresos - gastos).quantize(Decimal("0.01"))),
            "cantidad_movimientos": cantidad,
            "moneda": "PEN",
            "actualizado_en": firestore.SERVER_TIMESTAMP
        }

        referencia = (
            db.collection(COLECCION_RESUMENES)
            .document(periodo)
        )

        transaction.set(referencia, resumen)

        return resumen

    resultado = recalcular(transaccion)

    print(f"Resumen actualizado: {periodo}")
    print(f"Resultado: {resultado}")


# --------------------------------------------------
# CLOUD FUNCTION - FIRESTORE
# --------------------------------------------------

@functions_framework.cloud_event
def procesar_movimiento(cloud_event):

    # Decodificar evento Protobuf de Firestore
    firestore_payload = firestoredata.DocumentEventData()

    firestore_payload._pb.ParseFromString(cloud_event.data)

    evento = firestore_payload._pb

    documento_nuevo = (
        evento.value if evento.HasField("value") else None
    )

    documento_anterior = (
        evento.old_value if evento.HasField("old_value") else None
    )

    periodos = set()

    fecha_nueva = obtener_fecha_evento(documento_nuevo)
    fecha_anterior = obtener_fecha_evento(documento_anterior)

    if fecha_nueva:
        periodos.add(obtener_periodo(fecha_nueva))

    if fecha_anterior:
        periodos.add(obtener_periodo(fecha_anterior))

    if not periodos:
        print("No se encontraron fechas para procesar.")
        return

    for periodo in sorted(periodos):
        procesar_resumen(periodo)

    print("Procesamiento completado.")
