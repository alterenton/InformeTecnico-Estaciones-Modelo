from pathlib import Path
import re

import cv2
import pytesseract

arbol = Path(__file__).resolve().parents[1]
objetivo = arbol / "pantallazos" / "sotano" / "final1.png"

PATRON_GPS = re.compile(
    r"GPS position:\s*"
    r"(?P<latitud>\d{1,2}\.\d{6})(?P<hemisferio_latitud>[NS])\s+"
    r"(?P<longitud>\d{1,3}\.\d{6})(?P<hemisferio_longitud>[EW])\s+"
    r"(?P<altitud>-?\d+(?:\.\d+)?)\s*m\b",
    re.IGNORECASE,
)
PATRON_SATELITES = re.compile(
    r"satellites\s+count\s*:\s*(?P<satelites>\d+)",
    re.IGNORECASE,
)


def extraer_datos_sistema(texto_gps, texto_satelites):
    gps = PATRON_GPS.search(texto_gps)
    if gps is None:
        raise ValueError("No se pudieron reconocer las coordenadas GPS en el OCR.")

    satelites = PATRON_SATELITES.search(texto_satelites)
    if satelites is None:
        raise ValueError("No se pudo reconocer el conteo de satélites en el OCR.")

    latitud = float(gps.group("latitud"))
    longitud = float(gps.group("longitud"))
    altitud = float(gps.group("altitud"))

    if gps.group("hemisferio_latitud").upper() == "S":
        latitud = -latitud
    if gps.group("hemisferio_longitud").upper() == "W":
        longitud = -longitud
    if not 0 <= abs(latitud) <= 90 or not 0 <= abs(longitud) <= 180:
        raise ValueError("Las coordenadas OCR están fuera de rango.")

    return {
        "latitud": latitud,
        "longitud": longitud,
        "altitud": altitud,
        "satelites": int(satelites.group("satelites")),
    }


def generar_modulo_lua(datos):
    return (
        "return {\n"
        f"    latitud = {datos['latitud']!r},\n"
        f"    longitud = {datos['longitud']!r},\n"
        f"    altitud = {datos['altitud']!r},\n"
        f"    satelites = {datos['satelites']}\n"
        "}\n"
    )


def main():
    la_imagen = cv2.imread(str(objetivo))
    if la_imagen is None:
        raise FileNotFoundError(f"No se pudo leer la imagen: {objetivo}")

    # cv2.imshow("Imagen Original", la_imagen)
    # cv2.waitKey(0)

    # x, y, w, h = cv2.selectROI("Imagen Original", la_imagen, fromCenter=False, showCrosshair=True)
    # print(x,y,w,h)

    recorte_gps = la_imagen[192:203, 0:400]
    recorte_satelites = la_imagen[228:238, 0:350]

    texto_gps = pytesseract.image_to_string(
        recorte_gps, lang="eng", config="--psm 7"
    )
    texto_satelites = pytesseract.image_to_string(
        recorte_satelites, lang="eng", config="--psm 7"
    )
    datos = extraer_datos_sistema(texto_gps, texto_satelites)

    destino = arbol / "utilidades" / "requerimientos" / "sistema.lua"
    destino.write_text(generar_modulo_lua(datos), encoding="utf-8")

    print(texto_gps.strip())
    print(texto_satelites.strip())
    print(f"\nDatos Lua generados en: {destino}")


if __name__ == "__main__":
    main()