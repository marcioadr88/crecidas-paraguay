# /// script
# requires-python = ">=3.11"
# dependencies = ["remotezip"]
# ///
"""Baja los dos modelos de elevación de 30 m que cubren Asunción (tile S26 W058).

FABDEM viene en un zip de 2,1 GB; se extrae solo el tile, con pedidos por rango.
"""
import urllib.request
from pathlib import Path

from remotezip import RemoteZip

DATOS = Path(__file__).resolve().parent.parent / "datos"
GLO = "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S26_00_W058_00_DEM/Copernicus_DSM_COG_10_S26_00_W058_00_DEM.tif"
FAB_ZIP = "https://data.bris.ac.uk/datasets/s5hqmjcdj8yo2ibzi9b4ew3sn/S30W060-S20W050_FABDEM_V1-2.zip"
FAB_TILE = "S26W058_FABDEM_V1-2.tif"

DATOS.mkdir(exist_ok=True)
glo = DATOS / "glo30_S26W058.tif"
if not glo.exists():
    urllib.request.urlretrieve(GLO, glo)
print(glo.name, glo.stat().st_size)

fab = DATOS / FAB_TILE
if not fab.exists():
    with RemoteZip(FAB_ZIP) as z:
        z.extract(FAB_TILE, DATOS)
print(fab.name, fab.stat().st_size)
