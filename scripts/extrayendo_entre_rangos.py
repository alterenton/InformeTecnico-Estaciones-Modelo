
import requests
import re
import json
import pandas as pd
from urllib.parse import urljoin


# ==========================================
# CONFIGURACIÓN
# ==========================================

URL = "https://ultimosismo.igp.gob.pe/productos/reportes-sismicos"
BASE_URL = "https://ultimosismo.igp.gob.pe"

FECHA_INICIO = "2024-07-24"
FECHA_FIN = "2026-10-26"


# ==========================================
# OBTENER CONFIGURACIÓN DEL BACKEND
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
# DESCARGAR REPORTES POR AÑO
# ==========================================

inicio = pd.Timestamp(FECHA_INICIO)
fin = pd.Timestamp(FECHA_FIN)

if inicio > fin:
    raise ValueError("La fecha inicial es posterior a la fecha final")

# Obtener todos los años del intervalo
anios = range(inicio.year, fin.year + 1)

reportes = []

for anio in anios:

    url_api = urljoin(
        BASE_URL,
        f"{base_backend.strip('/')}/ultimo-sismo/ajaxb/{anio}"
    )

    respuesta = sesion.get(url_api, timeout=30)
    respuesta.raise_for_status()

    datos = respuesta.json()

    if not isinstance(datos, list):
        raise ValueError(f"Respuesta inesperada para el año {anio}")

    reportes.extend(datos)

    # print(f"Año {anio}: {len(datos)} reportes")


# ==========================================
# CONVERTIR A DATAFRAME
# ==========================================

df = pd.DataFrame(reportes)


# ==========================================
# PROCESAR FECHAS Y HORAS
# ==========================================

fecha = pd.to_datetime(df["fecha_local"], utc=True)

df["fecha"] = fecha.dt.strftime("%Y-%m-%d")

df["hora"] = pd.to_datetime(
    df["hora_local"], utc=True
).dt.strftime("%H:%M:%S")


# ==========================================
# FILTRAR POR RANGO DE FECHAS
# ==========================================

df = df[
    (fecha.dt.date >= inicio.date()) &
    (fecha.dt.date <= fin.date())
].copy()


# ==========================================
# CONVERTIR MAGNITUD
# ==========================================

df["magnitud"] = pd.to_numeric(
    df["magnitud"],
    errors="coerce"
)


# ==========================================
# SELECCIONAR COLUMNAS
# ==========================================

columnas = [
    "fecha",
    "hora",
    "magnitud",
    "referencia"
]

df = df[columnas]

# Ordenar
df = df.sort_values(
    by=["fecha", "hora"]
).reset_index(drop=True)

df = df[df["referencia"].str.contains(r"-\s*Lima\s*$", case=False, na=False)]

df = df[df["magnitud"] >= 4.0]

# ==========================================
# RESULTADOS
# ==========================================

# print("\nEventos encontrados:")
# print(df)

# print("\nTotal de eventos:", len(df))


def recolectar_eventos():

    # Aquí colocas toda la lógica del primer código:
    # 1. Obtener PATH_BACKEND.
    # 2. Descargar los reportes por año.
    # 3. Construir el DataFrame.
    # 4. Procesar fechas y horas.
    # 5. Filtrar por rango, referencia y magnitud.

    # ... código de recolección que ya tienes ...

    # --------------------------------------------------
    # PREPARAR DATAFRAME PARA EL ANALIZADOR
    # --------------------------------------------------

    df = df.copy()

    # Unificar fecha y hora en una sola columna
    df["FECHA"] = pd.to_datetime(
        df["fecha"] + " " + df["hora"],
        errors="coerce"
    )

    # Adaptar nombres de columnas
    df = df.rename(columns={
        "referencia": "REFERENCIA",
        "magnitud": "MAGNITUD"
    })

    # Seleccionar únicamente lo que necesita
    # el segundo programa
    df = df[
        ["REFERENCIA", "MAGNITUD", "FECHA"]
    ].copy()

    df = df.dropna(
        subset=["FECHA", "MAGNITUD"]
    ).reset_index(drop=True)

    return df