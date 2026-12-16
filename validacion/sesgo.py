# /// script
# requires-python = ">=3.11"
# dependencies = ["rasterio", "numpy", "scipy", "scikit-image", "geopandas", "pyogrio", "matplotlib"]
# ///
"""Mide cuánto se adelanta el modelo sin corregir donde las fotos de satélite permiten saberlo.

1. Píxeles vistos secos con un nivel del río y con agua con otro más alto: la lectura real que
   los moja está entre las dos. Se compara con la del modelo (FABDEM + Costanera, sin desfase).
2. Con distintos desfases sumados al modelo: qué parte del agua vista moja y qué parte del suelo
   abierto visto seco deja seco, sumando los píxeles de todas las fotos.

De acá sale la decisión de sumar el desfase del mojón fuera de lo edificado
(`medir.MEJOR_VARIANTE`). Cómo le va a cada variante con los informes de prensa lo imprime
`medir.py`. No escribe archivos. Antes hay que correr `agua_satelite.py` y `medir.py`.
"""
import numpy as np
import rasterio

import medir
from grilla import CERO_HIDROMETRO, CRESTA_COSTANERA, DATOS, FABDEM, grilla, leer_dem
from modelo import cauce, cota_de_inundacion

DESFASES_M = (0.0, 0.5, medir.DESFASE_MOJON, 1.0, 1.25, 1.5, 2.0, 2.5)
MIN_PIXELES = 30  # tramos de lectura del modelo con menos píxeles que esto no se informan


def leer(nombre):
    with rasterio.open(DATOS / nombre) as ds:
        return ds.read(1)


def main():
    comun = grilla()
    dem = leer_dem(FABDEM)
    rio = cauce(dem)
    zona, costanera, cobertura = leer("zona_asuncion.tif") == 1, leer("costanera.tif") == 1, leer("cobertura_worldcover_2021.tif")
    modelo = cota_de_inundacion(dem) - CERO_HIDROMETRO
    modelo = np.where(costanera, np.maximum(modelo, CRESTA_COSTANERA), modelo)
    fechas = medir.leer_fechas(rio, zona)
    permanente = min(fechas, key=lambda f: f["nivel"])["conectada"] | rio
    abierto = np.isin(cobertura, medir.COBERTURAS["abierto"])
    fotos = [f for f in fechas if f["sensor"] in medir.FOTOS_ACTUALES and f["fecha"] >= medir.DESDE and f["seco"] is not None]
    for f in fotos:
        f["vista"], f["seca"] = medir.observado(f, comun, abierto)
    desde, hasta = medir.limites_vistos(fotos)
    alcanzable = ~permanente & (modelo <= medir.REGLA_MAX_M)

    print("1. PÍXELES ACOTADOS POR LAS FOTOS: vistos secos con un nivel y con agua con otro más alto")
    acotado = alcanzable & np.isfinite(desde) & np.isfinite(hasta)
    for nombre, donde in (("Asunción", acotado & zona), ("toda la grilla", acotado)):
        medio = (desde[donde] + hasta[donde]) / 2
        adelanto = medio - modelo[donde]
        print(f"\n{nombre}: {donde.sum()} píxeles; entre el nivel seco y el mojado hay {np.median((hasta - desde)[donde]):.2f} m (mediana). "
              f"Lectura vista menos lectura del modelo: mediana {np.median(adelanto):+.2f} m, "
              f"cuartiles {np.percentile(adelanto, 25):+.2f} y {np.percentile(adelanto, 75):+.2f}")
        for piso in np.arange(-2.0, medir.REGLA_MAX_M):
            tramo = (modelo[donde] >= piso) & (modelo[donde] < piso + 1)
            if tramo.sum() >= MIN_PIXELES:
                print(f"   modelo {piso:3.0f} a {piso + 1:2.0f} m: {tramo.sum():5d} píxeles, visto {np.median(medio[tramo]):.2f} m (mediana)")

    print("\n2. DESFASE SUMADO AL MODELO, contra todas las fotos. Agua: fotos de subida. Seco: suelo abierto, todas las fotos")
    clases = {"abierto": abierto, "árboles": np.isin(cobertura, medir.COBERTURAS["arboles"]), "edificado": np.isin(cobertura, medir.COBERTURAS["edificado"])}
    for nombre, donde in (("Asunción", alcanzable & zona), ("toda la grilla", alcanzable)):
        print(f"\n{nombre}\n desfase | " + " | ".join(f"moja del agua en {c:9}" for c in clases) + " | deja seco lo seco")
        for desfase in DESFASES_M:
            corrido = modelo + desfase
            celdas = []
            for clase in clases.values():
                aciertos = total = 0
                for f in fotos:
                    agua = f["vista"] & f["subiendo"] & donde & clase
                    aciertos += (corrido[agua] <= f["nivel"]).sum()
                    total += agua.sum()
                celdas.append(f"{100 * aciertos / total:5.1f} % de {total:6d}  ")
            aciertos = total = 0
            for f in fotos:
                seca = f["seca"] & donde
                aciertos += (corrido[seca] > f["nivel"]).sum()
                total += seca.sum()
            print(f" {desfase:+7.2f} | " + " | ".join(celdas) + f" | {100 * aciertos / total:5.1f} % de {total}")


if __name__ == "__main__":
    main()
