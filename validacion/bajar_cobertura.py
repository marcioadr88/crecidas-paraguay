# /// script
# requires-python = ">=3.11"
# dependencies = ["rasterio", "numpy", "pystac-client", "planetary-computer"]
# ///
"""Baja la cobertura del suelo ESA WorldCover 2021 (10 m) y la lleva a la grilla común.

Sirve para saber dónde el satélite puede ver el borde del agua: entre casas o bajo
árboles el agua no se ve, así que ahí "no veo agua" no significa "está seco".
Clases: 10 árboles, 20 arbustos, 30 pasto, 40 cultivo, 50 edificado, 60 suelo desnudo,
80 agua permanente, 90 humedal herbáceo.
"""
import numpy as np
import planetary_computer
import pystac_client
import rasterio
from rasterio.enums import Resampling
from rasterio.warp import reproject

from grilla import BBOX, DATOS, grilla

SALIDA = DATOS / "cobertura_worldcover_2021.tif"

transform, forma, crs = grilla()
cat = pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1", modifier=planetary_computer.sign_inplace)
items = [i for i in cat.search(collections=["esa-worldcover"], bbox=BBOX).items() if i.properties.get("esa_worldcover:product_version", "").startswith("2")]
print("escenas:", [i.id for i in items])
out = np.zeros(forma, "uint8")
for it in items:
    with rasterio.open(it.assets["map"].href) as src:
        parte = np.zeros(forma, "uint8")
        reproject(rasterio.band(src, 1), parte, dst_transform=transform, dst_crs=crs, resampling=Resampling.mode)
    out = np.where(out == 0, parte, out)
with rasterio.open(SALIDA, "w", driver="GTiff", height=forma[0], width=forma[1], count=1, dtype="uint8", crs=crs, transform=transform, compress="deflate", nodata=0) as dst:
    dst.write(out, 1)
    dst.update_tags(FUENTE="ESA WorldCover 2021 v200, Planetary Computer", REMUESTREO="moda")
clases, cuenta = np.unique(out, return_counts=True)
print({int(c): round(100 * n / out.size, 1) for c, n in zip(clases, cuenta)})
