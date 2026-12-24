# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "rasterio", "pystac-client", "planetary-computer", "pillow", "scipy"]
# ///
"""Agua observada por satélite sobre Asunción, en la grilla común, con el nivel del río de cada fecha.

Para cada fecha baja de Planetary Computer solo la ventana que cubre la grilla y escribe:

- datos/agua/<fecha>_<sensor>.tif        1 = agua, 0 = tierra a la vista, 255 = sin dato
- datos/agua/vista/<fecha>_<sensor>.png  vista rápida
- datos/agua/<fecha>_<sensor>_10m.tif    la misma máscara a 10 m (solo Sentinel-2 y Sentinel-1)
- datos/niveles.csv                      lectura del hidrómetro de Asunción (DMH) de cada fecha
- datos/niveles_diarios.csv              las últimas 120 lecturas diarias del hidrómetro
- datos/niveles_consulta.txt             cuándo se leyeron por última vez de la DMH (día y hora)
- datos/agua/resumen.csv                 una fila por fecha y sensor

Dos reglas, según el sensor:

- Ópticos (Landsat, Sentinel-2): índice de agua con umbral fijo (MNDWI > 0, o NDWI > 0 en
  Landsat MSS). Las nubes quedan sin dato.
- Radar (Sentinel-1): retrodispersión VH por debajo de un umbral que se fija en cada escena con
  agua y tierra seguras (ver `referencias`). Atraviesa las nubes, pero entre casas o bajo árboles
  no distingue el agua: esos píxeles quedan sin dato.

Se puede volver a correr: saltea las fechas ya escritas y las lecturas ya bajadas.
"""
import csv
import json
import math
import re
import subprocess
import sys
import time
import urllib.request
from datetime import date, datetime
from pathlib import Path

import numpy as np
import planetary_computer
import pystac_client
import rasterio
from PIL import Image
from rasterio.errors import WindowError
from rasterio.transform import array_bounds
from rasterio.warp import Resampling, reproject, transform_bounds
from rasterio.windows import Window, from_bounds
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grilla  # noqa: E402
from mascaras import MANCHA_MINIMA_M2, sin_manchas  # noqa: E402

STAC = "https://planetarycomputer.microsoft.com/api/stac/v1"
DMH = "https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php?code=2000086218&page={}"
DMH_VILLETA = "https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php?code=2000086211&page={}"
FILAS_POR_PAGINA = 15

AGUA = grilla.DATOS / "agua"
VISTA = AGUA / "vista"
NIVELES = grilla.DATOS / "niveles.csv"
DIARIOS = grilla.DATOS / "niveles_diarios.csv"
DIARIOS_VILLETA = grilla.DATOS / "sur" / "villeta_diarios.csv"  # la página dice cuánto marcó la regla de Villeta ese día
CONSULTA = grilla.DATOS / "niveles_consulta.txt"  # la DMH da un nivel por día, sin hora: se guarda cuándo se lo fue a buscar
PAGINAS_DIARIOS = 8  # 8 páginas de 15 filas = 120 días
RESUMEN = AGUA / "resumen.csv"
COBERTURA = grilla.DATOS / "cobertura_worldcover_2021.tif"
DIEZ_METROS = ("s2", "s1")  # sensores con píxel nativo de 10 m
CRS_10M = "EPSG:32721"  # UTM 21 S, el de las escenas Sentinel-2 y Sentinel-1 RTC de Asunción

# (fecha, colección, sensor). La referencia de aguas bajas es 2017-03-21: la tesis de Pereira
# cita 31-03-2017, pero ese día no hay ninguna escena Landsat sobre Asunción en el catálogo.
# Entre el 18-11 y el 11-12-2026 las 12 pasadas de Sentinel-2 tienen 70 % de nubes o más: la
# subida de 1,7 a 6,4 m solo la registró el radar. El 13-11 hay óptico y radar el mismo día.
FECHAS = [
    ("1983-06-04", "landsat-c2-l1", "mss"),
    ("1983-08-07", "landsat-c2-l1", "mss"),
    ("1992-05-19", "landsat-c2-l2", "tm"),
    ("1992-08-07", "landsat-c2-l2", "tm"),
    ("2014-07-19", "landsat-c2-l2", "oli"),
    ("2014-08-04", "landsat-c2-l2", "oli"),
    ("2014-08-20", "landsat-c2-l2", "oli"),
    ("2015-12-29", "landsat-c2-l2", "oli"),
    ("2015-12-31", "sentinel-2-l2a", "s2"),
    ("2016-01-03", "sentinel-2-l2a", "s2"),
    ("2016-01-14", "landsat-c2-l2", "oli"),
    ("2016-01-20", "sentinel-2-l2a", "s2"),
    ("2016-01-22", "landsat-c2-l2", "etm"),
    ("2016-03-18", "landsat-c2-l2", "oli"),
    ("2017-03-21", "landsat-c2-l2", "oli"),
    # Escalera de niveles: fotos sin nubes de la subida y la bajada de 2018 y 2019, elegidas con
    # `buscar_escenas.py` para tener una cada 30 cm de río, más o menos, entre 2 y 7,9 m.
    ("2018-01-09", "sentinel-2-l2a", "s2"),
    ("2018-02-03", "sentinel-2-l2a", "s2"),
    ("2018-04-12", "sentinel-2-l2a", "s2"),
    ("2018-05-17", "sentinel-2-l2a", "s2"),
    ("2019-03-03", "sentinel-2-l2a", "s2"),
    ("2019-03-23", "sentinel-2-l2a", "s2"),
    ("2019-03-25", "sentinel-2-l2a", "s2"),
    ("2019-03-28", "sentinel-2-l2a", "s2"),
    ("2019-03-30", "sentinel-2-l2a", "s2"),
    ("2019-04-09", "sentinel-2-l2a", "s2"),
    ("2019-04-14", "sentinel-2-l2a", "s2"),
    ("2019-05-14", "landsat-c2-l2", "oli"),
    ("2019-05-17", "sentinel-2-l2a", "s2"),
    ("2019-05-27", "sentinel-2-l2a", "s2"),
    ("2019-06-06", "sentinel-2-l2a", "s2"),
    ("2019-06-21", "sentinel-2-l2a", "s2"),
    ("2019-06-26", "sentinel-2-l2a", "s2"),
    ("2019-07-06", "sentinel-2-l2a", "s2"),
    ("2019-07-31", "sentinel-2-l2a", "s2"),
    ("2019-08-07", "sentinel-2-l2a", "s2"),
    ("2019-08-15", "sentinel-2-l2a", "s2"),
    ("2019-08-20", "sentinel-2-l2a", "s2"),
    ("2019-08-27", "sentinel-2-l2a", "s2"),
    ("2023-10-03", "sentinel-2-l2a", "s2"),
    ("2023-12-12", "sentinel-2-l2a", "s2"),
    ("2026-11-13", "sentinel-2-l2a", "s2"),
    ("2026-11-13", "sentinel-1-rtc", "s1"),
    ("2026-11-25", "sentinel-1-rtc", "s1"),
    ("2026-11-30", "sentinel-1-rtc", "s1"),
    ("2026-12-07", "sentinel-1-rtc", "s1"),
    ("2026-12-12", "sentinel-1-rtc", "s1"),
    ("2026-12-13", "sentinel-2-l2a", "s2"),
    ("2026-12-16", "sentinel-2-l2a", "s2"),  # 40 % de nubes en la escena, 84 % de Asunción a la vista
    ("2026-12-18", "sentinel-2-l2a", "s2"),  # 80 % de nubes en la escena; la franja del puerto, tapada. El resto de la costa, a la vista
]
INSTRUMENTO = {"mss": "mss", "tm": "tm", "etm": "etm+", "oli": "oli", "s2": "msi"}
INDICE = {"mss": "NDWI", "tm": "MNDWI", "etm": "MNDWI", "oli": "MNDWI", "s2": "MNDWI", "s1": "VH dB"}
UMBRAL = 0.0
# "Suelo seco seguro": índice claramente de tierra y mucha reflectancia en el infrarrojo de onda
# corta, que el agua apaga aunque tenga pasto encima. El suelo oscuro o en sombra no cuenta.
SECO_INDICE = -0.10
SECO_SWIR = 0.15
CON_SWIR = ("tm", "etm", "oli", "s2")

BAJANTE = AGUA / "2017-03-21_oli.tif"  # río en 1,69 m: lo que ahí es agua, es agua con cualquier nivel
ALTO_SEGURO_M = 12.0  # metros sobre el cero del hidrómetro; el récord es 9,01
RADAR_NO_VE = (10, 50)  # WorldCover: árboles y edificado
SUELO_ABIERTO = (20, 30, 40, 60)  # arbustos, pasto, cultivo, suelo desnudo
SIN_DATO_RTC = -32768.0
VENTANA_RADAR = 5  # píxeles de 10 m que se promedian para bajar el moteado
PIXEL_COMUN_M2 = 30.87 * 27.91  # píxel de la grilla común a 25,3° S
UMBRALES_DB = np.arange(-30.0, -8.0, 0.1)
MIN_REFERENCIA = 1000  # píxeles de agua y de tierra seguras que hacen falta para fijar el umbral

QA_LANDSAT_L2 = 0b11011  # relleno, nube dilatada, nube, sombra de nube
QA_LANDSAT_MSS = 0b01001  # relleno, nube
BORDE_MSS = 2  # píxeles de la grilla (= 1 píxel MSS de 60 m) que se descartan junto al relleno
SCL_SIN_DATO = (0, 1, 3, 8, 9, 10)
BANDA_S2 = {"B03": "2", "B11": "11"}  # band_id de MTD_MSIL2A.xml
PALETA = {0: (215, 215, 215), 1: (30, 100, 220), 255: (255, 255, 255)}


# ---------------------------------------------------------------- hidrómetro

_paginas = {}
_ultimo_pedido = 0.0


def _pagina_dmh(n, regla=None):
    """Filas {fecha: nivel} de una página de la DMH; vacío si no se pudo bajar. Un pedido por segundo. `regla`: la de otra ciudad."""
    global _ultimo_pedido
    direccion = (regla or DMH).format(n)
    if direccion not in _paginas:
        time.sleep(max(0.0, 1.1 - (time.monotonic() - _ultimo_pedido)))
        r = subprocess.run(
            ["curl", "-s", "-m", "60", "--retry", "2", "-A", "Mozilla/5.0", direccion],
            capture_output=True, text=True, errors="replace",
        )
        _ultimo_pedido = time.monotonic()
        filas = re.findall(
            r"(\d{2}-\d{2}-\d{4})</span>\s*</td>\s*<td[^>]*>\s*<span>\s*(-?\d+(?:\.\d+)?)\s*m\s*<", r.stdout
        )
        _paginas[direccion] = {datetime.strptime(f, "%d-%m-%Y").date(): v for f, v in filas}
    return _paginas[direccion]


def nivel_dmh(fecha):
    """(nivel_m, url) del hidrómetro para esa fecha, o ("", "") con el motivo impreso. Nunca estima."""
    dia = date.fromisoformat(fecha)
    pagina = (date.today() - dia).days // FILAS_POR_PAGINA + 1
    vistas = set()
    while pagina >= 1 and pagina not in vistas:
        vistas.add(pagina)
        filas = _pagina_dmh(pagina)
        if not filas:
            print(f"  nivel {fecha}: no se pudo leer la página {pagina} de la DMH")
            return "", ""
        if dia in filas:
            return filas[dia], DMH.format(pagina)
        if dia > max(filas):
            pagina -= max(1, (dia - max(filas)).days // FILAS_POR_PAGINA)
        elif dia < min(filas):
            pagina += max(1, (min(filas) - dia).days // FILAS_POR_PAGINA)
        else:
            break
    print(f"  nivel {fecha}: la DMH no tiene registro de ese día (páginas vistas: {sorted(vistas)})")
    return "", ""


def niveles(fechas):
    """Lee datos/niveles.csv, baja las lecturas que falten y lo reescribe. Devuelve {fecha: nivel}."""
    filas = {}
    if NIVELES.exists():
        with open(NIVELES, newline="") as f:
            filas = {r["fecha"]: r for r in csv.DictReader(f)}
    for fecha in fechas:
        if not filas.get(fecha, {}).get("nivel_m"):
            nivel, url = nivel_dmh(fecha)
            filas[fecha] = {"fecha": fecha, "nivel_m": nivel, "url": url}
    with open(NIVELES, "w", newline="") as f:
        w = csv.DictWriter(f, ["fecha", "nivel_m", "url"])
        w.writeheader()
        w.writerows(filas[k] for k in sorted(filas))
    return {k: v["nivel_m"] for k, v in filas.items()}


def niveles_diarios(archivo=DIARIOS, regla=None):
    """Reescribe el archivo de niveles diarios con las últimas lecturas. Si falta una página, no lo toca."""
    filas = {}
    for n in range(1, PAGINAS_DIARIOS + 1):
        pagina = _pagina_dmh(n, regla)
        if not pagina:
            print(f"  niveles diarios: no se pudo leer la página {n} de la DMH; {archivo.name} queda como estaba")
            return
        filas |= pagina
    with open(archivo, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["fecha", "nivel_m"])
        w.writerows((dia.isoformat(), v) for dia, v in sorted(filas.items()))
    if archivo == DIARIOS:
        CONSULTA.write_text(datetime.now().astimezone().isoformat(timespec="minutes") + "\n")
    print(f"  {archivo.name}: {len(filas)} días, del {min(filas)} al {max(filas)}")


# ---------------------------------------------------------------- lectura remota


def leer(href, malla, remuestreo, dtype="float32", nodata=None, banda=1):
    """Lee de un COG remoto solo la ventana que cubre la malla y la remuestrea sobre ella.

    Devuelve None si la escena no toca la malla. Los píxeles sin fuente quedan en 0.
    """
    transform, forma, crs = malla
    with rasterio.open(href) as ds:
        oeste, sur, este, norte = transform_bounds(crs, ds.crs, *array_bounds(*forma, transform), densify_pts=21)
        m = 4 * ds.res[0]
        v = from_bounds(oeste - m, sur - m, este + m, norte + m, ds.transform).round_offsets().round_lengths()
        try:
            v = v.intersection(Window(0, 0, ds.width, ds.height))
        except WindowError:
            return None
        origen = ds.read(banda, window=v)
        t_origen, crs_origen = ds.window_transform(v), ds.crs
    destino = np.zeros(forma, dtype)
    reproject(
        origen, destino,
        src_transform=t_origen, src_crs=crs_origen, src_nodata=nodata,
        dst_transform=transform, dst_crs=crs, dst_nodata=nodata,
        resampling=remuestreo,
    )
    return destino


def erosionar(m, r):
    """Erosión binaria con ventana cuadrada de lado 2r+1; fuera de la malla cuenta como verdadero."""
    alto, ancho = m.shape
    p = np.pad(m, r, constant_values=True)
    sal = m.copy()
    for dy in range(2 * r + 1):
        for dx in range(2 * r + 1):
            sal &= p[dy : dy + alto, dx : dx + ancho]
    return sal


def _texto(href):
    with urllib.request.urlopen(href, timeout=60) as r:
        return r.read().decode()


def desplazamiento_s2(item):
    """BOA_ADD_OFFSET (en DN) de B03 y B11 según el MTD_MSIL2A.xml de la escena.

    Planetary Computer entrega los DN tal como los publica ESA, sin armonizar: desde la línea de
    proceso 04.00 traen +1000 y el XML declara BOA_ADD_OFFSET = -1000; antes no hay desplazamiento.
    Se exige que el XML coincida con lo que indica `s2:processing_baseline`.
    """
    xml = _texto(item.assets["product-metadata"].href)
    en_xml = dict(re.findall(r'<BOA_ADD_OFFSET band_id="(\d+)">(-?\d+)</BOA_ADD_OFFSET>', xml))
    linea = item.properties["s2:processing_baseline"]
    esperado = -1000 if float(linea) >= 4.0 else 0
    despl = {b: int(en_xml.get(i, 0)) for b, i in BANDA_S2.items()}
    if set(despl.values()) != {esperado}:
        raise RuntimeError(f"{item.id}: BOA_ADD_OFFSET {despl} no coincide con la línea de proceso {linea}")
    if re.search(r"<BOA_QUANTIFICATION_VALUE[^>]*>10000<", xml) is None:
        raise RuntimeError(f"{item.id}: BOA_QUANTIFICATION_VALUE distinto de 10000")
    return despl


def indice_escena(item, sensor, malla, nativo=False):
    """(índice de agua, válido, n de píxeles válidos con reflectancia negativa, reflectancia infrarroja) de una escena.

    None si la escena no toca la malla. El infrarrojo es de onda corta salvo en MSS, que no lo tiene.
    """
    a = item.assets
    if sensor == "s2":
        # A 10 m nativos B03 ya está en la malla; B11 (20 m) se interpola.
        verde = leer(a["B03"].href, malla, Resampling.nearest if nativo else Resampling.average, nodata=0)
        if verde is None:
            return None
        otra = leer(a["B11"].href, malla, Resampling.bilinear if nativo else Resampling.average, nodata=0)
        scl = leer(a["SCL"].href, malla, Resampling.nearest, "uint8")
        valido = (verde > 0) & (otra > 0) & ~np.isin(scl, SCL_SIN_DATO)
        despl = desplazamiento_s2(item)
        verde = (verde + despl["B03"]) / 10000
        otra = (otra + despl["B11"]) / 10000
    elif sensor == "mss":
        verde = leer(a["green"].href, malla, Resampling.bilinear, nodata=0)
        if verde is None:
            return None
        otra = leer(a["nir09"].href, malla, Resampling.bilinear, nodata=0)
        qa = leer(a["qa_pixel"].href, malla, Resampling.nearest, "uint16")
        # La última fila de píxeles MSS junto al relleno de la escena viene degradada (deja una raya
        # de "tierra" que cruza el río en la costura del mosaico): se descarta y la cubre la otra escena.
        huella = erosionar((verde > 0) & (otra > 0) & (qa & 1 == 0) & (qa > 0), BORDE_MSS)
        valido = huella & (qa & QA_LANDSAT_MSS == 0)
        mtl = json.loads(_texto(a["mtl.json"].href))["LANDSAT_METADATA_FILE"]
        coef = mtl["LEVEL1_RADIOMETRIC_RESCALING"]
        seno = math.sin(math.radians(float(mtl["IMAGE_ATTRIBUTES"]["SUN_ELEVATION"])))
        n_verde = a["green"].extra_fields["eo:bands"][0]["name"][-1]
        n_nir = a["nir09"].extra_fields["eo:bands"][0]["name"][-1]
        verde = (float(coef[f"REFLECTANCE_MULT_BAND_{n_verde}"]) * verde + float(coef[f"REFLECTANCE_ADD_BAND_{n_verde}"])) / seno
        otra = (float(coef[f"REFLECTANCE_MULT_BAND_{n_nir}"]) * otra + float(coef[f"REFLECTANCE_ADD_BAND_{n_nir}"])) / seno
    else:
        verde = leer(a["green"].href, malla, Resampling.bilinear, nodata=0)
        if verde is None:
            return None
        otra = leer(a["swir16"].href, malla, Resampling.bilinear, nodata=0)
        qa = leer(a["qa_pixel"].href, malla, Resampling.nearest, "uint16")
        valido = (verde > 0) & (otra > 0) & (qa > 0) & (qa & QA_LANDSAT_L2 == 0)
        verde = verde * 0.0000275 - 0.2
        otra = otra * 0.0000275 - 0.2
    # Una reflectancia negativa (agua muy oscura tras la corrección atmosférica) invierte el signo
    # del cociente; se acota a 0 para que el índice conserve el signo de verde - infrarrojo.
    negativos = int((valido & ((verde < 0) | (otra < 0))).sum())
    verde, otra = np.maximum(verde, 0), np.maximum(otra, 0)
    suma = verde + otra
    indice = np.divide(verde - otra, suma, out=np.zeros(suma.shape, "float32"), where=suma > 0, dtype="float32")
    return indice, valido, negativos, otra


def componer(items, sensor, malla, nativo=False):
    """Mosaico de las escenas de una fecha: gana el primer píxel válido.

    Devuelve (máscara de agua, índice, suelo seco seguro, escenas usadas, reflectancias negativas).
    """
    forma = malla[1]
    mascara = np.full(forma, 255, "uint8")
    indice = np.full(forma, np.nan, "float32")
    seco = np.zeros(forma, bool)
    usadas, negativos = [], 0
    for item in items:
        falta = mascara == 255
        if not falta.any():
            break
        r = indice_escena(item, sensor, malla, nativo)
        if r is None:
            continue
        ind, valido, neg, infrarrojo = r
        poner = falta & valido
        if poner.any():
            indice[poner] = ind[poner]
            mascara[poner] = ind[poner] > UMBRAL
            seco[poner] = (ind[poner] < SECO_INDICE) & (infrarrojo[poner] >= SECO_SWIR)
            usadas.append(item.id)
            negativos += neg
    return mascara, indice, seco, usadas, negativos


def otsu(valores, clases=256):
    """Umbral de Otsu de un índice normalizado (-1 a 1); NaN si no hay píxeles."""
    if valores.size == 0:
        return float("nan")
    h, bordes = np.histogram(valores, bins=clases, range=(-1, 1))
    centros = (bordes[:-1] + bordes[1:]) / 2
    n0 = np.cumsum(h)[:-1]
    n1 = h.sum() - n0
    s0 = np.cumsum(h * centros)[:-1]
    s1 = (h * centros).sum() - s0
    with np.errstate(divide="ignore", invalid="ignore"):
        entre = n0 * n1 * (s0 / n0 - s1 / n1) ** 2
    if not np.isfinite(entre).any():
        return float("nan")
    return float(bordes[np.nanargmax(entre) + 1])


# ---------------------------------------------------------------- radar


def a_malla(datos, t_origen, crs_origen, malla):
    """Lleva una máscara de la grilla común a otra malla por vecino más cercano."""
    transform, forma, crs = malla
    destino = np.zeros(forma, "uint8")
    reproject(
        datos.astype("uint8"), destino, src_transform=t_origen, src_crs=crs_origen,
        dst_transform=transform, dst_crs=crs, resampling=Resampling.nearest,
    )
    return destino == 1


def referencias(malla):
    """(agua segura, tierra segura, donde el radar no ve) sobre la malla.

    Agua segura: lo que la imagen de bajante muestra como agua, lejos de la orilla. Tierra
    segura: suelo abierto que está más alto de lo que el río alcanzó nunca. Con esas dos
    muestras se fija el umbral de cada escena sin mirar ninguna imagen óptica de ese día.
    """
    comun = grilla.grilla()
    with rasterio.open(BAJANTE) as ds:
        bajante = ds.read(1)
    with rasterio.open(COBERTURA) as ds:
        cobertura = ds.read(1)
    dem = grilla.leer_dem()
    agua = erosionar(bajante == 1, 2)
    tierra = (bajante == 0) & (dem > grilla.CERO_HIDROMETRO + ALTO_SEGURO_M) & np.isin(cobertura, SUELO_ABIERTO)
    no_ve = np.isin(cobertura, RADAR_NO_VE)
    if malla[1] == comun[1] and malla[0] == comun[0]:
        return agua, tierra, no_ve
    return tuple(a_malla(m, comun[0], comun[2], malla) for m in (agua, tierra, no_ve))


def umbral_radar(db, agua, tierra):
    """(umbral en dB, acierto medio) que mejor separa el agua segura de la tierra segura."""
    a, t = np.sort(db[agua]), np.sort(db[tierra])
    if min(a.size, t.size) < MIN_REFERENCIA:
        raise RuntimeError(f"referencia insuficiente para fijar el umbral: {a.size} px de agua, {t.size} de tierra")
    acierto = (np.searchsorted(a, UMBRALES_DB) / a.size + 1 - np.searchsorted(t, UMBRALES_DB) / t.size) / 2
    mejor = int(np.argmax(acierto))
    return float(UMBRALES_DB[mejor]), float(acierto[mejor])


def mascara_radar(items, malla, nativo=False):
    """(máscara, escenas usadas, umbral en dB, acierto sobre las referencias) de una pasada Sentinel-1."""
    potencia = np.zeros(malla[1], "float32")
    usadas = []
    for item in items:
        falta = potencia <= 0
        if not falta.any():
            break
        vh = leer(item.assets["vh"].href, malla, Resampling.bilinear if nativo else Resampling.average, nodata=SIN_DATO_RTC)
        if vh is None:
            continue
        poner = falta & (vh > 0)
        if poner.any():
            potencia[poner] = vh[poner]
            usadas.append(item.id)
    valido = potencia > 0
    if nativo:
        # Promedio de la ventana contando solo los píxeles con dato.
        peso = ndimage.uniform_filter(valido.astype("float32"), VENTANA_RADAR)
        potencia = np.divide(ndimage.uniform_filter(potencia, VENTANA_RADAR), peso, out=np.zeros_like(potencia), where=peso > 0)
    db = np.full(malla[1], np.nan, "float32")
    db[valido] = 10 * np.log10(potencia[valido])
    agua_ref, tierra_ref, no_ve = referencias(malla)
    umbral, acierto = umbral_radar(db, agua_ref & valido, tierra_ref & valido)
    pixel_m2 = abs(malla[0].a * malla[0].e) if nativo else PIXEL_COMUN_M2
    agua = sin_manchas(valido & (db < umbral), math.ceil(MANCHA_MINIMA_M2 / pixel_m2))
    mascara = np.where(valido & ~no_ve, agua, 255).astype("uint8")
    return mascara, usadas, umbral, acierto


# ---------------------------------------------------------------- salidas


def escribir_tif(ruta, mascara, malla, etiquetas):
    transform, forma, crs = malla
    with rasterio.open(
        ruta, "w", driver="GTiff", height=forma[0], width=forma[1], count=1, dtype="uint8",
        crs=crs, transform=transform, nodata=255, compress="deflate",
    ) as ds:
        ds.write(mascara, 1)
        ds.update_tags(**etiquetas)


def escribir_png(ruta, mascara):
    img = Image.fromarray(mascara, "P")
    paleta = [255] * 768
    for valor, color in PALETA.items():
        paleta[valor * 3 : valor * 3 + 3] = color
    img.putpalette(paleta)
    img.save(ruta)


def tif_10m(fecha, sensor):
    return AGUA / f"{fecha}_{sensor}_10m.tif"


def tif_seco(fecha, sensor):
    return AGUA / f"{fecha}_{sensor}_seco.tif"


def malla_utm(paso=10):
    """Malla en UTM 21 S que cubre el BBOX de la grilla, con píxeles de `paso` metros alineados a sus múltiplos.

    Con 10 m es la misma cuadrícula de las escenas Sentinel-2 y Sentinel-1 RTC de Asunción.
    """
    oeste, sur, este, norte = transform_bounds("EPSG:4326", CRS_10M, *grilla.BBOX, densify_pts=21)
    x0, y1 = math.floor(oeste / paso) * paso, math.ceil(norte / paso) * paso
    forma = (math.ceil((y1 - sur) / paso), math.ceil((este - x0) / paso))
    return rasterio.Affine(paso, 0, x0, 0, -paso, y1), forma, rasterio.crs.CRS.from_string(CRS_10M)


def escenas(catalogo, fecha, coleccion, sensor):
    """Escenas de ese sensor que tocan la grilla en esa fecha, en orden fijo."""
    items = [
        i for i in catalogo.search(collections=[coleccion], bbox=grilla.BBOX, datetime=fecha).items()
        if sensor == "s1" or INSTRUMENTO[sensor] in i.properties["instruments"]
    ]
    if not items:
        raise RuntimeError(f"sin escenas {coleccion}/{sensor} para {fecha}")
    return sorted(items, key=lambda i: i.id)


def mascara_de(items, sensor, malla, nativo=False):
    """(máscara, suelo seco seguro o None, etiquetas del ráster, texto para el registro) de una fecha, con la regla de su sensor."""
    seco = None
    if sensor == "s1":
        mascara, usadas, umbral, acierto = mascara_radar(items, malla, nativo)
        etiquetas = {"UMBRAL": f"{umbral:.1f}", "UMBRAL_OTSU": "nan", "ACIERTO_REFERENCIA": f"{acierto:.3f}"}
        nota = f"umbral {umbral:.1f} dB, separa agua y tierra seguras en {acierto:.1%}"
    else:
        mascara, indice, seco, usadas, negativos = componer(items, sensor, malla, nativo)
        etiquetas = {"UMBRAL": UMBRAL, "UMBRAL_OTSU": f"{otsu(indice[mascara != 255]):.3f}"}
        nota = f"píxeles válidos con reflectancia negativa: {negativos}"
    return mascara, seco, etiquetas | {"ESCENAS": ";".join(usadas)}, f"{len(usadas)} de {len(items)} escenas, {nota}"


def procesar(catalogo, fecha, coleccion, sensor, malla, tif, png):
    items = escenas(catalogo, fecha, coleccion, sensor)
    comunes = {"FECHA": fecha, "SENSOR": sensor, "INDICE": INDICE[sensor]}
    mascara, seco, etiquetas, nota = mascara_de(items, sensor, malla)
    escribir_tif(tif, mascara, malla, comunes | etiquetas)
    if sensor in CON_SWIR:
        escribir_tif(tif_seco(fecha, sensor), np.where(mascara == 255, 255, seco).astype("uint8"), malla,
                     comunes | {"CONTENIDO": f"1 = suelo seco seguro: índice < {SECO_INDICE} y infrarrojo de onda corta >= {SECO_SWIR}"})
    if sensor in DIEZ_METROS:
        m10 = malla_utm()
        mascara10, _, etiquetas10, _ = mascara_de(items, sensor, m10, nativo=True)
        escribir_tif(tif_10m(fecha, sensor), mascara10, m10, comunes | etiquetas10)
    escribir_png(png, mascara)
    print(f"{fecha} {sensor}: {nota}, válido {(mascara != 255).mean():.1%}, agua {(mascara == 1).mean():.1%}")


def resumen(nivel):
    """Reescribe resumen.csv a partir de los rásters que existen (porcentajes sobre toda la grilla)."""
    with open(RESUMEN, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["fecha", "sensor", "escenas", "nivel_m", "pct_valido", "pct_agua", "umbral", "umbral_otsu"])
        for fecha, _, sensor in FECHAS:
            tif = AGUA / f"{fecha}_{sensor}.tif"
            if not tif.exists():
                continue
            with rasterio.open(tif) as ds:
                m, e = ds.read(1), ds.tags()
            u = e["UMBRAL_OTSU"]
            fila = [
                fecha, sensor, e.get("ESCENAS", ""), nivel.get(fecha, ""),
                f"{(m != 255).mean() * 100:.2f}", f"{(m == 1).mean() * 100:.2f}", e["UMBRAL"], "" if u == "nan" else u,
            ]
            w.writerow(fila)
            print(",".join(fila))


def main():
    VISTA.mkdir(parents=True, exist_ok=True)
    malla = grilla.grilla()
    catalogo = None
    fallas = []
    with rasterio.Env(
        GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES",
        GDAL_HTTP_MULTIPLEX="YES", GDAL_HTTP_MAX_RETRY=4, GDAL_HTTP_RETRY_DELAY=2,
    ):
        for fecha, coleccion, sensor in FECHAS:
            tif = AGUA / f"{fecha}_{sensor}.tif"
            png = VISTA / f"{fecha}_{sensor}.png"
            if (tif.exists() and png.exists() and (sensor not in DIEZ_METROS or tif_10m(fecha, sensor).exists())
                    and (sensor not in CON_SWIR or tif_seco(fecha, sensor).exists())):
                print(f"{fecha} {sensor}: ya estaba")
                continue
            if catalogo is None:
                catalogo = pystac_client.Client.open(STAC, modifier=planetary_computer.sign_inplace)
            try:
                procesar(catalogo, fecha, coleccion, sensor, malla, tif, png)
            except Exception as e:  # una fecha caída no debe frenar las demás; se informa al final
                fallas.append(fecha)
                print(f"{fecha} {sensor}: FALLÓ: {type(e).__name__}: {e}")
    print("\nNiveles del hidrómetro (DMH)")
    nivel = niveles([f for f, _, _ in FECHAS])
    niveles_diarios()
    niveles_diarios(DIARIOS_VILLETA, DMH_VILLETA)
    sin_nivel = [f for f, _, _ in FECHAS if not nivel.get(f)]
    print(f"\n{RESUMEN.relative_to(grilla.RAIZ)}")
    resumen(nivel)
    if sin_nivel:
        print(f"\nSin lectura del hidrómetro: {', '.join(sin_nivel)}")
    if fallas:
        sys.exit(f"\nFechas sin ráster: {', '.join(fallas)}")


if __name__ == "__main__":
    main()
