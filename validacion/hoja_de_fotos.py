# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""Arma una hoja con todas las fotos de un CSV de `datos/fotos_prensa/`, para mirarlas antes de aceptarlas.

    uv run validacion/hoja_de_fotos.py datos/fotos_prensa/2026.csv /tmp/hoja.jpg

Las fotos se bajan a una carpeta temporal que se borra al terminar: son de cada medio y no se
guardan en el proyecto. Lo que se decide al mirarlas se anota en `fotos_prensa.DESCARTADAS`.
"""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

ANCHO, ALTO, COLUMNAS, ROTULO = 500, 334, 3, 22


def main(origen, salida):
    with open(origen, newline="") as fh:
        filas = list(csv.DictReader(fh))
    hoja = Image.new("RGB", (ANCHO * COLUMNAS, (ALTO + ROTULO) * -(-len(filas) // COLUMNAS)), "white")
    lapiz = ImageDraw.Draw(hoja)
    with tempfile.TemporaryDirectory() as carpeta:
        for i, f in enumerate(filas):
            ruta = Path(carpeta) / f["id"]
            subprocess.run(["curl", "-s", "-L", "-m", "40", "-A", "Mozilla/5.0", "-o", str(ruta), f["imagen_url"]])
            x, y = (i % COLUMNAS) * ANCHO, (i // COLUMNAS) * (ALTO + ROTULO)
            try:
                foto = Image.open(ruta).convert("RGB")
                foto.thumbnail((ANCHO - 4, ALTO))
                hoja.paste(foto, (x + 2, y + ROTULO))
                nota = ""
            except OSError as e:
                nota = f" [NO ABRE: {e}]"
            lapiz.text((x + 4, y + 4), f"{f['id']} {f['estado']} {f['fecha']} · {f['lugar'][:55]}{nota}", fill="black")
    hoja.save(salida, quality=85)
    print(f"{len(filas)} fotos en {salida}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
