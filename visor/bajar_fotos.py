# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "rasterio", "pystac-client", "planetary-computer", "pillow", "scipy"]
# ///
"""Baja la imagen en color de cada foto de satélite del visor (`fotos.py`).

Escribe datos/fotos/<fecha>_<sensor>.tif: rojo, verde y azul en 8 bits, en UTM 21 S y con el
píxel del satélite. El 0 queda para "sin dato".

- Sentinel-2: la imagen en color real que publica la ESA (`visual`), sin tocar.
- Landsat 8 y 5: reflectancia de superficie de las bandas roja, verde y azul. Las nubes se pasan
  a gris: la corrección atmosférica las deja con colores falsos.
- Landsat 4 (MSS): no tiene banda azul. El color se aproxima con verde, rojo e infrarrojo.

Cubre Asunción y las ciudades vecinas. Se puede volver a correr: saltea las que ya están. Con fechas al final, baja solo esas:
uv run visor/bajar_fotos.py 2019-06-06 2026-12-18
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import planetary_computer
import pystac_client
import rasterio
from rasterio.warp import Resampling

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "validacion"))
import agua_satelite as satelite  # noqa: E402
import grilla  # noqa: E402
import vecinas  # noqa: E402
from fotos import FOTOS, SENSOR  # noqa: E402

SALIDA = grilla.DATOS / "fotos"
COLECCION_DE = {"s2": "sentinel-2-l2a", "oli": "landsat-c2-l2", "tm": "landsat-c2-l2", "mss": "landsat-c2-l1"}
COLECCION = {(fecha, sensor): COLECCION_DE[sensor] for fecha, sensor, *_ in FOTOS}
BLANCO = 0.30  # reflectancia que se pinta como blanco
GAMA = 2.0  # aclara los tonos oscuros, que es donde está el agua
QA_RELLENO = 1
QA_NUBE = 0b01010  # Landsat nivel 2: nube dilatada y nube
BORDE_MSS = 2  # píxeles de 60 m que se descartan junto al borde de cada escena MSS, donde viene degradada


def a_8_bits(reflectancia, valido):
    """Reflectancia (0 a 1) a 8 bits, de 1 a 255; 0 donde no hay dato."""
    tono = np.clip(reflectancia / BLANCO, 0, 1) ** (1 / GAMA)
    return np.where(valido, np.clip(np.rint(tono * 255), 1, 255), 0).astype("uint8")


def color_de_escena(item, sensor, malla):
    """(rojo, verde, azul) en 8 bits de una escena sobre la malla, o None si no la toca."""
    a = item.assets
    if sensor == "s2":
        bandas = [satelite.leer(a["visual"].href, malla, Resampling.nearest, "uint8", 0, banda) for banda in (1, 2, 3)]
        return None if bandas[0] is None else bandas
    if sensor == "mss":
        verde = satelite.leer(a["green"].href, malla, Resampling.bilinear, nodata=0)
        if verde is None:
            return None
        rojo = satelite.leer(a["red"].href, malla, Resampling.bilinear, nodata=0)
        infrarrojo = satelite.leer(a["nir08"].href, malla, Resampling.bilinear, nodata=0)
        qa = satelite.leer(a["qa_pixel"].href, malla, Resampling.nearest, "uint16")
        valido = satelite.erosionar((verde > 0) & (rojo > 0) & (infrarrojo > 0) & (qa & QA_RELLENO == 0) & (qa > 0), BORDE_MSS)
        mtl = json.loads(satelite._texto(a["mtl.json"].href))["LANDSAT_METADATA_FILE"]
        coef = mtl["LEVEL1_RADIOMETRIC_RESCALING"]
        seno = math.sin(math.radians(float(mtl["IMAGE_ATTRIBUTES"]["SUN_ELEVATION"])))

        def reflectancia(clave, datos):
            n = a[clave].extra_fields["eo:bands"][0]["name"][-1]
            return (float(coef[f"REFLECTANCE_MULT_BAND_{n}"]) * datos + float(coef[f"REFLECTANCE_ADD_BAND_{n}"])) / seno

        verde, rojo, infrarrojo = reflectancia("green", verde), reflectancia("red", rojo), reflectancia("nir08", infrarrojo)
        # Sin banda azul: el verde de la imagen mezcla verde e infrarrojo (la vegetación brilla en infrarrojo)
        # y el azul sale del verde. El río marrón y las nubes blancas quedan parecidos a como se ven.
        return [a_8_bits(c, valido) for c in (rojo, 0.8 * verde + 0.2 * infrarrojo, 0.85 * verde)]
    crudas = [satelite.leer(a[clave].href, malla, Resampling.bilinear, nodata=0) for clave in ("red", "green", "blue")]
    if crudas[0] is None:
        return None
    valido = (crudas[0] > 0) & (crudas[1] > 0) & (crudas[2] > 0)
    bandas = [a_8_bits(c * 0.0000275 - 0.2, valido) for c in crudas]
    nube = satelite.leer(a["qa_pixel"].href, malla, Resampling.nearest, "uint16") & QA_NUBE != 0
    return [np.where(nube, np.max(bandas, axis=0), b) for b in bandas]


def componer(items, sensor, malla):
    """Mosaico de las escenas de una fecha: gana el primer píxel con dato."""
    rgb = np.zeros((3,) + malla[1], "uint8")
    for item in items:
        falta = rgb.max(axis=0) == 0
        if not falta.any():
            break
        color = color_de_escena(item, sensor, malla)
        if color is not None:
            poner = falta & (np.max(color, axis=0) > 0)
            for i in range(3):
                rgb[i][poner] = color[i][poner]
    return rgb


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    catalogo = None
    with rasterio.Env(
        GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES",
        GDAL_HTTP_MULTIPLEX="YES", GDAL_HTTP_MAX_RETRY=4, GDAL_HTTP_RETRY_DELAY=2,
    ):
        for fecha, sensor, *_ in [f for f in FOTOS if not sys.argv[1:] or f[0] in sys.argv[1:]]:
            tif = SALIDA / f"{fecha}_{sensor}.tif"
            if tif.exists():
                print(f"{fecha} {sensor}: ya estaba")
                continue
            if catalogo is None:
                catalogo = pystac_client.Client.open(satelite.STAC, modifier=planetary_computer.sign_inplace)
            transform, forma, crs = malla = satelite.malla_utm(SENSOR[sensor][2])
            rgb = componer(satelite.escenas(catalogo, fecha, COLECCION[fecha, sensor], sensor), sensor, malla)
            with rasterio.open(tif, "w", driver="GTiff", height=forma[0], width=forma[1], count=3, dtype="uint8", crs=crs,
                               transform=transform, nodata=0, compress="deflate", photometric="RGB") as ds:
                ds.write(rgb)
            print(f"{fecha} {sensor}: {forma[1]} x {forma[0]} px, con dato {(rgb.max(axis=0) > 0).mean():.1%}, {tif.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    grilla.BBOX = vecinas.TODO  # las fotos cubren también las ciudades vecinas
    main()
