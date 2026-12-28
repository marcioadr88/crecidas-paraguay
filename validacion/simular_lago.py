# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "rasterio", "scipy", "scikit-image", "pystac-client", "planetary-computer"]
# ///
"""Lectura de la regla del Puerto de Asunción con la que se moja cada punto del valle del Salado y del lago Ypacaraí. Escribe datos/lago/lectura.tif.

Necesita el terreno de `validacion/bajar_dem.py`. En la página se usa solo al este del recuadro del norte (visor/vecinas.py).

El lago desagua en el río Paraguay por el río Salado. Con el río crecido, el agua entra al revés por ese valle: es lo que se simula. La lluvia
que cae en la cuenca del lago no se simula. El modelo es el del norte (`simular_norte.py`), que llega hasta el borde del valle: acá se sigue
con la misma altura de agua que tiene ahí, sin sumarle pendiente, porque el valle está quieto.
"""
import sys
from pathlib import Path

import numpy as np
import rasterio
from scipy import ndimage

RAIZ = Path(__file__).resolve().parent.parent
LAGO = RAIZ / "datos" / "lago"   # lo que usa la página: visor/vecinas.py
sys.path.insert(0, str(RAIZ / "validacion"))
import modelo  # noqa: E402
from simular_norte import CERO, DESFASE, PENDIENTE, PISO, cobertura, km_de_rio, terreno  # noqa: E402

BBOX = (-57.64, -25.40, -57.25, -25.07)   # desde el río: el agua tiene que llegar por algún lado. Lo que se muestra está en visor/vecinas.py
COSTURA = -57.40                          # hasta acá llega el modelo del norte
DESFASE_VALLE = 0.25                      # m. Con los 0,79 de Asunción, acá mojaba 78 % del agua que ven las fotos; con esto, 93 %, y deja seco 97 % del suelo bajo
TRANSICION = 0.02                         # grados: en esos 2 km se pasa de un desfase al otro, para que el agua no salte en la costura
RINCON = -57.43                           # de acá a la costura, al sur del valle, el punto del río más cercano cae en Asunción y el agua bajaba 60 cm de golpe
VALLE = (-25.22, -25.11)                  # entre estas latitudes el valle cruza la costura


def kilometros(forma, t):
    """Los del norte hasta la costura; al este, los que tiene la costura a esa altura del valle."""
    km = km_de_rio(forma, t)
    fila = lambda lat: int((lat - t.f) / t.e)  # noqa: E731
    col, abajo, arriba = int((COSTURA - t.c) / t.a), fila(VALLE[0]), fila(VALLE[1])
    km[abajo:, int((RINCON - t.c) / t.a):col] = km[abajo, col]
    km[arriba:, col:] = km[np.minimum(np.arange(arriba, forma[0]), abajo), col][:, None]
    return km


def calcular(desfase_valle=DESFASE_VALLE):
    """El terreno sin la pendiente del río (el agua queda plana), su ubicación y la lectura con la que se moja cada punto."""
    dem, t, crs = terreno(BBOX)
    plano = np.maximum(dem - PENDIENTE * np.maximum(kilometros(dem.shape, t), 0), PISO)
    edificado = ndimage.uniform_filter((cobertura(dem, t, crs, LAGO, BBOX) == 50).astype("float32"), 3)
    lon = t.c + t.a * (np.arange(dem.shape[1]) + .5)
    desfase = DESFASE + np.clip((lon - COSTURA) / TRANSICION, 0, 1) * (desfase_valle - DESFASE)
    lectura = modelo.cota_de_inundacion(plano) - CERO + desfase * (1 - edificado)
    return plano, t, crs, modelo.con_camino_al_rio(lectura, modelo.cauce(plano))


if __name__ == "__main__":
    LAGO.mkdir(exist_ok=True)
    _, t, crs, lec = calcular()
    # Lo que se muestra, el rincón y un poco del modelo del norte, que ahí vale lo mismo: al interpolar, los dos se tocan sin dejar una raya seca
    corte = int((RINCON - t.c) / t.a)
    lec, t = lec[:, corte:], t * rasterio.Affine.translation(corte, 0)
    with rasterio.open(LAGO / "lectura.tif", "w", driver="GTiff", height=lec.shape[0], width=lec.shape[1], count=1, dtype="float32", crs=crs, transform=t, compress="deflate") as d:
        d.write(lec.astype("float32"), 1)
    print(lec.shape, "lectura.tif:", {n: round(float((lec <= n).mean()), 3) for n in (4, 6, 7.5, 8.68, 9.01, 9.23, 10, 12)})
