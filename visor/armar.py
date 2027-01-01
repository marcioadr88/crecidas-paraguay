# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "rasterio", "pillow", "scipy", "scikit-image"]
# ///
"""Arma los datos del visor web a partir de `datos/`. No baja nada.

El visor es un simulador: el usuario elige un nivel del río y la página pinta hasta dónde
llegaría el agua. Para eso este paso deja escrito:

- visor/datos/simulacion-<huella>.webp
                                  un campo continuo en dos canales, sobre una malla Web Mercator
                                  de ~16 m. Rojo: lectura del hidrómetro con la que el modelo
                                  ajustado moja cada punto. Verde: la lectura más baja a menos de
                                  una cuadra, que es el margen de error.
                                  Valor de 0 a 255 = (lectura - 1,50 m) / 0,05 m.
                                  WebP sin pérdida: los mismos píxeles que un PNG, con un 30 % menos
                                  de bytes.
                                  La huella sale de los píxeles: si la simulación cambia, cambia el
                                  nombre, y el navegador puede guardar el archivo para siempre.
                                  Son cinco archivos: el de Asunción y cuatro para las ciudades vecinas
                                  (ver vecinas.py). La página baja cada uno cuando el mapa se acerca a él.
- visor/datos/fotos/<id>.webp     la foto de satélite de cada crecida, en color, en los mismos pedazos.
- visor/datos/ayuda.json         dónde donar, dónde retirar comida, albergues y salud (seguimiento/ayuda.py)
- visor/datos/sin-simular.geojson los rellenos nuevos, donde el modelo de terreno no sirve.
- visor/datos/lugares.geojson     lugares donde la prensa informó o fotografió agua, con cita, fuente y
                                  el enlace a la foto en el sitio del medio. Las fotos no se copian.
- visor/datos/capas.json          marcas de la regla, el último dato del río y cuándo se lo consultó, fotos,
                                  fuentes, cifras de la prueba, esquinas y el nombre del archivo de la simulación.

Antes hay que correr `validacion/agua_satelite.py`, `validacion/medir.py` y `visor/bajar_fotos.py`.
"""
import csv
import hashlib
import json
import math
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse

import numpy as np
import rasterio
from PIL import Image
from rasterio.warp import Resampling, reproject, transform, transform_bounds
from scipy import ndimage
from skimage.morphology import disk

RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ / "validacion"), str(RAIZ / "seguimiento")]
import ayuda  # noqa: E402
import grilla  # noqa: E402
import vecinas  # noqa: E402
from fotos import FOTOS, SENSOR  # noqa: E402

DATOS = grilla.DATOS
SALIDA = Path(__file__).resolve().parent / "datos"
ANCHO = 1400  # píxeles de la malla de la simulación; ~16 m de terreno cada uno. El modelo tiene píxeles de 30 m.
ANCHO_FOTO = {10: 2000, 30: 1100, 60: 700}  # ancho de cada foto según el píxel de su satélite
VARIANTE = "FABDEM + Costanera, ajustado con fotos de satélite y lugares informados"  # la de datos/modelo_lectura.tif
CUADRA_M = 100.0
LECTURA_DESDE = 1.5  # metros del hidrómetro que corresponden al valor 0 de la imagen
LECTURA_PASO = 0.05
REGLA = {"min": 1.5, "max": 12.0, "paso": 0.05}  # desde un río bajo hasta 3 m más que el récord
CRECIDA_ACTUAL = "2026"
TOLERANCIA_LUGAR_M = 0.1  # un lugar informado con 9,01 m se muestra con la regla en 8,96 m
REALCE = (0.5, 99.5)  # percentiles que se llevan a negro y a blanco en cada foto, iguales para los tres colores
CALIDAD_WEBP = 80
PARAGUAY = timezone(timedelta(hours=-3))  # la misma hora todo el año desde octubre de 2024

DMH = "https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php?code=2000086218"
# El pronóstico de la DMH (7,72 m para el 28-12, boletín del 14-12) se sacó el 17-12-2026 a pedido del usuario: "no me aporta mucho".
REFERENCIAS = [
    {"nivel": 8.20, "corto": "Proyección municipal", "nombre": "Proyección de la Municipalidad para fin de diciembre de 2026",
     "fuente": "https://www.asuncion.gov.py/dggrrd/rio-paraguay-sigue-en-ascenso-y-podria-alcanzar-los-820-metros-a-finales-de-diciembre-en-asuncion"},
]
RECORD = {"nivel": 9.01, "fecha": "1983-05-29", "fuente": DMH}  # el de antes de esta crecida
ALERTAS = {
    "fuente": "https://emergencia.asuncion.gov.py/", "quien": "Portal Municipal de Emergencia",
    "niveles": [{"desde": 4.5, "clase": "amarilla", "nombre": "Alerta amarilla"}, {"desde": 5.5, "clase": "roja", "nombre": "Alerta roja"}],
}
MEDIOS = {
    "abc.com.py": "ABC Color", "ultimahora.com": "Última Hora", "snt.com.py": "SNT", "hoy.com.py": "Hoy",
    "monumental.com.py": "Monumental", "adndigital.com.py": "ADN Digital", "elpais.com": "El País",
    "biobiochile.cl": "BioBioChile", "rdn.com.py": "RDN", "mspbs.gov.py": "Ministerio de Salud Pública",
    "elparametro.com": "El Parámetro", "efe.com": "EFE", "asuncion.gov.py": "Municipalidad de Asunción", "megacadena.com.py": "Megacadena", "telefuturo.com.py": "Telefuturo",
    "lanacion.com.py": "La Nación",
}


def malla_web(ancho=ANCHO):
    """Malla Web Mercator que cubre el BBOX con `ancho` píxeles cuadrados de lado."""
    x0, y0, x1, y1 = transform_bounds("EPSG:4326", "EPSG:3857", *grilla.BBOX)
    paso = (x1 - x0) / ancho
    alto = round((y1 - y0) / paso)
    return rasterio.Affine(paso, 0, x0, 0, -paso, y1), (alto, ancho), "EPSG:3857"


def esquinas(malla):
    """Esquinas [lon, lat] de la malla en el orden que pide MapLibre: NO, NE, SE, SO."""
    t, (alto, ancho), crs = malla
    xs = [t.c, t.c + ancho * t.a, t.c + ancho * t.a, t.c]
    ys = [t.f, t.f, t.f + alto * t.e, t.f + alto * t.e]
    lon, lat = transform(crs, "EPSG:4326", xs, ys)
    return [[round(a, 6), round(b, 6)] for a, b in zip(lon, lat)]


def a_web(ruta, malla, dtype, relleno, remuestreo=Resampling.nearest, recorte=None, banda=1):
    """Una banda de un ráster de `datos/` llevada a la malla web; `relleno` donde no hay fuente.

    Solo se declara un valor sin dato de destino si la fuente tiene el suyo: si no, GDAL cambia
    los píxeles válidos que valen lo mismo que ese valor (un 0 pasa a ser 1).
    """
    t, forma, crs = malla
    destino = np.full(forma, relleno, dtype)
    with rasterio.open(ruta) as ds:
        fuente = ds.read(banda)
        if recorte:
            fuente = np.clip(fuente, *recorte)
        reproject(
            fuente, destino, src_transform=ds.transform, src_crs=ds.crs, dst_transform=t, dst_crs=crs, resampling=remuestreo,
            src_nodata=ds.nodata, dst_nodata=None if ds.nodata is None else relleno, init_dest_nodata=False,
        )
    return destino


def codificar(lectura):
    return np.clip(np.rint((lectura - LECTURA_DESDE) / LECTURA_PASO), 0, 255).astype("uint8")


def guardar_simulacion(lectura, margen):
    """Escribe un pedazo de la simulación y devuelve el nombre del archivo."""
    rgb = np.dstack([codificar(lectura), codificar(margen), np.zeros(lectura.shape, "uint8")])
    # El nombre lleva una huella de los píxeles. El visor guarda este archivo sin volver a preguntar por él:
    # tiene que cambiar de nombre cada vez que cambia lo que dice, y solo entonces.
    archivo = f"simulacion-{hashlib.sha256(rgb.tobytes()).hexdigest()[:10]}.webp"
    # WebP sin pérdida pesa un 30 % menos que el PNG (pedido 25). Es un dato y no una foto: cada valor tiene que
    # llegar exacto, y se comprueba leyéndolo de vuelta. `exact` impide que el compresor toque valores que cree ocultos.
    Image.fromarray(rgb, "RGB").save(SALIDA / archivo, lossless=True, quality=100, method=6, exact=True)
    with Image.open(SALIDA / archivo) as escrita:
        if not np.array_equal(np.asarray(escrita.convert("RGB")), rgb):
            raise RuntimeError(f"{archivo} no guardó los mismos valores que se calcularon")
    return archivo


def simulacion(malla, pixel_m):
    """Calcula la lectura que moja cada punto y la más baja a menos de una cuadra, y las escribe por pedazos.
    Devuelve el radio de ajuste del modelo, los pedazos, el borde de todos juntos y las cifras de las vecinas."""
    with rasterio.open(DATOS / "modelo_lectura.tif") as ds:
        etiquetas = ds.tags()
    if etiquetas["VARIANTE"] != VARIANTE:
        raise RuntimeError(f"modelo_lectura.tif es de otra variante: {etiquetas['VARIANTE']}")
    tope = LECTURA_DESDE + 256 * LECTURA_PASO
    # Se interpola entre los píxeles de 30 m del modelo: por eso el borde del agua sale liso.
    lectura = a_web(DATOS / "modelo_lectura.tif", malla, "float32", tope, Resampling.bilinear, (LECTURA_DESDE - 1, tope))
    # La Costanera mide un píxel de ancho en el modelo y al interpolar se afina: se le repone la cresta.
    costanera = a_web(DATOS / "costanera.tif", malla, "float32", 0.0, Resampling.bilinear) >= 0.5
    lectura = np.where(costanera, np.maximum(lectura, grilla.CRESTA_COSTANERA), lectura)
    # Los pedazos se calculan sobre una sola malla: el margen de error pasa de uno a otro sin cortarse.
    grande, pedazos = vecinas.cuadricula(malla)
    # Cada modelo vale `tope` fuera de su zona. El del norte y el del lago se pisan en 3 km, donde valen lo mismo
    toda = np.minimum.reduce([a_web(carpeta / "lectura.tif", grande, "float32", tope, Resampling.bilinear, (LECTURA_DESDE - 1, tope)) for carpeta in vecinas.DATOS.values()])
    _, filas, columnas = pedazos[0]
    # Donde se pisan vale la de Asunción. Su ráster termina medio píxel antes que la malla: en esa última fila vale la de la vecina, o quedaría una raya seca
    llega = a_web(DATOS / "modelo_lectura.tif", malla, "float32", -1.0, Resampling.bilinear, (0, tope)) >= 0
    toda[filas, columnas] = np.where(llega, lectura, np.minimum(lectura, toda[filas, columnas]))
    toda = vecinas.sin_rellenos(toda, grande)
    margen = ndimage.minimum_filter(toda, footprint=disk(round(CUADRA_M / pixel_m)))
    escritos = []
    for nombre, filas, columnas in pedazos:
        suya = vecinas.recorte(grande, filas, columnas)
        escritos.append({"nombre": nombre, "esquinas": esquinas(suya), "simulacion": guardar_simulacion(toda[filas, columnas], margen[filas, columnas]),
                         "tamanio": [suya[1][1], suya[1][0]], "malla": suya})
    return float(etiquetas["RADIO_AJUSTE_M"]), escritos, vecinas.contorno([p["esquinas"] for p in escritos]), {zona: vecinas.prueba(zona, toda, grande) for zona in vecinas.DATOS}


def foto_en(ident, malla):
    return np.dstack([a_web(DATOS / "fotos" / f"{ident}.tif", malla, "uint8", 0, Resampling.bilinear, banda=b) for b in (1, 2, 3)])


def imagen_de_foto(ident, pixel_satelite, pedazos=()):
    """Escribe la foto en color como WebP y devuelve sus esquinas. Se le estira el contraste, igual en los tres colores.
    `pedazos`: los que van aparte, con el mismo contraste para que no se note dónde se tocan."""
    malla = malla_web(ANCHO_FOTO[pixel_satelite])
    rgb = foto_en(ident, malla)
    negro, blanco = np.percentile(rgb[rgb.max(axis=2) > 0], REALCE)

    def escribir(rgb, nombre):
        realzada = np.rint(np.clip((rgb.astype("float32") - negro) / (blanco - negro), 0, 1) * 255).astype("uint8")
        vacio = rgb.max(axis=2) == 0
        if vacio.mean() > 0.01:   # donde la pasada no llega, que se vea el mapa y no una franja negra
            realzada = np.dstack([realzada, np.where(vacio, 0, 255).astype("uint8")])
        Image.fromarray(realzada).save(SALIDA / "fotos" / f"{ident}{nombre}.webp", quality=CALIDAD_WEBP, method=6)

    escribir(rgb, "")
    for p in pedazos:
        t, (alto, ancho), crs = p["malla"]
        escala = malla[0].a / t.a   # del píxel de la simulación al de la foto
        forma = (round(alto / escala), round(ancho / escala))
        escribir(foto_en(ident, (rasterio.Affine(t.a * ancho / forma[1], 0, t.c, 0, t.e * alto / forma[0], t.f), forma, crs)), p["nombre"])
    return esquinas(malla)


def leer_csv(ruta):
    with open(ruta, newline="") as fh:
        return list(csv.DictReader(fh))


def medio(enlace):
    """Nombre del medio o del organismo que publicó ese enlace."""
    return MEDIOS[urlparse(enlace).netloc.removeprefix("www.")]


def crecida_de(fecha):
    """Crecida a la que pertenece una fecha. La de 2015-16 cruza el año, y esta también: lo de 2027 es de la de 2026."""
    anio = fecha[:4]
    return {"2015": "2015-16", "2016": "2015-16", "2027": CRECIDA_ACTUAL}.get(anio, anio)


def lugares(informes, fotos_prensa):
    """Lugares donde la prensa informó o fotografió agua, como GeoJSON. Primero los informes, encima las fotos."""
    def punto(p, **propias):
        return {
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [float(p["lon"]), float(p["lat"])]},
            "properties": {"lugar": p["lugar"], "fecha": p["fecha"], "nivel": float(p["nivel_m"]),
                           "crecida": crecida_de(p["fecha"]), **{k: v for k, v in propias.items() if v not in ("", False)}},
        }

    de_informes = [punto(p, cita=p["cita"], fuente=p["fuente_url"], medio=medio(p["fuente_url"]))
                   for p in informes if p["estado"] == "mojado"]
    de_fotos = [punto(p, cita=p["pie"], fuente=p["nota_url"], medio=p["medio"], imagen=p["imagen_url"], credito=p["credito"],
                      fecha_aprox=p["fecha_aprox"] == "si")
                for p in fotos_prensa if p["estado"] == "mojado"]
    return {"type": "FeatureCollection", "features": de_informes + de_fotos}


def lugares_vecinos():
    """Los de las ciudades vecinas, con la misma forma. No entran en las pruebas de Asunción."""
    return [{"type": "Feature", "geometry": {"type": "Point", "coordinates": [p["lon"], p["lat"]]},
             "properties": {"crecida": crecida_de(p["fecha"])} | {k: p[k] for k in ("lugar", "fecha", "nivel", "cita", "fuente", "medio", "imagen", "credito", "foto_de_ese_dia") if p.get(k)}}
            for p in vecinas.lugares()]


def prueba(informes):
    """Cifras de las pruebas de `validacion/medir.py` que el visor muestra junto al aviso de precisión."""
    filas = leer_csv(DATOS / "validacion_ajuste.csv")
    fotos = leer_csv(DATOS / "validacion_fotos.csv")
    cuenta = lambda campo: sum(f[campo] == "True" for f in filas)  # noqa: E731
    mediana = lambda campo: round(float(np.median([float(f[campo]) for f in fotos if f[campo]])))  # noqa: E731
    prensa = leer_csv(DATOS / "validacion_fotos_prensa.csv")
    lejos = [f for f in prensa if f["lejos_de_los_informes"] == "True"]
    return {
        "fotos_prensa": len(prensa),
        "fotos_prensa_a_una_cuadra": sum(f["ajustado|acierta_a_una_cuadra"] == "True" for f in prensa),
        "fotos_prensa_lejos": len(lejos),
        "fotos_prensa_lejos_a_una_cuadra": sum(f["ajustado|acierta_a_una_cuadra"] == "True" for f in lejos),
        "informes": len(filas),
        "informes_desde": min(float(p["nivel_m"]) for p in informes),
        "modelo_a_una_cuadra": cuenta("modelo|acierta_a_una_cuadra"),
        "a_una_cuadra": cuenta("dejandolo_afuera|acierta_a_una_cuadra"),
        "en_el_punto": cuenta("dejandolo_afuera|acierta_en_el_punto"),
        "fotos": len(fotos),
        "fotos_desde": min(f["fecha"] for f in fotos)[:4],
        "pct_agua_vista": mediana("dejandola_afuera|pct_del_agua_vista_que_moja"),
        "pct_suelo_seco": mediana("dejandola_afuera|pct_del_suelo_seco_que_deja_seco"),
        "pct_suelo_seco_modelo": mediana("sin_ajustar|pct_del_suelo_seco_que_deja_seco"),
    }


def subida(diarios, dias=60) -> list[list]:
    """El nivel de cada día desde que empezó esta subida: desde el más bajo de los `dias` anteriores al último dato
    (el último, si hay empate) hasta el último dato. La página la muestra en "Cómo subió". Con menos de dos días, nada."""
    con_dato = [(f["fecha"], float(f["nivel_m"])) for f in diarios if f["nivel_m"]]
    if not con_dato:
        return []
    # Días de calendario, no filas: si a la DMH le falta un día, la ventana no se estira.
    desde = (date.fromisoformat(con_dato[-1][0]) - timedelta(days=dias)).isoformat()
    ultimos = [d for d in con_dato if d[0] >= desde]
    inicio = max(range(len(ultimos)), key=lambda i: (-ultimos[i][1], i))
    serie = [list(d) for d in ultimos[inicio:]]
    return serie if len(serie) >= 2 else []


def record_de(diarios, anterior: dict, fuente: str) -> dict:
    """El récord que muestra la página: el de antes de esta crecida o, si el río ya lo pasó, el día más alto de la serie
    (el primero, si hay empate). Igualarlo no alcanza: vale el de antes."""
    alto = max((f for f in diarios if f["nivel_m"]), key=lambda f: float(f["nivel_m"]))
    if float(alto["nivel_m"]) <= anterior["nivel"]:
        return anterior
    return {"nivel": float(alto["nivel_m"]), "fecha": alto["fecha"], "fuente": fuente}


def main():
    malla = malla_web()
    t, forma, _ = malla
    lat_media = (grilla.BBOX[1] + grilla.BBOX[3]) / 2
    pixel_m = t.a * math.cos(math.radians(lat_media))
    diarios = leer_csv(DATOS / "niveles_diarios.csv")
    nivel = {f["fecha"]: float(f["nivel_m"]) for f in [*diarios, *leer_csv(DATOS / "niveles.csv")] if f["nivel_m"]}
    informes = leer_csv(DATOS / "puntos_control.csv")
    fotos_prensa = leer_csv(DATOS / "fotos_prensa.csv")

    shutil.rmtree(SALIDA, ignore_errors=True)  # todo lo que hay ahí lo genera este paso
    (SALIDA / "fotos").mkdir(parents=True)
    radio, pedazos, borde, prueba_de_las_vecinas = simulacion(malla, pixel_m)
    for p in pedazos:
        print(f"{p['simulacion']}: {p['tamanio'][0]} x {p['tamanio'][1]} px de {pixel_m:.1f} m, {(SALIDA / p['simulacion']).stat().st_size / 1e6:.2f} MB")
    principal, *otros = pedazos

    por_nivel = sorted(FOTOS, key=lambda f: nivel[f[0]])
    with ThreadPoolExecutor() as tanda:   # cada foto son cuatro archivos y comprimirlos es lo que más tarda
        lados = list(tanda.map(lambda f: imagen_de_foto(f"{f[0]}_{f[1]}", SENSOR[f[1]][2], otros), por_nivel))
    fotos = []
    for (fecha, sensor, crecida, nota, pico), lado in zip(por_nivel, lados):
        ident = f"{fecha}_{sensor}"
        satelite, operador, pixel, color = SENSOR[sensor]
        fotos.append({
            "id": ident, "fecha": fecha, "nivel": nivel[fecha], "satelite": satelite, "operador": operador, "pixel_m": pixel,
            "color": color, "crecida": crecida, "crecida_id": crecida_de(fecha), "nota": nota,
            "pico": pico and {"quien": pico[0], "enlace": pico[1]},
            "esquinas": lado,
        })
        print(f"{nivel[fecha]:5.2f} m  {ident:16} foto {(SALIDA / 'fotos' / f'{ident}.webp').stat().st_size / 1e3:5.0f} kB")

    # La foto más nueva es la "última foto satelital" que el visor pone al lado del dato de hoy.
    max(fotos, key=lambda f: f["fecha"])["ultima"] = True
    # La DMH da un nivel por día, sin hora. Lo que se muestra es cuándo se lo fue a buscar, en hora de Paraguay.
    consulta = datetime.fromisoformat((DATOS / "niveles_consulta.txt").read_text().strip()).astimezone(PARAGUAY)
    hoy, ayer = diarios[-1], diarios[-2]

    puntos = lugares(informes, fotos_prensa)
    puntos["features"] = lugares_vecinos() + puntos["features"]
    (SALIDA / "lugares.geojson").write_text(json.dumps(puntos, ensure_ascii=False))
    (SALIDA / "ayuda.json").write_text(json.dumps(ayuda.para_la_pagina(), ensure_ascii=False))
    (SALIDA / "sin-simular.geojson").write_text(json.dumps(vecinas.sin_simular(), ensure_ascii=False))
    capas = {
        **{k: principal[k] for k in ("esquinas", "simulacion", "tamanio")},
        "pedazos": [{k: p[k] for k in ("nombre", "esquinas", "simulacion", "tamanio")} for p in otros],
        "contorno": borde,
        "lectura": {"desde": LECTURA_DESDE, "paso": LECTURA_PASO},
        "regla": REGLA,
        "ultimo_dato": {
            "fecha": hoy["fecha"], "nivel": float(hoy["nivel_m"]), "fuente": DMH, "consultado": consulta.strftime("%Y-%m-%dT%H:%M"),
            "anterior": {"fecha": ayer["fecha"], "nivel": float(ayer["nivel_m"])},
        },
        "subida": subida(diarios),
        "villeta": vecinas.regla_de_villeta({hoy["fecha"], *(d[0] for d in subida(diarios)), *(f["fecha"] for f in fotos)}),
        "referencias": REFERENCIAS,
        "record": record_de(diarios, RECORD, DMH),
        "record_anterior": RECORD,  # con este compara el gráfico de la subida
        "alertas": ALERTAS,
        "crecida_actual": CRECIDA_ACTUAL,
        "fotos": fotos,
        "medios": sorted({medio(p["fuente_url"]) for p in informes} | {p["medio"] for p in fotos_prensa} | {p["medio"] for p in vecinas.lugares()}),
        "prueba": prueba(informes) | {"radio_m": radio, **prueba_de_las_vecinas},
        "tolerancia_lugar_m": TOLERANCIA_LUGAR_M,
    }
    (SALIDA / "capas.json").write_text(json.dumps(capas, ensure_ascii=False, indent=1))
    peso = sum(f.stat().st_size for f in SALIDA.rglob("*") if f.is_file())
    print(f"{len(fotos)} fotos, {peso / 1e6:.1f} MB en {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
