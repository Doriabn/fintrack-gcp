# 💰 FinTrack - Gestor de Finanzas Personales en Google Cloud Platform

## 1. Problemática (AS-IS)

La gestión de las finanzas personales suele realizarse mediante hojas de cálculo o registros manuales, lo que puede generar dificultades para mantener un historial organizado de ingresos y gastos.

Entre los principales problemas identificados se encuentran:

- **Registro manual:** La información financiera debe ingresarse y organizarse manualmente.
- **Información dispersa:** Los movimientos y comprobantes pueden almacenarse en diferentes ubicaciones.
- **Análisis limitado:** El seguimiento de ingresos, gastos y ahorros requiere cálculos y actualizaciones constantes.
- **Falta de automatización:** La consolidación de información y actualización de resúmenes financieros depende de procesos manuales.

## 2. Arquitectura de la Solución (TO-BE)

Se diseñó e implementó una aplicación de gestión financiera personal utilizando **Google Cloud Platform (GCP)**, integrando servicios serverless y una arquitectura orientada a eventos para automatizar el procesamiento y la consolidación de información financiera.

La solución permite registrar movimientos, almacenar comprobantes y actualizar automáticamente los resúmenes mensuales mediante servicios administrados de Google Cloud.

### Diagrama de Arquitectura

![Arquitectura de FinTrack](assets/arquitectura-fintrack.png)

### Componentes y Justificación

- **Streamlit (Aplicación Web):** Interfaz de usuario que permite registrar, consultar, actualizar y eliminar movimientos financieros, además de visualizar indicadores y gráficos de ingresos y gastos.

- **Cloud Firestore (Base de Datos NoSQL):** Almacena los movimientos financieros y los resúmenes mensuales. Permite gestionar la información de manera flexible y escalable.

- **Cloud Storage (Almacenamiento de Objetos):** Repositorio utilizado para almacenar los comprobantes asociados a los movimientos financieros, como archivos e imágenes.

- **Eventarc (Gestión de Eventos):** Detecta los eventos de escritura generados en la colección de movimientos de Firestore y los dirige hacia la función correspondiente.

- **Cloud Functions Gen 2 (Procesamiento Serverless):** Ejecuta automáticamente la lógica de procesamiento cuando se registra, modifica o elimina un movimiento. Consolida los ingresos y gastos del periodo y actualiza el resumen mensual en Firestore.

## 🔄 3. Flujo de los Datos

1. El usuario interactúa con la aplicación web desarrollada en **Streamlit**.
2. Los movimientos financieros se registran en **Cloud Firestore**, mientras que los comprobantes se almacenan en **Cloud Storage**.
3. Cuando ocurre una escritura en la colección de movimientos, **Eventarc** detecta el evento y activa el proceso correspondiente.
4. **Cloud Functions Gen 2** recibe el evento, identifica el periodo afectado y consulta los movimientos financieros registrados.
5. La función consolida los ingresos, gastos, balance y cantidad de movimientos del periodo.
6. El resumen mensual se actualiza en una colección específica de **Cloud Firestore**.
7. La aplicación consulta la información consolidada y presenta los indicadores financieros y gráficos en el dashboard.

## ⚙️ 4. Tecnologías Utilizadas

| Tecnología | Uso |
|---|---|
| Python | Lenguaje principal de desarrollo |
| Streamlit | Desarrollo de la aplicación web |
| Pandas | Manipulación y análisis de datos |
| Plotly | Visualización de información financiera |
| Google Cloud Firestore | Base de datos NoSQL |
| Google Cloud Storage | Almacenamiento de comprobantes |
| Eventarc | Enrutamiento de eventos |
| Cloud Functions Gen 2 | Procesamiento automatizado |
| Google Cloud CLI | Administración y configuración de GCP |
| Git y GitHub | Control de versiones |

## 📊 5. Funcionalidades Principales

- Registro de ingresos y gastos.
- Consulta, actualización y eliminación de movimientos financieros.
- Clasificación de movimientos por categorías.
- Adjuntar y gestionar comprobantes.
- Dashboard con indicadores de ingresos, gastos, ahorros y balance.
- Análisis histórico por periodos mensuales.
- Actualización automatizada de resúmenes financieros mediante eventos de GCP.

## 🗂️ 6. Estructura del Proyecto

```text
personal-finance-tracker/
│
├── app.py
│
├── config/
│   └── settings.py
│
├── services/
│   ├── firestore_service.py
│   └── storage_service.py
│
├── functions/
│   ├── main.py
│   └── requirements.txt
│
├── .env.example
├── .gitignore
└── requirements.txt
```

## 🚀 7. Instalación y Ejecución

### Requisitos previos

- Python 3.12 o superior.
- Google Cloud CLI.
- Un proyecto configurado en Google Cloud Platform.
- Servicios de Firestore y Cloud Storage habilitados.
- Credenciales con permisos para acceder a los recursos de GCP.

### 1. Clonar el repositorio

```bash
git clone https://github.com/Doriabn/fintrack-gcp.git
cd fintrack-gcp
```

### 2. Crear un entorno virtual

```bash
python -m venv venv
```

Activar el entorno virtual en Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Crear un archivo `.env` en la raíz del proyecto tomando como referencia `.env.example`.

```env
PROJECT_ID=your-gcp-project-id
BUCKET_NAME=your-storage-bucket
GOOGLE_CLOUD_LOCATION=us-central1
```

### 5. Autenticarse en Google Cloud

```bash
gcloud auth application-default login
```

Configurar el proyecto:

```bash
gcloud config set project YOUR_PROJECT_ID
```

### 6. Ejecutar la aplicación

```bash
streamlit run app.py
```

## 🔐 8. Seguridad y Buenas Prácticas

- Gestión de credenciales mediante autenticación de Google Cloud.
- Uso de variables de entorno para la configuración del proyecto.
- Exclusión de archivos sensibles mediante `.gitignore`.
- Separación de responsabilidades entre aplicación, servicios y procesamiento automatizado.
- Uso de cuentas de servicio y permisos IAM para la comunicación entre componentes de GCP.

---

**Desarrollado como proyecto práctico de Cloud Engineering, automatización y gestión de datos utilizando Google Cloud Platform.**
