"""Grilla común de trabajo: la del tile FABDEM (1 segundo de arco, ~30 m) recortada a Asunción.

Todos los rásters de `datos/` que se comparan entre sí usan esta misma grilla.
"""
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import from_bounds

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
FABDEM = DATOS / "S26W058_FABDEM_V1-2.tif"
GLO30 = DATOS / "glo30_S26W058.tif"
BBOX = (-57.72, -25.40, -57.50, -25.18)  # oeste, sur, este, norte (EPSG:4326)
CERO_HIDROMETRO = 54.04  # msnm, regla del Puerto de Asunción (CEMIT-UNA)
CRESTA_COSTANERA = 64.0 - CERO_HIDROMETRO  # lectura del hidrómetro que taparía la Costanera (cota 64)


def _ventana(ds):
    return from_bounds(*BBOX, ds.transform).round_offsets().round_lengths()


def grilla():
    """Devuelve (transform, (alto, ancho), crs) de la grilla común."""
    with rasterio.open(FABDEM) as ds:
        w = _ventana(ds)
        return ds.window_transform(w), (int(w.height), int(w.width)), ds.crs


def leer_dem(ruta=FABDEM):
    """Elevación en metros sobre EGM2008 en la grilla común; NaN donde no hay dato."""
    with rasterio.open(ruta) as ds:
        a = ds.read(1, window=_ventana(ds)).astype("float32")
        if ds.nodata is not None:
            a[a == ds.nodata] = np.nan
    return a
