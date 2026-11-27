
import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import datetime, date
from services.firestore_service import (registrar_movimiento,obtener_movimientos,actualizar_movimiento,eliminar_movimiento,obtener_resumen_mensual)
from services.storage_service import subir_comprobante, eliminar_comprobante,descargar_comprobante
# --------------------------------------------------
# CONFIGURACION GENERAL
# --------------------------------------------------

st.set_page_config(
    page_title="Dorian K. | Mis Finanzas Personales",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>

    /* =========================================
    VARIABLES DE COLOR SEGUN EL TEMA
    ========================================= */

    .stApp {
        background-color: var(--background-color);
        color: var(--text-color);
    }

    /* =========================================
    MENU LATERAL
    ========================================= */

    [data-testid="stSidebar"] {
        background-color: #17243A;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF;
    }

    /* =========================================
    TITULOS
    ========================================= */

    .main-title {
        color: var(--text-color);
        font-size: 30px;
        font-weight: 750;
        margin-bottom: 0;
    }

    .subtitle {
        color: var(--secondary-text-color);
        font-size: 14px;
    }

    /* =========================================
    TARJETAS DE METRICAS
    ========================================= */

    [data-testid="stMetric"] {
        background-color: var(--secondary-background-color);
        padding: 18px;
        border-radius: 12px;
        border: 1px solid var(--border-color);
        color: var(--text-color);
    }

    /* =========================================
    FORMULARIOS
    ========================================= */

    div[data-testid="stForm"] {
        background-color: var(--secondary-background-color);
        padding: 20px;
        border-radius: 12px;
        border: 1px solid var(--border-color);
    }

    /* =========================================
    TABLAS
    ========================================= */

    [data-testid="stDataFrame"] {
        border: 1px solid var(--border-color);
        border-radius: 10px;
    }

    /* =========================================
    CONTENEDORES
    ========================================= */

    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: var(--border-color);
    }

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# CONFIGURACION DE CATEGORIAS
# --------------------------------------------------

CATEGORIAS_GASTOS = [
    "Alimentación",
    "Transporte",
    "Vivienda",
    "Servicios",
    "Salud",
    "Educación",
    "Entretenimiento",
    "Compras",
    "Otros"
]

CATEGORIAS_INGRESOS = [
    "Sueldo",
    "Bonificaciones",
    "Inversiones",
    "Negocio",
    "Otros"
]


# --------------------------------------------------
# FUNCIONES AUXILIARES
# --------------------------------------------------

@st.cache_data(ttl=30)
def cargar_movimientos():
    movimientos = obtener_movimientos()
    return pd.DataFrame(movimientos)


def formato_soles(valor):
    return f"S/ {valor:,.2f}"


def preparar_datos(df):
    if df.empty:
        return df

    df = df.copy()

    df["monto"] = pd.to_numeric(
        df["monto"], errors="coerce"
    ).fillna(0)

    df["fecha"] = pd.to_datetime(
        df["fecha"], errors="coerce"
    )

    df = df.dropna(subset=["fecha"])

    return df


# --------------------------------------------------
# MENU LATERAL
# --------------------------------------------------

with st.sidebar:

    st.markdown("# 💰")
    st.caption("MIS FINANZAS PERSONALES")

    st.divider()

    pagina = st.radio(
        "MENÚ PRINCIPAL",
        [
            "Dashboard",
            "Movimientos",
            "Nuevo registro",
            "Reportes"
        ],
        label_visibility="visible"
    )

    st.divider()

    st.caption("MONEDA PRINCIPAL")
    st.markdown("### 🇵🇪 Sol peruano (PEN)")

    st.caption("FinTrack v1.0")


# --------------------------------------------------
# CARGAR INFORMACION
# --------------------------------------------------

try:
    df = cargar_movimientos()
    df = preparar_datos(df)

except Exception as error:
    st.error(f"No se pudieron cargar los movimientos: {error}")
    st.stop()


# --------------------------------------------------
# PAGINA: NUEVO REGISTRO
# --------------------------------------------------

if pagina == "Nuevo registro":

    st.markdown(
        '<p class="main-title">Nuevo movimiento</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">Registra tus ingresos y gastos personales.</p>',
        unsafe_allow_html=True
    )

    tipo = st.radio(
        "Tipo de movimiento",
        ["Gasto", "Ingreso"],
        horizontal=True
    )

    categorias = (
        CATEGORIAS_GASTOS
        if tipo == "Gasto"
        else CATEGORIAS_INGRESOS
    )

    with st.form("form_movimiento"):

        descripcion = st.text_input(
            "Descripción",
            placeholder="Ej. Almuerzo, sueldo, transporte..."
        )

        comprobante = st.file_uploader(
            "Adjuntar comprobante",
            type=["pdf", "jpg", "jpeg", "png"],
            help="Puedes adjuntar una boleta, factura o fotografía."
        )

        col1, col2 = st.columns(2)

        with col1:
            monto = st.number_input(
                "Monto (S/)",
                min_value=0.01,
                step=1.00,
                format="%.2f"
            )

        with col2:
            categoria = st.selectbox(
                "Categoría",
                categorias
            )

        fecha = st.date_input(
            "Fecha del movimiento",
            value=date.today()
        )

        observacion = st.text_area(
            "Observaciones (opcional)"
        )

        guardar = st.form_submit_button(
            "Guardar movimiento",
            use_container_width=True
        )

    # Procesamiento del formulario
    if guardar:

        if not descripcion.strip():
            st.error("Ingresa una descripción.")

        elif monto <= 0:
            st.error("El monto debe ser mayor a cero.")

        else:

            ruta_comprobante = None

            try:
                # Subir comprobante a Cloud Storage
                if comprobante is not None:
                    ruta_comprobante = subir_comprobante(comprobante)

                # Preparar información del movimiento
                datos = {
                    "tipo": tipo.lower(),
                    "descripcion": descripcion.strip(),
                    "monto": float(monto),
                    "categoria": categoria,
                    "fecha": datetime.combine(
                        fecha, datetime.min.time()
                    ),
                    "observacion": observacion.strip(),
                    "moneda": "PEN",
                    "comprobante": ruta_comprobante,
                    "creado_en": datetime.now()
                }

                # Registrar movimiento en Firestore
                registrar_movimiento(datos)

                cargar_movimientos.clear()

                st.success(
                    "¡Movimiento registrado correctamente!"
                )

            except Exception as error:

                # Si falla Firestore, limpiar el archivo subido
                if ruta_comprobante is not None:
                    try:
                        eliminar_comprobante(ruta_comprobante)
                    except Exception:
                        pass

                st.error(
                    f"No se pudo registrar el movimiento: {error}"
                )

# --------------------------------------------------
# PAGINA: DASHBOARD
# --------------------------------------------------

elif pagina == "Dashboard":

    st.markdown(
        '<p class="main-title">Resumen financiero</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">Control general de tus finanzas personales · PEN</p>',
        unsafe_allow_html=True
    )

   
    # --------------------------------------------------
    # FILTRO DE PERIODO
    # --------------------------------------------------

    hoy = date.today()
    mes_hoy = pd.Period(hoy, freq="M")

    if not df.empty:

        fechas = pd.to_datetime(df["fecha"], errors="coerce")

        periodos_disponibles = (
            fechas.dropna()
            .dt.to_period("M")
            .unique()
            .tolist()
        )

    else:

        periodos_disponibles = []

    periodos_disponibles = sorted(
        set(periodos_disponibles + [mes_hoy]),
        reverse=True
    )

    mes_actual = st.selectbox(
        "Periodo de análisis",
        options=periodos_disponibles,
        index=0,
        format_func=lambda periodo: periodo.strftime("%m/%Y")
    )

    mes_anterior = mes_actual - 1
   
    # --------------------------------------------------
    # CALCULO DE INDICADORES
    # --------------------------------------------------

    # Consultar resúmenes generados por Cloud Function
    resumen_actual = obtener_resumen_mensual(str(mes_actual))
    resumen_anterior = obtener_resumen_mensual(str(mes_anterior))

    # Mantener el DataFrame para análisis histórico
    if not df.empty:

        datos = df.copy()
        datos["mes"] = datos["fecha"].dt.to_period("M")

        movimientos_mes = datos[datos["mes"] == mes_actual]
        movimientos_anterior = datos[datos["mes"] == mes_anterior]

        # Balance acumulado histórico
        saldo_total = (
            datos.loc[datos["tipo"] == "ingreso", "monto"].sum()
            - datos.loc[datos["tipo"] == "gasto", "monto"].sum()
        )

        # Valores de respaldo si todavía no existe el resumen
        ingresos_respaldo = movimientos_mes.loc[
            movimientos_mes["tipo"] == "ingreso", "monto"
        ].sum()

        gastos_respaldo = movimientos_mes.loc[
            movimientos_mes["tipo"] == "gasto", "monto"
        ].sum()

        ingresos_anterior_respaldo = movimientos_anterior.loc[
            movimientos_anterior["tipo"] == "ingreso", "monto"
        ].sum()

        gastos_anterior_respaldo = movimientos_anterior.loc[
            movimientos_anterior["tipo"] == "gasto", "monto"
        ].sum()

    else:

        datos = pd.DataFrame()
        movimientos_mes = pd.DataFrame()
        movimientos_anterior = pd.DataFrame()

        saldo_total = 0

        ingresos_respaldo = 0
        gastos_respaldo = 0
        ingresos_anterior_respaldo = 0
        gastos_anterior_respaldo = 0

    # Priorizar los resúmenes de Firestore
    ingresos = (
        resumen_actual.get("total_ingresos", 0)
        if resumen_actual is not None
        else ingresos_respaldo
    )

    gastos = (
        resumen_actual.get("total_gastos", 0)
        if resumen_actual is not None
        else gastos_respaldo
    )

    cantidad = (
        resumen_actual.get("cantidad_movimientos", 0)
        if resumen_actual is not None
        else len(movimientos_mes)
    )

    ingresos_anterior = (
        resumen_anterior.get("total_ingresos", 0)
        if resumen_anterior is not None
        else ingresos_anterior_respaldo
    )

    gastos_anterior = (
        resumen_anterior.get("total_gastos", 0)
        if resumen_anterior is not None
        else gastos_anterior_respaldo
    )

    # Ahorro mensual
    ahorro = ingresos - gastos

    porcentaje_ahorro = (
        (ahorro / ingresos) * 100 if ingresos > 0 else 0
    )

    # --------------------------------------------------
    # FUNCION DE COMPARACION MENSUAL
    # --------------------------------------------------

    def calcular_variacion(actual, anterior):

        if anterior == 0:
            return "Sin referencia" if actual == 0 else "Nuevo este mes"

        variacion = ((actual - anterior) / anterior) * 100

        return f"{variacion:+.1f}% vs. mes anterior"

    # --------------------------------------------------
    # TARJETAS PRINCIPALES
    # --------------------------------------------------

    st.subheader("Indicadores financieros")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Balance acumulado",
            formato_soles(saldo_total),
            help="Ingresos acumulados menos gastos acumulados."
        )

    with col2:
        st.metric(
            "Ingresos del mes",
            formato_soles(ingresos),
            delta=calcular_variacion(ingresos, ingresos_anterior)
        )

    with col3:
        st.metric(
            "Gastos del mes",
            formato_soles(gastos),
            delta=calcular_variacion(gastos, gastos_anterior),
            delta_color="inverse"
        )

    with col4:
        st.metric(
            "Movimientos del mes",
            cantidad
        )

    st.divider()

    # --------------------------------------------------
    # AHORRO Y COMPARACION MENSUAL
    # --------------------------------------------------

    col1, col2 = st.columns([1, 1])

    with col1:

        st.subheader("Ahorro del mes")

        st.metric(
            "Ahorro disponible",
            formato_soles(ahorro)
        )

        st.progress(
            min(max(porcentaje_ahorro / 100, 0), 1)
        )

        st.caption(
            f"Porcentaje de ahorro: {porcentaje_ahorro:.1f}% de tus ingresos"
        )

    with col2:

        st.subheader("Comparación con el mes anterior")

        comp1, comp2 = st.columns(2)

        comp1.metric(
            "Ingresos anteriores",
            formato_soles(ingresos_anterior)
        )

        comp2.metric(
            "Gastos anteriores",
            formato_soles(gastos_anterior)
        )

        st.caption(
            f"Periodo anterior: {mes_anterior.strftime('%m/%Y')}"
        )

    st.divider()


# --------------------------------------------------
# EVOLUCION DE INGRESOS Y GASTOS
# --------------------------------------------------

    st.subheader("Evolución financiera")

    if not datos.empty:

        meses = pd.period_range(
            end=mes_actual,
            periods=6,
            freq="M"
        )

        evolucion = (
            datos.groupby(["mes", "tipo"])["monto"]
            .sum()
            .unstack(fill_value=0)
            .reindex(meses, fill_value=0)
        )

        # Recuperar el periodo como columna
        evolucion = evolucion.rename_axis("mes").reset_index()

        evolucion["mes"] = evolucion["mes"].astype(str)

        for columna in ["ingreso", "gasto"]:
            if columna not in evolucion.columns:
                evolucion[columna] = 0

        evolucion = evolucion.rename(
            columns={
                "ingreso": "Ingresos",
                "gasto": "Gastos"
            }
        )

        evolucion = evolucion.melt(
            id_vars="mes",
            value_vars=["Ingresos", "Gastos"],
            var_name="Tipo",
            value_name="Monto"
        )

        fig = px.bar(
            evolucion,
            x="mes",
            y="Monto",
            color="Tipo",
            barmode="group",
            color_discrete_map={
                "Ingresos": "#159B72",
                "Gastos": "#D65B67"
            },
            labels={
                "mes": "Periodo",
                "Monto": "Monto (S/)",
                "Tipo": "Movimiento"
            },
            text_auto=".2f"
        )

        fig.update_layout(
            template="plotly_dark" if st.get_option("theme.base") == "dark" else "plotly_white",
            margin=dict(l=10, r=10, t=20, b=10),
            legend_title_text="",
            xaxis_title="",
            yaxis_title="Soles (S/)",
            hovermode="x unified"
        )

        fig.update_traces(
            textposition="outside"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )
    else:

        st.info("Registra movimientos para visualizar tu evolución financiera.")


    # --------------------------------------------------
    # GASTOS POR CATEGORIA
    # --------------------------------------------------

    col1, col2 = st.columns([1, 1])

    with col1:

        st.subheader("Gastos por categoría")

        gastos_categoria = movimientos_mes[
            movimientos_mes["tipo"] == "gasto"
        ].copy() if not movimientos_mes.empty else pd.DataFrame()

        if not gastos_categoria.empty:

            gastos_categoria["categoria"] = (
                gastos_categoria["categoria"].fillna("Sin categoría")
            )

            gastos_categoria = (
                gastos_categoria.groupby("categoria")["monto"]
                .sum()
                .reset_index()
            )

            fig = px.pie(
                gastos_categoria,
                names="categoria",
                values="monto",
                hole=0.60,
                color_discrete_sequence=px.colors.qualitative.Pastel
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent+label",
                hovertemplate="%{label}<br>S/ %{value:.2f}<extra></extra>"
            )

            fig.update_layout(
                template="plotly_dark" if st.get_option("theme.base") == "dark" else "plotly_white",
                margin=dict(l=10, r=10, t=20, b=10),
                showlegend=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info("No hay movimientos registrados en este periodo.")

    # --------------------------------------------------
    # ULTIMOS MOVIMIENTOS
    # --------------------------------------------------

    with col2:

        st.subheader("Últimos movimientos")

        if not movimientos_mes.empty:

            ultimos = movimientos_mes.sort_values(
                "fecha",
                ascending=False
            ).head(5).copy()

            ultimos["fecha"] = ultimos["fecha"].dt.strftime("%d/%m/%Y")

            ultimos["tipo"] = ultimos["tipo"].str.capitalize()

            ultimos["monto"] = ultimos["monto"].apply(formato_soles)

            ultimos = ultimos.rename(
                columns={
                    "fecha": "Fecha",
                    "tipo": "Tipo",
                    "descripcion": "Descripción",
                    "categoria": "Categoría",
                    "monto": "Monto"
                }
            )

            st.dataframe(
                ultimos[
                    ["Fecha", "Tipo", "Descripción", "Categoría", "Monto"]
                ],
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("Aún no tienes movimientos registrados.")

# --------------------------------------------------
# PAGINA: MOVIMIENTOS
# --------------------------------------------------
  
elif pagina == "Movimientos":
    st.title("📋 Gestión de movimientos")
    st.caption("Consulta, edita y elimina tus ingresos y gastos.")

    if df.empty:
        st.info("Todavía no tienes movimientos registrados.")
    else:
        filtro = st.selectbox(
            "Filtrar movimientos",
            ["Todos", "Gastos", "Ingresos"]
        )

        df_filtrado = df.copy()

        if filtro == "Gastos":
            df_filtrado = df_filtrado[df_filtrado["tipo"] == "gasto"]
        elif filtro == "Ingresos":
            df_filtrado = df_filtrado[df_filtrado["tipo"] == "ingreso"]

        st.dataframe(
            df_filtrado,
            use_container_width=True,
            hide_index=True
        )

        st.divider()
        st.subheader("Administrar movimiento")

        opciones = {
            f'{fila["fecha"].strftime("%d/%m/%Y")} | '
            f'{fila["descripcion"]} | '
            f'{formato_soles(fila["monto"])}': fila["id"]
            for _, fila in df_filtrado.iterrows()
        }

        if opciones:
            seleccion = st.selectbox(
                "Selecciona un movimiento",
                list(opciones.keys())
            )

            movimiento_id = opciones[seleccion]

            movimiento = df_filtrado[
                df_filtrado["id"] == movimiento_id
            ].iloc[0]

            # Consultar comprobante asociado
            st.divider()
            st.markdown("### 📎 Comprobante adjunto")

            ruta_comprobante = movimiento.get("comprobante")

            if isinstance(ruta_comprobante, str) and ruta_comprobante.strip():

                try:
                    archivo_bytes = descargar_comprobante(ruta_comprobante)

                    if archivo_bytes is not None:

                        nombre_archivo = ruta_comprobante.split("/")[-1]
                        extension = nombre_archivo.split(".")[-1].lower()

                        if extension in ["jpg", "jpeg", "png"]:
                            st.image(
                                archivo_bytes,
                                caption="Comprobante del movimiento",
                                use_container_width=True
                            )

                        elif extension == "pdf":
                            st.info("Comprobante en formato PDF.")

                        st.download_button(
                            label="⬇️ Descargar comprobante",
                            data=archivo_bytes,
                            file_name=nombre_archivo,
                            mime=(
                                "application/pdf"
                                if extension == "pdf"
                                else f"image/{'jpeg' if extension == 'jpg' else extension}"
                            ),
                            use_container_width=True
                        )

                    else:
                        st.warning("No se encontró el archivo en Cloud Storage.")

                except Exception as e:
                    st.error(f"No se pudo cargar el comprobante: {e}")

            else:
                st.info("Este movimiento no tiene un comprobante adjunto.")

            with st.form("form_editar_movimiento"):
                st.markdown("### Editar información")

                nueva_descripcion = st.text_input(
                    "Descripción",
                    value=movimiento["descripcion"]
                )

                nuevo_monto = st.number_input(
                    "Monto (S/)",
                    min_value=0.01,
                    value=float(movimiento["monto"]),
                    step=1.0
                )

                categorias = (
                    CATEGORIAS_GASTOS
                    if movimiento["tipo"] == "gasto"
                    else CATEGORIAS_INGRESOS
                )

                categoria_actual = movimiento["categoria"]

                indice_categoria = (
                    categorias.index(categoria_actual)
                    if categoria_actual in categorias
                    else 0
                )

                nueva_categoria = st.selectbox(
                    "Categoría",
                    categorias,
                    index=indice_categoria
                )

                nueva_fecha = st.date_input(
                    "Fecha",
                    value=movimiento["fecha"].date()
                )

                nueva_observacion = st.text_area(
                    "Observación",
                    value=movimiento.get("observacion", "")
                )

                guardar = st.form_submit_button(
                    "💾 Guardar cambios",
                    use_container_width=True
                )

                if guardar:
                    if not nueva_descripcion.strip():
                        st.error("La descripción no puede estar vacía.")
                    else:
                        nuevos_datos = {
                            "descripcion": nueva_descripcion.strip(),
                            "monto": float(nuevo_monto),
                            "categoria": nueva_categoria,
                            "fecha": datetime.combine(
                                nueva_fecha,
                                datetime.min.time()
                            ),
                            "observacion": nueva_observacion.strip()
                        }

                        try:
                            actualizar_movimiento(
                                movimiento_id,
                                nuevos_datos
                            )

                            cargar_movimientos.clear()
                            st.success("Movimiento actualizado correctamente.")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Error al actualizar: {e}")

            st.divider()
            st.markdown("### Eliminar movimiento")

            confirmar = st.checkbox(
                "Confirmo que deseo eliminar este movimiento."
            )

            if st.button(
                "🗑️ Eliminar movimiento",
                disabled=not confirmar,
                use_container_width=True,
                type="primary"
            ):
                try:
                    # Obtener la ruta del comprobante
                    ruta_comprobante = movimiento.get("comprobante")

                    # Eliminar comprobante de Cloud Storage
                    if isinstance(ruta_comprobante, str) and ruta_comprobante.strip():
                        eliminar_comprobante(ruta_comprobante)

                    # Eliminar movimiento de Firestore
                    eliminar_movimiento(movimiento_id)

                    cargar_movimientos.clear()

                    st.success(
                        "Movimiento y comprobante eliminados correctamente."
                    )

                    st.rerun()

                except Exception as e:
                    st.error(f"Error al eliminar: {e}")



# --------------------------------------------------
# PAGINA: REPORTES
# --------------------------------------------------

elif pagina == "Reportes":

    st.markdown(
        '<p class="main-title">Reportes financieros</p>',
        unsafe_allow_html=True
    )

    if not df.empty:

        resumen_mensual = (
            df.assign(
                mes=df["fecha"].dt.strftime("%Y-%m")
            )
            .pivot_table(
                index="mes",
                columns="tipo",
                values="monto",
                aggfunc="sum",
                fill_value=0
            )
            .reset_index()
        )

        st.subheader("Evolución mensual")

        columnas_grafico = [
            columna
            for columna in ["ingreso", "gasto"]
            if columna in resumen_mensual.columns
        ]

        if columnas_grafico:

            fig = px.line(
                resumen_mensual,
                x="mes",
                y=columnas_grafico,
                markers=True
            )

            fig.update_layout(
                template="plotly_dark" if st.get_option("theme.base") == "dark" else "plotly_white",
                yaxis_title="Soles (S/)",
                xaxis_title="Mes"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.dataframe(
            resumen_mensual,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Necesitas registrar movimientos para generar reportes.")