import subprocess
from pathlib import Path
from lupa import LuaRuntime

directorio_base = Path(__file__).resolve().parents[2]

archivo_lua = directorio_base / "utilidades" / "funciones.lua"

lua = LuaRuntime(unpack_returned_tuples=True)

f = lua.execute(
    archivo_lua.read_text(encoding="utf-8")
)

disponibilidad = f["variables"]["disponibilidad"]

def convertir_fecha(fecha):
    return (f"{fecha['ano']:04d}-{fecha['mes']:02d}-{fecha['dia']:02d}T00:00:00")

ubicaciones = ["sotano", "azotea"]

tiempo_inicio = {
    lugar: convertir_fecha(disponibilidad[lugar]["inicio"]) for lugar in ubicaciones
}

tiempo_final = {
    lugar: convertir_fecha(disponibilidad[lugar]["final"]) for lugar in ubicaciones
}

rutas_datos = {
    "sotano": r"C:\Users\Hyerson\Documents\Informes_Mantenimientos\RPMNTTO-2026-062__AliagaInvent\Sotano\Datos",
    "azotea": r"C:\Users\Hyerson\Documents\Informes_Mantenimientos\RPMNTTO-2026-062__AliagaInvent\Azotea\DataAzoteaInvent"
}

def viendo(n, lugar):
    if n == 0:
        subprocess.run(["obspy-scan", "--verbose", "--print-gaps", rutas_datos[lugar]])
    else:
        subprocess.run(["obspy-scan", "--start-time", tiempo_inicio[lugar], "--end-time", tiempo_final[lugar], "--id", f"*.HN?", "--output", f"disponibilidad_{lugar}.png", rutas_datos[lugar]])

viendo(1, "azotea")


