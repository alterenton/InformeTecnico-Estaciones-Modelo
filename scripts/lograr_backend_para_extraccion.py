import requests
import re
import json
from urllib.parse import urljoin
import pandas as pd

# Dirección de la página del IGP
URL = "https://ultimosismo.igp.gob.pe/productos/reportes-sismicos"

# Crear una sesión
sesion = requests.Session()

sesion.headers.update({
    "User-Agent": "Mozilla/5.0"
})

# Descargar el HTML
respuesta = sesion.get(URL, timeout=30)
respuesta.raise_for_status()

# Buscar la dirección del backend
coincidencia = re.search(
    r'PATH_BACKEND\s*:\s*("(?:\\.|[^"])*"|null|undefined)',
    respuesta.text
)

if not coincidencia:
    raise ValueError("No se encontró PATH_BACKEND")

base_backend = json.loads(coincidencia.group(1))

# print("Backend:", base_backend)


# Dirección principal del servidor
base_url = "https://ultimosismo.igp.gob.pe"

# Año que queremos consultar
anio = 2026

# Construir la dirección de la API
url_api = urljoin(
    base_url,
    f"{base_backend.strip('/')}/ultimo-sismo/ajaxb/{anio}"
)

# Realizar la solicitud
datos_respuesta = sesion.get(url_api, timeout=30)
datos_respuesta.raise_for_status()

# Convertir la respuesta JSON en Python
datos = datos_respuesta.json()

# print("Cantidad de reportes:", len(datos))
# print("Primer registro:", datos[0])


df = pd.DataFrame(datos)
# print("\n")
# print(df.head())

df["fecha"] = pd.to_datetime(
    df["fecha_local"], utc=True
).dt.strftime("%Y-%m-%d")

df["hora"] = pd.to_datetime(
    df["hora_local"], utc=True
).dt.strftime("%H:%M:%S")

columnas_numericas = [
    "magnitud"
]

for columna in columnas_numericas:
    df[columna] = pd.to_numeric(
        df[columna],
        errors="coerce"
    )

columnas = [
    "fecha",
    "hora",
    "magnitud",
    "referencia"
]

df = df[columnas]

# print("\nPrimeros registros:")
print(df.tail())