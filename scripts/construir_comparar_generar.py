
from pathlib import Path
import re
import pandas as pd
from obspy import read, UTCDateTime

import requests

import json

from urllib.parse import urljoin

# ==========================================================
# CONFIGURACIÓN
# ==========================================================

CARPETA = Path(
    r"C:\Users\Hyerson\Documents\Informes_Mantenimientos\RPMNTTO-2026-062__AliagaInvent\Sotano\Datos"
)

DURACION_MIN = 3540
DURACION_MAX = 3660


# ==========================================================
# 1. IDENTIFICAR ARCHIVOS MINISEED
# ==========================================================

patron = re.compile(
    r"^(?P<codigo>[^.]+)\."
    r"(?P<estacion>[^.]+)\."
    r"(?P<canal>[^.]+)\."
    r"(?P<ubicacion>[^.]*)\."
    r"(?P<fecha>\d{8})_"
    r"(?P<hora>\d{6})\.mseed$"
)

# ==========================================================
# DIAGNÓSTICO DE ARCHIVOS
# ==========================================================

archivos_encontrados = list(CARPETA.glob("*"))

print("Carpeta:", CARPETA)
print("¿Existe la carpeta?:", CARPETA.exists())
print("Total de elementos:", len(archivos_encontrados))

# for archivo in archivos_encontrados[:10]:
#     print("Archivo:", archivo.name)
#     print("Coincide con patrón:", bool(patron.match(archivo.name)))


# ==========================================================
# 1. IDENTIFICAR ARCHIVOS MINISEED POR SU NOMBRE
# ==========================================================

inventario = []

for archivo in CARPETA.glob("*.mseed"):

    coincidencia = patron.match(archivo.name)

    if not coincidencia:
        continue

    registro = coincidencia.groupdict()

    registro["archivo"] = archivo.name
    registro["ruta"] = archivo

    # Fecha y hora extraídas del nombre
    registro["inicio_nominal"] = pd.to_datetime(
        registro["fecha"] + registro["hora"],
        format="%Y%m%d%H%M%S"
    )

    inventario.append(registro)


df_archivos = pd.DataFrame(inventario)

print(df_archivos.head())
print("\nArchivos identificados:", len(df_archivos))


# ==========================================================
# 2. DESCARTAR REGISTROS QUE NO DUREN APROXIMADAMENTE 1 H
# ==========================================================



# ==========================================================
# 3. CARGAR INVENTARIO DE EVENTOS
# ==========================================================

# Aquí utilizamos el DataFrame generado por el otro script.
# Se asume que contiene una columna llamada fecha_hora.

# Ejemplo si el inventario está guardado en CSV:
#
# df_eventos = pd.read_csv("eventos_sismicos.csv")
#
# df_eventos["fecha_hora"] = pd.to_datetime(
#     df_eventos["fecha_hora"], utc=True
# )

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

# ==========================================================
# PREPARAR FECHA Y HORA PARA LA COMPARACIÓN
# ==========================================================

tiempo_eventos = pd.to_datetime(
    df["fecha"] + " " + df["hora"],
    utc=True
)

# ==========================================
# RESULTADOS
# ==========================================

print("\nEventos encontrados:")
print(df.head())

print("\nTotal de eventos:", len(df))


# Si ya tienes df_eventos en memoria, no necesitas cargarlo.

# df_eventos["fecha_hora"] = pd.to_datetime(
#     df_eventos["fecha_hora"], utc=True
# )



# ==========================================================
# 4. BUSCAR ARCHIVOS CANDIDATOS POR FECHA Y HORA
# ==========================================================

resultados = []
archivos_inspeccionados = set()

for indice, evento in df.iterrows():

    fecha_evento = pd.to_datetime(
        evento["fecha"] + " " + evento["hora"],
        utc=True
    )

    # Buscar archivos cuya hora nominal sea anterior
    # o igual al evento y no más de una hora antes.
    candidatos = df_archivos[
        (df_archivos["inicio_nominal"] <= fecha_evento.tz_localize(None)) &
        (
            df_archivos["inicio_nominal"] >=
            fecha_evento.tz_localize(None) - pd.Timedelta(hours=1)
        )
    ]

    for _, archivo in candidatos.iterrows():

        ruta = archivo["ruta"]

        archivos_inspeccionados.add(ruta)

        try:
            st = read(str(ruta), headonly=True)

            for tr in st:

                inicio_real = pd.to_datetime(
                    str(tr.stats.starttime),
                    utc=True
                )

                final_real = pd.to_datetime(
                    str(tr.stats.endtime),
                    utc=True
                )

                duracion = (
                    tr.stats.endtime - tr.stats.starttime
                )

                # Verificar duración
                if not DURACION_MIN <= duracion <= DURACION_MAX:
                    continue

                # Verificar que el evento esté dentro del registro
                if not (inicio_real <= fecha_evento <= final_real):
                    continue

                resultados.append({
                    "evento_id": indice,
                    "fecha": evento["fecha"],
                    "hora": evento["hora"],
                    "magnitud": evento["magnitud"],
                    "referencia": evento["referencia"],
                    "archivo": archivo["archivo"],
                    "codigo": archivo["codigo"],
                    "estacion": archivo["estacion"],
                    "canal": archivo["canal"],
                    "ubicacion": archivo["ubicacion"],
                    "inicio": inicio_real,
                    "final": final_real,
                    "duracion": duracion,
                    "ruta": ruta
                })

        except Exception as e:
            print(f"Error leyendo {ruta.name}: {e}")


df_resultados = pd.DataFrame(resultados)

# ==========================================================
# 5. CLASIFICAR COBERTURA DE COMPONENTES
# ==========================================================

# Extraer la componente a partir del último carácter del canal
df_resultados["componente"] = df_resultados["canal"].str[-1]

# Componentes que esperamos encontrar
componentes_esperadas = {"Z", "N", "E"}

# Agrupar por evento y estación
df_cobertura = (
    df_resultados
    .groupby(
        [
            "evento_id",
            "fecha",
            "hora",
            "magnitud",
            "referencia",
            "codigo",
            "estacion",
            "ubicacion"
        ],
        dropna=False
    )
    .agg(
        componentes=(
            "componente",
            lambda x: sorted(set(x))
        ),
        cantidad_componentes=(
            "componente",
            "nunique"
        ),
        archivos=(
            "archivo",
            lambda x: list(dict.fromkeys(x))
        )
    )
    .reset_index()
)

# Clasificar cobertura
df_cobertura["estado"] = df_cobertura["componentes"].apply(
    lambda x: (
        "Completo"
        if componentes_esperadas.issubset(set(x))
        else "Parcial"
    )
)

print("\nCobertura por evento y estación:")
print(df_cobertura.head().to_string(index=False))

print("\nResumen de cobertura:")
print(df_cobertura["estado"].value_counts())
