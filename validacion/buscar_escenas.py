# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "rasterio", "pystac-client", "planetary-computer", "pillow", "scipy"]
# ///
"""Lista las fotos de satélite con pocas nubes de las crecidas desde 2014, con el nivel del río de cada día.

Escribe datos/escenas_candidatas.csv. De ahí se eligen a mano las fechas que entran en
`agua_satelite.FECHAS`: una cada 30 cm de río, más o menos, para ver hasta dónde llega el agua
con cada nivel. No baja imágenes: solo consulta el catálogo y el hidrómetro de la DMH.
"""
import csv

import planetary_computer
import pystac_client

import agua_satelite as satelite
import grilla

SALIDA = grilla.DATOS / "escenas_candidatas.csv"
VENTANAS = ["2014-05-15/2014-09-15", "2015-11-15/2016-04-15", "2017-12-01/2018-06-30", "2019-03-01/2019-08-31", "2023-10-01/2024-02-29"]
TOPE_NUBES = {"sentinel-2-l2a": 20, "landsat-c2-l2": 30}  # % de la escena entera


def candidatas():
    """{(fecha, sensor): % de nubes de la escena más limpia} de las fechas que todavía no están en FECHAS."""
    ya = {(fecha, sensor) for fecha, _, sensor in satelite.FECHAS}
    catalogo = pystac_client.Client.open(satelite.STAC, modifier=planetary_computer.sign_inplace)
    halladas = {}
    for ventana in VENTANAS:
        for coleccion, tope in TOPE_NUBES.items():
            busqueda = catalogo.search(collections=[coleccion], bbox=grilla.BBOX, datetime=ventana, query={"eo:cloud_cover": {"lt": tope}})
            for item in busqueda.items():
                if coleccion == "landsat-c2-l2" and "oli" not in item.properties["instruments"]:
                    continue
                clave = (item.datetime.date().isoformat(), "oli" if coleccion == "landsat-c2-l2" else "s2")
                if clave not in ya:
                    halladas[clave] = min(halladas.get(clave, 100.0), item.properties["eo:cloud_cover"])
    return halladas


def main():
    halladas = candidatas()
    print(f"{len(halladas)} fechas candidatas")
    with open(SALIDA, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["fecha", "sensor", "nubes_pct", "nivel_m"])
        for (fecha, sensor), nubes in sorted(halladas.items()):
            nivel, _ = satelite.nivel_dmh(fecha)
            w.writerow([fecha, sensor, f"{nubes:.0f}", nivel])
            fh.flush()
            print(fecha, sensor, f"{nubes:.0f}", nivel)


if __name__ == "__main__":
    main()
