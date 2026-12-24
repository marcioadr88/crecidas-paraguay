# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "rasterio", "scipy", "scikit-image", "pystac-client", "planetary-computer"]
# ///
"""Lectura de la regla del Puerto de Asunción con la que se moja cada punto de San Antonio y Villeta. Escribe datos/sur/lectura.tif.

Necesita el terreno de `validacion/bajar_dem.py`. En la página se usa solo al sur del recuadro de Asunción (visor/vecinas.py).

Villeta tiene su propia regla, y las dos suben y bajan casi juntas. `reglas()` busca la recta que mejor lleva una a la otra, con los días en que
las dos tienen dato (datos/sur/reglas.csv). Con eso se sabe a qué altura está el agua en las dos puntas; en el medio, San Antonio incluido, la
diferencia se reparte por kilómetro de río. datos/sur/rio.geojson es el eje del río (OpenStreetMap), con los kilómetros desde el puerto.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import rasterize
from scipy import ndimage

RAIZ = Path(__file__).resolve().parent.parent
SUR = RAIZ / "datos" / "sur"   # lo que usa la página: visor/vecinas.py
sys.path.insert(0, str(RAIZ / "validacion"))
import modelo  # noqa: E402
from simular_norte import CERO, DESFASE, cobertura, km_de_rio, terreno  # noqa: E402

BBOX = (-57.67, -25.59, -57.49, -25.38)   # un poco más que lo que se muestra (visor/vecinas.py)
CERO_VILLETA = 52.86   # IGM paraguayo: informe de la Universidad Católica de marzo de 2017
DESDE = 4.0            # m en Asunción. Las reglas se comparan con el río crecido, que es cuando importa: con el río bajo se separan de otra forma
PISO = 51.5            # msnm: por debajo solo hay pozos, no terreno que se moje antes


def reglas():
    """La recta que lleva la regla de Asunción a la de Villeta, y cuánto se aparta de lo que marcó: el peor día y el desvío."""
    with open(SUR / "reglas.csv", newline="") as f:
        asu, vil = np.array([(float(r["asuncion"]), float(r["villeta"])) for r in csv.DictReader(f) if float(r["asuncion"]) >= DESDE]).T
    por_metro, base = np.polyfit(asu, vil, 1)
    error = vil - (base + por_metro * asu)
    return {"dias": len(asu), "desde": DESDE, "por_metro": round(float(por_metro), 4), "base": round(float(base), 3), "peor": round(float(np.abs(error).max()), 2), "desvio": round(float(error.std()), 2)}


def parte_del_camino(forma, t):
    """Qué parte del camino por el río entre el Puerto de Asunción (0) y la regla de Villeta (1) hay hasta cada punto."""
    propiedades = json.loads((SUR / "rio.geojson").read_text())["features"][0]["properties"]
    return np.maximum(km_de_rio(forma, t, SUR), 0) / propiedades["km_villeta"]


def lado_paraguayo(forma, t):
    """Lo que queda al este del eje del río."""
    eje = [tuple(p) for p in json.loads((SUR / "rio.geojson").read_text())["features"][0]["geometry"]["coordinates"]]
    return rasterize([({"type": "Polygon", "coordinates": [[*eje, (-57.2, eje[-1][1]), (-57.2, eje[0][1]), eje[0]]]}, 1)], forma, transform=t).astype(bool)


def calcular(desfase=DESFASE, desfase_villeta=0.0):
    """La lectura de Asunción que pone el agua a la altura de cada punto, su ubicación y la lectura con la que ese punto se moja."""
    dem, t, crs = terreno(BBOX)
    r, parte = reglas(), parte_del_camino(dem.shape, t)
    # Altura del agua con la regla de Asunción en h: en el puerto, CERO + h; en Villeta, CERO_VILLETA + base + por_metro * h
    base, por_metro = CERO + parte * (CERO_VILLETA + r["base"] - CERO), 1 + parte * (r["por_metro"] - 1)
    plano = ((np.maximum(dem, PISO) - base) / por_metro).astype("float32")
    # Como en Asunción, el desfase se apaga de a poco al entrar en las manzanas. Del lado paraguayo también se va apagando hasta Villeta:
    # ahí, con el desfase entero, la Costanera y el barrio San Juan se mojaban mucho después de lo que informó la prensa, y contra las
    # fotos de satélite no mejoraba. En la orilla argentina queda entero: sin él deja seco 56 % del suelo que las fotos muestran seco, y con él, 93 %
    corre = np.where(lado_paraguayo(dem.shape, t), desfase + np.clip(parte, 0, 1) * (desfase_villeta - desfase), desfase)
    edificado = ndimage.uniform_filter((cobertura(dem, t, crs, SUR, BBOX) == 50).astype("float32"), 3)
    lectura = modelo.cota_de_inundacion(plano) + corre * (1 - edificado)
    return plano, t, crs, modelo.con_camino_al_rio(lectura, modelo.cauce(plano))


if __name__ == "__main__":
    _, t, crs, lec = calcular()
    with rasterio.open(SUR / "lectura.tif", "w", driver="GTiff", height=lec.shape[0], width=lec.shape[1], count=1, dtype="float32", crs=crs, transform=t, compress="deflate") as d:
        d.write(lec.astype("float32"), 1)
    print(lec.shape, "lectura.tif", {n: round(float((lec <= n).mean()), 3) for n in (2, 4, 6, 7.5, 8.68, 9.01)}, reglas())
