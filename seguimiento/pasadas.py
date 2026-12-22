# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "rasterio", "pystac-client", "planetary-computer", "pillow", "scipy"]
# ///
"""Lista las pasadas de satélite de los últimos días sobre cada ciudad de seguimiento/ciudades.py y cuántas nubes tuvo cada una.

Sirve para saber si hay una foto nueva de la crecida. No baja imágenes: solo consulta el catálogo.

    uv run seguimiento/pasadas.py            los últimos 7 días
    uv run seguimiento/pasadas.py --dias 15

Una foto de Sentinel-2 o Landsat sirve si tiene pocas nubes sobre la ciudad (menos de 20 % de la escena es una
buena señal, pero hay que mirarla). Para sumarla: su fecha va a `FECHAS` en validacion/agua_satelite.py y, si
reemplaza a la última foto del visor, a `FOTOS` en visor/fotos.py. Después, los pasos de siempre. En las otras ciudades,
va a la lista de fotos de cada una (Concepción: `FOTOS` en fotos_conc.py).
"""
import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import planetary_computer
import pystac_client

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "validacion"))
import agua_satelite as satelite  # noqa: E402
from ciudades import CIUDADES, RAIZ  # noqa: E402

COLECCIONES = {"sentinel-2-l2a": "Sentinel-2 (foto, 10 m)", "landsat-c2-l2": "Landsat (foto, 30 m)", "sentinel-1-rtc": "Sentinel-1 (radar)"}


def main():
    opciones = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    opciones.add_argument("--dias", type=int, default=7, help="cuántos días para atrás mirar (7)")
    dias = opciones.parse_args().dias
    desde, hasta = date.today() - timedelta(days=dias), date.today() + timedelta(days=1)
    catalogo = pystac_client.Client.open(satelite.STAC, modifier=planetary_computer.sign_inplace)
    for ciudad in CIUDADES:
        # Las que ya se usan: las que muestra su página y, en Asunción, también las que corrigen el modelo
        capas = RAIZ / ciudad["pagina"] / "datos/capas.json"
        ya = {f["fecha"] for f in json.loads(capas.read_text())["fotos"]} if capas.exists() else set()
        if ciudad["pagina"] == "visor":
            ya |= {fecha for fecha, _, _ in satelite.FECHAS}
        pasadas = {}
        for coleccion, nombre in COLECCIONES.items():
            for item in catalogo.search(collections=[coleccion], bbox=ciudad["bbox"], datetime=f"{desde}/{hasta}").items():
                clave = (item.datetime.date().isoformat(), nombre)
                nubes = item.properties.get("eo:cloud_cover")
                # Una pasada puede venir en dos escenas: vale la más nublada, que es la que puede tapar la ciudad.
                pasadas[clave] = max(pasadas.get(clave) or 0, nubes) if nubes is not None else None
        print(f"\n===== {ciudad['nombre']} =====")
        for (fecha, nombre), nubes in sorted(pasadas.items()):
            detalle = "sin dato de nubes: el radar ve a través" if nubes is None else f"{nubes:.0f} % de nubes"
            print(f"{fecha}  {nombre}: {detalle}{'  (ya se usa)' if fecha in ya else ''}")
    print(f"\nDesde el {desde} hasta hoy. Si falta la de hoy, puede que el catálogo todavía no la tenga: probar más tarde.")


if __name__ == "__main__":
    main()
