"""Las ciudades vecinas, en el mismo mapa que Asunción: Mariano Roque Alonso y Limpio al norte, San Antonio y Villeta al sur (pedidos 39 y 40),
y el valle del Salado hasta el lago Ypacaraí al este, con San Bernardino y la ruta que viene de Luque (pedido 49).

Todo el mapa usa la regla del Puerto de Asunción. Las del norte y San Antonio no tienen regla propia; Villeta sí, y se mueve casi igual
(validacion/simular_sur.py). `/limpio`, `/villeta` y las otras abren este mapa ya ubicado ahí. El modelo de las vecinas es otro (la lectura
de Asunción más la pendiente del río) y se usa solo fuera del recuadro de Asunción, que está corregido con mucha más información.

Lo que sale de acá lo usan `armar.py` y `bajar_fotos.py`. En `datos/norte/`, `datos/sur/` y `datos/lago/`:
- lectura.tif        lectura de la regla con la que se moja cada punto
- lugares.json       lugares con agua que informó la prensa
- prueba.json        qué acierta contra las fotos de satélite
- rellenos.geojson   (norte) los rellenos posteriores al modelo de terreno, dibujados sobre la imagen de Planet Labs del 14-12-2026
- ruta.geojson       (lago) la ruta Luque-San Bernardino donde cruza el valle: va sobre un terraplén que el modelo de terreno no tiene
- reglas.csv         (sur) los días en que tienen dato las reglas de Asunción y de Villeta
- villeta_diarios.csv  (sur) los últimos niveles de la regla de Villeta

Los rellenos de Asunción que tampoco se simulan están en `datos/rellenos_asuncion.geojson`.
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import transform_bounds, transform_geom

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "validacion"))
import grilla  # noqa: E402

DATOS = {zona: grilla.DATOS / zona for zona in ("norte", "sur", "lago")}
NORTE = (-57.64, -25.25, -57.40, -25.07)  # oeste, sur, este, norte. Se pisa con el de Asunción: ahí vale el de Asunción
ASUNCION = grilla.BBOX
SUR = (-57.66, -25.58, ASUNCION[2], ASUNCION[1])  # sigue justo donde termina el de Asunción
LAGO = (NORTE[2], -25.39, -57.265, -25.11)      # sigue justo donde termina el del norte
TODO = (ASUNCION[0], SUR[1], LAGO[2], NORTE[3])  # el rectángulo que cubre todo
NUNCA = 99.0  # más que el tope de la regla: no se moja
# Dónde va el cartel de cada relleno, y qué dice
CARTELES = [((-57.6681, -25.3021), "Relleno nuevo:\nsin simular"), ((-57.5650, -25.2150), "Puerto y depósitos:\nsin simular"), ((-57.5830, -25.2030), "Relleno nuevo:\nsin simular"), ((-57.3930, -25.2050), "Ruta sin simular:\nno sabemos si se puede pasar")]


def cuadricula(malla):
    """La cuadrícula de la simulación de Asunción estirada hasta cubrir todo, y qué parte le toca a cada pedazo.

    Todo cae en los mismos píxeles: así los pedazos se tocan sin raya ni hueco. Devuelve la malla grande y, por pedazo, (nombre, filas, columnas).
    El de Asunción no lleva nombre. "-norte" es la franja de arriba, a todo el ancho; "-este", lo que queda a la derecha de Asunción; "-sur", lo de abajo, y "-lago", lo que sigue a la derecha de esos dos primeros.
    """
    t, (alto, ancho), crs = malla
    x0, y0, x1, y1 = transform_bounds("EPSG:4326", crs, *NORTE)
    sx0, sy0, *_ = transform_bounds("EPSG:4326", crs, *SUR)
    _, ly0, lx1, ly1 = transform_bounds("EPSG:4326", crs, *LAGO)
    arriba = math.ceil((y1 - t.f) / t.a)                       # filas por encima de Asunción
    derecha = math.ceil((x1 - (t.c + ancho * t.a)) / t.a)      # columnas a su derecha
    izquierda = math.floor((x0 - t.c) / t.a)                   # dónde empieza el norte
    abajo = arriba + math.floor((t.f - y0) / t.a)              # hasta qué fila llega
    final = math.ceil((lx1 - (t.c + ancho * t.a)) / t.a)       # columnas a la derecha de Asunción, con el lago
    fondo = arriba + math.floor((t.f - sy0) / t.a)             # la última fila del sur
    grande = (rasterio.Affine(t.a, 0, t.c, 0, t.e, t.f + arriba * t.a), (fondo, ancho + final), crs)
    return grande, [("", slice(arriba, arriba + alto), slice(0, ancho)), ("-norte", slice(0, arriba), slice(izquierda, ancho + derecha)),
                    ("-este", slice(arriba, abajo), slice(ancho, ancho + derecha)),
                    ("-sur", slice(arriba + alto, fondo), slice(math.floor((sx0 - t.c) / t.a), ancho)),
                    ("-lago", slice(arriba + math.floor((t.f - ly1) / t.a), arriba + math.floor((t.f - ly0) / t.a)), slice(ancho + derecha, ancho + final))]


def recorte(malla, filas, columnas):
    """La malla de un pedazo de otra."""
    t, _, crs = malla
    return rasterio.Affine(t.a, 0, t.c + columnas.start * t.a, 0, t.e, t.f + filas.start * t.e), (filas.stop - filas.start, columnas.stop - columnas.start), crs


def contorno(esquinas):
    """El borde de los cinco pedazos juntos, como anillo de [lon, lat], a partir de las esquinas (NO, NE, SE, SO) de cada uno."""
    asu, nor, est, sur, lago = esquinas
    return [asu[0], nor[3], nor[0], nor[1], *lago, est[2], est[3], sur[2], sur[3], sur[0], asu[3]]


def rellenos():
    """Lo que no se simula: los rellenos y la ruta del Salado, más nuevos o más angostos que lo que ve el modelo de terreno."""
    archivos = (grilla.DATOS / "rellenos_asuncion.geojson", DATOS["norte"] / "rellenos.geojson", DATOS["lago"] / "ruta.geojson")
    return [f["geometry"] for archivo in archivos for f in json.loads(archivo.read_text())["features"]]


def sin_rellenos(lectura, malla):
    """El modelo de terreno es anterior a los rellenos: ahí no se simula. Están en la zona de Asunción, donde también se pisaban."""
    t, forma, crs = malla
    dentro = rasterize([(transform_geom("EPSG:4326", crs, g), 1) for g in rellenos()], forma, transform=t) == 1
    return np.where(dentro, NUNCA, lectura)


def sin_simular():
    """Los rellenos y sus carteles, como GeoJSON para el mapa."""
    rasgo = lambda g, **p: {"type": "Feature", "properties": p, "geometry": g}  # noqa: E731
    return {"type": "FeatureCollection", "features": [*(rasgo(g) for g in rellenos()),
            *(rasgo({"type": "Point", "coordinates": list(donde)}, texto=texto) for donde, texto in CARTELES)]}


def leer(zona, archivo):
    return json.loads((DATOS[zona] / archivo).read_text())


def lugares():
    return [p for zona in DATOS for p in leer(zona, "lugares.json")]


def prueba(zona, lectura, malla):
    """Cuántos informes de prensa de esa zona acierta lo que se muestra, en el punto y a una cuadra, y las cifras contra las fotos de satélite."""
    t, _, crs = malla
    controles = [p for p in leer(zona, "lugares.json") if p.get("control")]
    en_el_punto = a_una_cuadra = 0
    simulado = {}   # con cuánto moja el punto exacto de cada lugar
    for p in controles:
        cuadra = math.ceil(100 / (t.a * math.cos(math.radians(p["lat"]))))
        x, y, *_ = transform_bounds("EPSG:4326", crs, p["lon"], p["lat"], p["lon"], p["lat"])
        fila, col = int((y - t.f) / t.e), int((x - t.c) / t.a)
        cerca = lectura[fila - cuadra:fila + cuadra + 1, col - cuadra:col + cuadra + 1]
        en_el_punto += bool(lectura[fila, col] <= p["nivel"])   # todos dicen que había agua
        a_una_cuadra += bool(cerca.min() <= p["nivel"])
        simulado[p["lugar"]] = (p["nivel"], round(float(lectura[fila, col]), 2))
    if not controles:   # el lago: ninguna nota dice un lugar que se pueda ubicar
        return leer(zona, "prueba.json")
    niveles = [p["nivel"] for p in controles]
    costanera = simulado.get("Costanera de Villeta")   # la página avisa que ahí se queda corta
    return {**({"costanera": dict(zip(("informado", "simulado"), costanera))} if costanera else {}), "informes": len(controles), "lugares": len({(p["lat"], p["lon"]) for p in controles}), "informes_desde": min(niveles), "informes_hasta": max(niveles),
            "en_el_punto": en_el_punto, "a_una_cuadra": a_una_cuadra, **leer(zona, "prueba.json")}


def regla_de_villeta(fechas):
    """Cómo pasar de la regla de Asunción a la de Villeta, y lo que marcó de verdad la de Villeta en esas fechas."""
    medidas = {}
    for archivo, columna in (("reglas.csv", "villeta"), ("villeta_diarios.csv", "nivel_m")):
        with open(DATOS["sur"] / archivo, newline="") as f:
            medidas |= {r["fecha"]: float(r[columna]) for r in csv.DictReader(f) if r[columna]}
    return {**leer("sur", "prueba.json")["reglas"], "medidas": {f: medidas[f] for f in sorted(fechas) if f in medidas}}
