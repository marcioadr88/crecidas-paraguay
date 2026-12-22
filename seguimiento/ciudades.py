# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Las ciudades del sitio, y cómo se ponen al día todas juntas.

    uv run seguimiento/ciudades.py             trae el nivel de hoy de cada ciudad y arma sus páginas. Es el paso de cada día
    uv run seguimiento/ciudades.py --sin-red   solo arma, con los niveles ya guardados

`npx wrangler deploy` corre lo segundo antes de subir (`build`, en wrangler.jsonc): cada ciudad sale de `visor/index.html` y de sus
datos, así que lo que se publica siempre tiene los últimos cambios de las dos cosas. Si una ciudad no se pudo armar, no se publica nada.

Para sumar una ciudad: su entrada en CIUDADES y su enlace en la lista de `visor/index.html` (`#ciudades`).
"""
import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PARAGUAY = timezone(timedelta(hours=-3))
CIUDADES = [
    {
        "nombre": "Asunción", "pagina": "visor",
        "nivel": ["validacion/agua_satelite.py"], "armar": ["visor/armar.py"],
        "necesita": "datos/modelo_lectura.tif",   # sin esto no se puede armar: pasa en una copia recién bajada del repositorio
        "bbox": (-57.72, -25.40, -57.50, -25.18), "revisadas": "seguimiento/revisadas.csv",
        "palabras": None,                         # las de titulares.py
    },
    {
        "nombre": "Concepción", "pagina": "visor/concepcion",
        "nivel": ["prototipos/concepcion/modelo/armar_visor.py", "--solo-nivel"], "armar": ["prototipos/concepcion/modelo/armar_visor.py", "--sin-red"],
        "necesita": "prototipos/concepcion/modelo/lectura.tif",
        "bbox": (-57.53, -23.48, -57.37, -23.33), "revisadas": "prototipos/concepcion/modelo/revisadas.csv",
        "palabras": ["concepcion", "calaverita", "zanja leon", "san jose olero"],
    },
    {
        "nombre": "Villeta", "pagina": "visor/villeta",
        "nivel": ["prototipos/villeta/modelo/armar_visor.py", "--solo-nivel"], "armar": ["prototipos/villeta/modelo/armar_visor.py", "--sin-red"],
        "necesita": "prototipos/villeta/modelo/lectura.tif",
        "bbox": (-57.66, -25.58, -57.50, -25.43), "revisadas": "prototipos/villeta/modelo/revisadas.csv",
        "palabras": ["villeta", "guyrati", "pechugon"],
    },
]


def correr(orden):
    r = subprocess.run(["uv", "run", "-q", *orden], cwd=RAIZ, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def todas(paso):
    """Corre un paso en todas las ciudades a la vez. Devuelve las que fallaron."""
    listas = [c for c in CIUDADES if (RAIZ / c["necesita"]).exists()]
    fallaron = []
    with ThreadPoolExecutor() as tanda:
        for ciudad, (codigo, salida) in zip(listas, tanda.map(lambda c: correr(c[paso]), listas)):
            if codigo:
                fallaron.append(ciudad["nombre"])
                print(f"{ciudad['nombre']}: falló {' '.join(ciudad[paso])}\n{salida[-1500:]}\n")
    return fallaron


def revisar():
    """Que cada ciudad tenga página, esté en la lista de la principal y sea de hoy. Devuelve lo que impide publicar."""
    enlaces = re.findall(r'<li><a href="([^"/.]+)/">', (RAIZ / "visor/index.html").read_text())
    problemas = [f"visor/index.html enlaza a {e}/ y no hay ninguna ciudad ahí" for e in enlaces if f"visor/{e}" not in [c["pagina"] for c in CIUDADES]]
    hoy = f"{datetime.now(PARAGUAY):%Y-%m-%d}"
    for c in CIUDADES:
        carpeta = RAIZ / c["pagina"]
        if c["pagina"] != "visor" and carpeta.name not in enlaces:
            problemas.append(f"{c['nombre']} no está en la lista de ciudades de visor/index.html")
        if not (carpeta / "index.html").exists() or not (carpeta / "datos/capas.json").exists():
            problemas.append(f"{c['nombre']} no tiene página en {c['pagina']}/")
            continue
        dato = json.loads((carpeta / "datos/capas.json").read_text())["ultimo_dato"]
        aviso = "" if dato["fecha"] == hoy else "   OJO: no es de hoy. Falta `uv run seguimiento/ciudades.py`, o la DMH todavía no publicó"
        print(f"{c['nombre']}: {dato['nivel']:.2f} m del {dato['fecha']}, consultado {dato['consultado'].replace('T', ' ')}{aviso}")
    return problemas


def main():
    opciones = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    opciones.add_argument("--sin-red", action="store_true", help="no traer el nivel de hoy: armar con lo guardado")
    problemas = [] if opciones.parse_args().sin_red else [f"no se pudo traer el nivel de {n}" for n in todas("nivel")]
    problemas += [f"no se pudo armar {n}" for n in todas("armar")] + revisar()
    if problemas:
        sys.exit("NO ESTÁ LISTO PARA PUBLICAR:\n- " + "\n- ".join(problemas))
    print("Todas las ciudades están armadas.")


if __name__ == "__main__":
    main()
