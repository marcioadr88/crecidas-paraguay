# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "rasterio", "scipy", "scikit-image", "pystac-client", "planetary-computer"]
# ///
"""Lectura de la regla del Puerto de Asunción con la que se moja cada punto de Mariano Roque Alonso y Limpio. Escribe datos/norte/lectura.tif.

Necesita el terreno de `validacion/bajar_dem.py`. En la página, este modelo se usa solo fuera del recuadro de Asunción (visor/norte.py).

No hay regla propia. El agua está más alta río arriba: a la altura que da la regla de Asunción se le suma PENDIENTE por cada kilómetro de río.
datos/norte/rio.geojson es el eje del río (OpenStreetMap), con los kilómetros desde el puerto.

Río abajo, San Antonio y Villeta van en `simular_sur.py`, que usa las funciones de acá.
"""
import json
import sys
from pathlib import Path

import numpy as np
import planetary_computer
import pystac_client
import rasterio
from rasterio.features import rasterize
from rasterio.warp import Resampling, reproject
from rasterio.windows import from_bounds
from scipy import ndimage
from scipy.spatial import cKDTree

RAIZ = Path(__file__).resolve().parent.parent
NORTE = RAIZ / "datos" / "norte"   # lo que usa la página: visor/norte.py
sys.path.insert(0, str(RAIZ / "validacion"))
import modelo  # noqa: E402

BBOX = (-57.64, -25.25, -57.40, -25.07)
CERO = 54.04        # Puerto de Asunción, el mismo del simulador de Asunción
PENDIENTE = 0.036   # m por km de río: entre las reglas de Asunción y Concepción el 22-12-2026. Entre Villeta y Asunción es 0,042
DESFASE = 0.79      # m. Fuera de lo edificado, el terreno de satélite está más bajo que el real: es la corrección del simulador de Asunción (validacion/medir.py)
PISO = 53.5         # msnm. Hay pozos de canteras de hasta 20 msnm en Villa Hayes: sin este piso, el programa los toma por el río


def terreno(bbox=BBOX):
    with rasterio.open(RAIZ / "datos" / "S26W058_FABDEM_V1-2.tif") as ds:
        w = from_bounds(*bbox, ds.transform).round_offsets().round_lengths()
        return ds.read(1, window=w).astype("float32"), ds.window_transform(w), ds.crs


def cobertura(dem, t, crs, carpeta=NORTE, bbox=BBOX):
    """Qué hay en cada punto, según ESA WorldCover 2021 (50 es edificado). Se baja una sola vez."""
    guardada = carpeta / "cobertura.tif"
    if not guardada.exists():
        cat = pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1", modifier=planetary_computer.sign_inplace)
        cob = np.zeros(dem.shape, "uint8")
        for i in cat.search(collections=["esa-worldcover"], bbox=bbox).items():
            if i.properties.get("esa_worldcover:product_version", "").startswith("2"):
                with rasterio.open(i.assets["map"].href) as c:
                    x = np.zeros(dem.shape, "uint8")
                    reproject(rasterio.band(c, 1), x, dst_transform=t, dst_crs=crs, resampling=Resampling.mode)
                cob = np.where(cob == 0, x, cob)
        with rasterio.open(guardada, "w", driver="GTiff", height=dem.shape[0], width=dem.shape[1], count=1, dtype="uint8", crs=crs, transform=t, compress="deflate") as d:
            d.write(cob, 1)
    with rasterio.open(guardada) as d:
        return d.read(1)


def km_de_rio(forma, t, carpeta=NORTE):
    """Kilómetros por el río, desde el Puerto de Asunción, del punto del río más cercano a cada píxel."""
    eje = json.loads((carpeta / "rio.geojson").read_text())["features"][0]
    lon, lat = np.array(eje["geometry"]["coordinates"]).T
    km = np.array(eje["properties"]["km"])
    fino = np.arange(km[0], km[-1], 0.05)
    escala = np.cos(np.radians(25.16))
    arbol = cKDTree(np.c_[np.interp(fino, km, lon) * escala, np.interp(fino, km, lat)])
    fila, col = np.indices(forma)
    _, cual = arbol.query(np.c_[(t.c + t.a * (col.ravel() + .5)) * escala, t.f + t.e * (fila.ravel() + .5)])
    return fino[cual].reshape(forma).astype("float32")


def lado_este(forma, t):
    """La costa de Mariano Roque Alonso y Limpio: lo que queda al este y al sur del eje del río. Del otro lado está Villa Hayes."""
    eje = [tuple(p) for p in json.loads((NORTE / "rio.geojson").read_text())["features"][0]["geometry"]["coordinates"]]
    o, s, e, n = BBOX
    return rasterize([({"type": "Polygon", "coordinates": [[*eje, (e + .2, eje[-1][1]), (e + .2, s - .2), (eje[0][0], s - .2), eje[0]]]}, 1)], forma, transform=t).astype(bool)


def calcular(pendiente=PENDIENTE, desfase=DESFASE):
    """El terreno sin la pendiente del río (el agua queda plana), su ubicación y la lectura con la que se moja cada punto."""
    dem, t, crs = terreno()
    plano = np.maximum(dem - pendiente * np.maximum(km_de_rio(dem.shape, t), 0), PISO)
    # Como en Asunción, el desfase se apaga de a poco al entrar en las manzanas
    edificado = ndimage.uniform_filter((cobertura(dem, t, crs) == 50).astype("float32"), 3)
    lectura = modelo.cota_de_inundacion(plano) - CERO + desfase * (1 - edificado)
    return plano, t, crs, modelo.con_camino_al_rio(lectura, modelo.cauce(plano))


if __name__ == "__main__":
    _, t, crs, lec = calcular()
    with rasterio.open(NORTE / "lectura.tif", "w", driver="GTiff", height=lec.shape[0], width=lec.shape[1], count=1, dtype="float32", crs=crs, transform=t, compress="deflate") as d:
        d.write(lec.astype("float32"), 1)
    print(lec.shape, "lectura.tif", {n: round(float((lec <= n).mean()), 3) for n in (2, 4, 6, 7.5, 8.68, 9.01)})
