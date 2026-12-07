from pathlib import Path
import re

import cv2
import pytesseract

arbol = Path(__file__).resolve().parents[1]

imagen_objetivo = arbol / "pantallazos" / "sotano" / "final1.png"

PATRON_MEMORIA = re.compile(
    r"(?P<tipo>internal|external)\b[^\r\n]*?:\s*"
    r"(?P<libre>\d+(?:\.\d+)?)\s*/\s*"
    r"(?P<total>\d+(?:\.\d+)?)\s*MB\s*"
    r"\(\s*(?P<porcentaje_libre>\d+(?:\.\d+)?)\s*%\s*\)",
    re.IGNORECASE,
)


def extraer_memorias(texto):
    memorias = {}
    nombres = {"internal": "interna", "external": "externa"}

    for coincidencia in PATRON_MEMORIA.finditer(texto):
        tipo = nombres[coincidencia.group("tipo").lower()]
        if tipo in memorias:
            raise ValueError(f"Se encontró más de una lectura para la memoria {tipo}.")

        datos = {
            campo: float(coincidencia.group(campo))
            for campo in ("libre", "total", "porcentaje_libre")
        }
        if datos["libre"] < 0 or datos["total"] <= 0 or datos["libre"] > datos["total"]:
            raise ValueError(f"Los valores OCR de la memoria {tipo} no son válidos.")
        if not 0 <= datos["porcentaje_libre"] <= 100:
            raise ValueError(f"El porcentaje OCR de la memoria {tipo} no es válido.")

        memorias[tipo] = datos

    faltantes = set(nombres.values()) - memorias.keys()
    if faltantes:
        raise ValueError(
            "No se pudieron reconocer las lecturas OCR de: "
            + ", ".join(sorted(faltantes))
        )

    return memorias


def generar_modulo_lua(memorias):
    lineas = ["return {"]
    for tipo in ("interna", "externa"):
        lineas.extend(
            [
                f"    {tipo} = {{",
                f"        libre = {memorias[tipo]['libre']:.2f},",
                f"        total = {memorias[tipo]['total']:.2f},",
                f"        porcentaje_libre = {memorias[tipo]['porcentaje_libre']:.2f}",
                "    },",
            ]
        )
    lineas.append("}")
    return "\n".join(lineas) + "\n"


def main():
    nueva_imagen = cv2.imread(str(imagen_objetivo))
    if nueva_imagen is None:
        raise FileNotFoundError(f"No se pudo leer la imagen: {imagen_objetivo}")

    x, y, w, h = 2, 323, 313, 25
    recorta_imagen = nueva_imagen[y:y + h, x:x + w]

    gris = cv2.cvtColor(recorta_imagen, cv2.COLOR_BGR2GRAY)
    gris = cv2.resize(
        gris,
        (gris.shape[1] * 2, gris.shape[0] * 2),
        interpolation=cv2.INTER_CUBIC,
    )
    _, binaria = cv2.threshold(
        gris, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    texto = pytesseract.image_to_string(binaria, lang="eng", config="--psm 6")
    memorias = extraer_memorias(texto)

    destino = arbol / "utilidades" / "requerimientos" / "dispositivos.lua"
    destino.write_text(generar_modulo_lua(memorias), encoding="utf-8")

    print(texto.strip())
    print(f"\nDatos Lua generados en: {destino}")


if __name__ == "__main__":
    main()