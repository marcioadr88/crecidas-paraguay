# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Las ciudades del sitio, y cómo se ponen al día todas juntas.

    uv run seguimiento/ciudades.py             trae el nivel de hoy de cada ciudad y arma sus páginas. Es el paso de cada día
    uv run seguimiento/ciudades.py --sin-red   solo arma, con los niveles ya guardados

`npx wrangler deploy` corre lo segundo antes de subir (`build`, en wrangler.jsonc): cada ciudad sale de `visor/index.html` y de sus
datos, así que lo que se publica siempre tiene los últimos cambios de las dos cosas. Si una ciudad no se pudo armar, no se publica nada.

Para sumar una ciudad: su entrada en CIUDADES. La lista del título (`#ciudades`, en `visor/index.html`) sale de acá.

Para esconder una: `"oculta": True` en su entrada. Se sigue armando con el nivel de cada día, pero en `prototipos/ocultas/`, que no se
publica: no está en la lista ni tiene dirección en el sitio. Para mostrarla, sacar esa línea y publicar con `npx wrangler deploy`.
"""
import argparse
import json
import re
import shutil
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
        "bbox": (-57.72, -25.58, -57.265, -25.07), "revisadas": "seguimiento/revisadas.csv",
        "palabras": None,                         # las de titulares.py
        "buscar": ["Mariano Roque Alonso", "Limpio", "Piquete Cué", "Remanso", "San Antonio", "Villeta", "San Bernardino", "Ypacaraí"],   # van en el mismo mapa (visor/vecinas.py)
    },
    {
        "nombre": "Concepción", "pagina": "visor/concepcion",
        "nivel": ["prototipos/concepcion/modelo/armar_visor.py", "--solo-nivel"], "armar": ["prototipos/concepcion/modelo/armar_visor.py", "--sin-red"],
        "necesita": "prototipos/concepcion/modelo/lectura.tif",
        "bbox": (-57.53, -23.48, -57.37, -23.33), "revisadas": "prototipos/concepcion/modelo/revisadas.csv",
        "palabras": ["concepcion", "calaverita", "zanja leon", "san jose olero"],
    },
    {
        "nombre": "Alberdi", "pagina": "visor/alberdi",
        "oculta": True,                           # la ciudad depende de un muro con una compuerta rota: anexos/ciudades/alberdi.md
        "nivel": ["prototipos/alberdi/modelo/armar_visor.py", "--solo-nivel"], "armar": ["prototipos/alberdi/modelo/armar_visor.py", "--sin-red"],
        "necesita": "prototipos/alberdi/modelo/lectura.tif",
        "bbox": (-58.23, -26.26, -58.06, -26.11), "revisadas": "prototipos/alberdi/modelo/revisadas.csv",
        "palabras": ["alberdi", "alberden"],
    },
    {
        "nombre": "Pilar", "pagina": "visor/pilar",
        "oculta": True,                           # armada el 22-12-2026: falta que el usuario la vea y diga si se publica
        "nivel": ["prototipos/pilar/modelo/armar_visor.py", "--solo-nivel"], "armar": ["prototipos/pilar/modelo/armar_visor.py", "--sin-red"],
        "necesita": "prototipos/pilar/modelo/lectura.tif",
        "bbox": (-58.42, -26.99, -58.20, -26.79), "revisadas": "prototipos/pilar/modelo/revisadas.csv",
        "palabras": ["pilar", "pilarense", "neembucu", "valle apu"],
    },
    {
        "nombre": "Vallemí", "pagina": "visor/vallemi",
        "nivel": ["prototipos/vallemi/modelo/armar_visor.py", "--solo-nivel"], "armar": ["prototipos/vallemi/modelo/armar_visor.py", "--sin-red"],
        "necesita": "prototipos/vallemi/modelo/lectura.tif",
        "bbox": (-58.04, -22.36, -57.82, -22.06), "revisadas": "prototipos/vallemi/modelo/revisadas.csv",
        "palabras": ["vallemi", "san lazaro", "puerto casado", "casaden", "tres cerros", "riacho mosquito", "boqueron cue", "boqueron kue"],
        "lugares": {"puerto-casado": "Puerto Casado"},   # van en el mismo mapa: su dirección es /vallemi/puerto-casado
    },
]
RENGLON = re.compile(r'      <li><a href="[^"/.]+/[a-z-]*">[^<]+</a></li>\n')


def direcciones(c):
    """Lo que va en la lista de ciudades: la suya y las de las otras localidades de su mapa."""
    slug = Path(c["pagina"]).name
    return {f"{slug}/": c["nombre"]} | {f"{slug}/{lugar}": nombre for lugar, nombre in c.get("lugares", {}).items()}


def carpeta(c):
    """Dónde queda armada: en el sitio o, si está oculta, afuera."""
    return RAIZ / "prototipos/ocultas" / Path(c["pagina"]).name if c.get("oculta") else RAIZ / c["pagina"]


def acomodar():
    """Lleva `oculta` a lo que se publica: la lista de la página principal y las carpetas. Va antes de armar, que parte de esa lista."""
    principal = RAIZ / "visor/index.html"
    s = principal.read_text()
    viejos = "".join(RENGLON.findall(s))
    assert viejos and s.count(viejos) == 1, "la lista de ciudades de visor/index.html cambió de forma"
    nuevos = "".join(f'      <li><a href="{direccion}">{nombre}</a></li>\n' for c in CIUDADES if c["pagina"] != "visor" and not c.get("oculta") for direccion, nombre in direcciones(c).items())
    if nuevos != viejos:
        principal.write_text(s.replace(viejos, nuevos))
    for c in CIUDADES:
        if c["pagina"] != "visor":   # la carpeta que no le toca, si quedó de antes: se genera, no hay nada que perder
            shutil.rmtree(RAIZ / c["pagina"] if c.get("oculta") else RAIZ / "prototipos/ocultas" / Path(c["pagina"]).name, ignore_errors=True)


def correr(orden):
    r = subprocess.run(["uv", "run", "-q", *orden], cwd=RAIZ, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def todas(paso):
    """Corre un paso en todas las ciudades a la vez. Devuelve las que fallaron: una oculta avisa, pero no frena a las otras."""
    listas = [c for c in CIUDADES if (RAIZ / c["necesita"]).exists()]
    fallaron = []
    with ThreadPoolExecutor() as tanda:
        for ciudad, (codigo, salida) in zip(listas, tanda.map(lambda c: correr(c[paso]), listas)):
            if codigo:
                if not ciudad.get("oculta"):
                    fallaron.append(ciudad["nombre"])
                print(f"{ciudad['nombre']}: falló {' '.join(ciudad[paso])}\n{salida[-1500:]}\n")
    return fallaron


def revisar():
    """Que cada ciudad tenga página y sea de hoy, y que las ocultas no estén en el sitio. Devuelve lo que impide publicar."""
    problemas = []
    hoy = f"{datetime.now(PARAGUAY):%Y-%m-%d}"
    for c in CIUDADES:
        lugar = carpeta(c)
        if c.get("oculta") and (RAIZ / c["pagina"]).exists():
            problemas.append(f"{c['nombre']} está oculta y quedó en {c['pagina']}/")
        if not (lugar / "index.html").exists() or not (lugar / "datos/capas.json").exists():
            if not c.get("oculta"):
                problemas.append(f"{c['nombre']} no tiene página en {c['pagina']}/")
            continue
        for otro in ([] if c["pagina"] == "visor" else [*c.get("lugares", {}), "ayuda"]):   # sin esta regla, recargar la página en esa dirección da un error 404
            regla = f"/{lugar.name}/{otro} /{lugar.name}/ 200"
            if not c.get("oculta") and regla not in (RAIZ / "visor/_redirects").read_text().splitlines():
                problemas.append(f"falta en visor/_redirects: {regla}")
        dato = json.loads((lugar / "datos/capas.json").read_text())["ultimo_dato"]
        aviso = "" if dato["fecha"] == hoy else "   OJO: no es de hoy. Falta `uv run seguimiento/ciudades.py`, o la DMH todavía no publicó"
        print(f"{c['nombre']}: {dato['nivel']:.2f} m del {dato['fecha']}, consultado {dato['consultado'].replace('T', ' ')}{'. OCULTA: no se publica' if c.get('oculta') else ''}{aviso}")
    return problemas


def main():
    opciones = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    opciones.add_argument("--sin-red", action="store_true", help="no traer el nivel de hoy: armar con lo guardado")
    sin_red = opciones.parse_args().sin_red
    acomodar()
    problemas = [] if sin_red else [f"no se pudo traer el nivel de {n}" for n in todas("nivel")]
    if not sin_red:   # los lugares de ayuda no frenan la publicación: si el portal no contesta, queda lo de antes, con su fecha
        codigo, salida = correr(["seguimiento/ayuda.py"])
        print(salida if not codigo else f"Ayuda: no se pudo leer el portal municipal, queda lo anterior.\n{salida[-600:]}")
    problemas += [f"no se pudo armar {n}" for n in todas("armar")] + revisar()
    if problemas:
        sys.exit("NO ESTÁ LISTO PARA PUBLICAR:\n- " + "\n- ".join(problemas))
    print("Todas las ciudades están armadas.")


if __name__ == "__main__":
    main()
