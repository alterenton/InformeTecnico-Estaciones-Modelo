
import requests
import re
import json
import pandas as pd
from urllib.parse import urljoin


# ==========================================
# 1. CONFIGURACIÓN
# ==========================================

URL = "https://ultimosismo.igp.gob.pe/productos/reportes-sismicos"
BASE_URL = "https://ultimosismo.igp.gob.pe"
ANIO = 2026


# ==========================================
# 2. OBTENER CONFIGURACIÓN DEL BACKEND
# ==========================================

sesion = requests.Session()

sesion.headers.update({
    "User-Agent": "Mozilla/5.0"
})

respuesta = sesion.get(URL, timeout=30)
respuesta.raise_for_status()

coincidencia = re.search(
    r'PATH_BACKEND\s*:\s*("(?:\\.|[^"])*"|null|undefined)',
    respuesta.text
)

if not coincidencia:
    raise ValueError("No se encontró PATH_BACKEND")

base_backend = json.loads(coincidencia.group(1))

if not base_backend or base_backend == "undefined":
    raise ValueError("Backend no configurado")


# ==========================================
# 3. DESCARGAR REPORTES SÍSMICOS
# ==========================================

url_api = urljoin(
    BASE_URL,
    f"{base_backend.strip('/')}/ultimo-sismo/ajaxb/{ANIO}"
)

respuesta_datos = sesion.get(url_api, timeout=30)
respuesta_datos.raise_for_status()

datos = respuesta_datos.json()

print("Reportes descargados:", len(datos))


# ==========================================
# 4. CONVERTIR A DATAFRAME
# ==========================================

df = pd.DataFrame(datos)


# ==========================================
# 5. PROCESAR FECHA Y HORA
# ==========================================

df["fecha"] = pd.to_datetime(
    df["fecha_local"], utc=True
).dt.strftime("%Y-%m-%d")

df["hora"] = pd.to_datetime(
    df["hora_local"], utc=True
).dt.strftime("%H:%M:%S")


# ==========================================
# 6. CONVERTIR CAMPOS NUMÉRICOS
# ==========================================

columnas_numericas = [
    "magnitud",
    "latitud",
    "longitud",
    "profundidad"
]

for columna in columnas_numericas:
    df[columna] = pd.to_numeric(
        df[columna],
        errors="coerce"
    )


# ==========================================
# 7. SELECCIONAR COLUMNAS
# ==========================================

columnas = [
    "codigo",
    "fecha",
    "hora",
    "latitud",
    "longitud",
    "magnitud",
    "profundidad",
    "referencia",
    "intensidad",
    "reporte_acelerometrico_pdf"
]

df = df[columnas]


# ==========================================
# 8. MOSTRAR Y GUARDAR RESULTADOS
# ==========================================

print("\nPrimeros registros:")
print(df.head())

print("\nTotal de registros:", len(df))

df.to_csv(
    f"reportes_sismicos_{ANIO}.csv",
    index=False,
    encoding="utf-8-sig"
)
