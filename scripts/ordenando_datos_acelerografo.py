from pathlib import Path
import re
import pandas as pd
from obspy import read

# Carpeta de los archivos MiniSEED
CARPETA = Path(r"C:\Users\Hyerson\Documents\Informes_Mantenimientos\RPMNTTO-2026-062__AliagaInvent\Sotano\Datos")

# Patrón del nombre de archivo
patron = re.compile(
    r"^(?P<codigo>[^.]+)\."
    r"(?P<estacion>[^.]+)\."
    r"(?P<canal>[^.]+)\."
    r"(?P<ubicacion>[^.]*)\."
    r"(?P<fecha>\d{8})_"
    r"(?P<hora>\d{6})\.mseed$"
)

archivos = []

for archivo in CARPETA.glob("*.mseed"):

    coincidencia = patron.match(archivo.name)

    if coincidencia:
        registro = coincidencia.groupdict()

        registro["ruta"] = archivo

        archivos.append(registro)

# Crear DataFrame
df_archivos = pd.DataFrame(archivos)

# Convertir fecha y hora
df_archivos["fecha_hora"] = pd.to_datetime(
    df_archivos["fecha"] + df_archivos["hora"],
    format="%Y%m%d%H%M%S"
)

print(df_archivos.head())
print("\nTotal de archivos identificados:", len(df_archivos))


print("\n")
archivo = df_archivos.iloc[0]["ruta"]

st = read(str(archivo), headonly=True)

for tr in st:
    print("Estación:", tr.stats.station)
    print("Canal:", tr.stats.channel)
    print("Inicio:", tr.stats.starttime)
    print("Final:", tr.stats.endtime)
    print("Duración:", tr.stats.endtime - tr.stats.starttime)


print("\n")
# Inspeccionar 10 archivos distribuidos en el inventario
indices = range(0, len(df_archivos), max(1, len(df_archivos) // 10))

for i in indices:
    archivo = df_archivos.iloc[i]["ruta"]

    st = read(str(archivo), headonly=True)

    for tr in st:
        duracion = tr.stats.endtime - tr.stats.starttime

        print(
            f"{archivo.name} | "
            f"Inicio: {tr.stats.starttime} | "
            f"Final: {tr.stats.endtime} | "
            f"Duración: {duracion:.2f} s"
        )