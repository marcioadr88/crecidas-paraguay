# /// script
# requires-python = ">=3.11"
# dependencies = ["rasterio", "numpy", "scipy", "scikit-image", "geopandas", "pyogrio", "matplotlib"]
# ///
"""Mide el error del modelo de inundación contra dos tipos de evidencia.

1. Lugares con nombre que la prensa dio por mojados o secos con un nivel conocido
   (`datos/puntos_control.csv`). Criterio fijado el 15-12-2026, antes de medir: el
   modelo pasa si acierta a una cuadra o menos (100 m) en 9 de cada 10 lugares.
2. Agua vista por satélite en fechas con nivel conocido (`datos/agua/`). El satélite no
   ve el agua entre casas ni bajo árboles: sirve para saber si el modelo se queda corto
   donde el agua se ve, no para saber si moja de más.

Además contrasta el radar con la imagen óptica más cercana (`datos/validacion_radar.csv`).

Al final ajusta el mejor modelo con todo lo observado y lo deja en `datos/modelo_lectura.tif`,
que es lo que dibuja el visor (`visor/armar.py`):

- Donde una foto desde 2014 muestra agua unida al río, el modelo no puede pedir más río que ese.
- En cada lugar informado por la prensa la lectura queda dentro de lo informado, y esa
  corrección se reparte a los alrededores y se apaga a cierta distancia.
- Después de cada corrección, un píxel se moja recién cuando tiene camino al río.

El ajuste usa los mismos lugares de la prueba 1, así que esa prueba ya no lo mide. Para medirlo
se saca un lugar por vez, se ajusta con los demás y se mira si acierta en el que quedó afuera
(`datos/validacion_ajuste.csv`).
"""
import csv
from datetime import date

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from rasterio.features import rasterize
from rasterio.warp import Resampling, reproject
from scipy import ndimage

from grilla import CERO_HIDROMETRO, CRESTA_COSTANERA, DATOS, FABDEM, GLO30, RAIZ, grilla, leer_dem
from modelo import (OCHO, PIXEL_M, TOLERANCIA_M, agua_conectada, borde_observado, campo_de_error, con_camino_al_rio,
                    cauce, cota_de_inundacion, resumen_error)

ZIP = f"zip://{DATOS}/municipalidad/MAPA-EN-CAPAS.zip!CARTOGRAFIA BASE/"
FIGURAS = RAIZ / "validacion" / "figuras"
CRITERIO_PCT = 90.0
DESFASE_MOJON = 0.79  # cota local menos altura EGM2008, estimada con el mojón RM #2
KM2 = PIXEL_M[0] * PIXEL_M[1] / 1e6
COBERTURAS = {"edificado": (50,), "arboles": (10,), "abierto": (20, 30, 40, 60)}
MIN_PUNTOS = 100
# Base del visor. Fuera de lo edificado se suma el desfase del mojón: las fotos de satélite muestran
# que ahí el modelo moja con 1 a 1,5 m menos de río que lo visto. Entre casas no se suma: con el
# desfase acierta menos informes de prensa (el DEM deja las manzanas más altas de lo que son).
MEJOR_VARIANTE = "FABDEM + Costanera, con desfase fuera de lo edificado"
AJUSTADA = "FABDEM + Costanera, ajustado con fotos de satélite y lugares informados"
FOTOS_ACTUALES = ("oli", "etm", "s2")  # sensores ópticos desde 2014: el terreno se parece al de hoy
DESDE = "2014"
RADIOS_AJUSTE_M = (150.0, 250.0, 400.0)  # se queda el más chico de los que mejor aciertan dejando afuera cada lugar
MARGEN_AJUSTE_M = 0.05  # cuánto pasa de la raya la lectura corregida
REGLA_MAX_M = 12.0  # lo que el modelo moja recién con más río que esto no entra en la prueba con fotos
DIAS_PREVIOS = 90  # una foto cuenta como "de subida" si el río estaba cerca de lo más alto de estos días…
MARGEN_SUBIDA_M = 0.40  # …a menos de esto del máximo
PARES_RADAR = [("2026-11-13", "2026-11-13"), ("2026-12-12", "2026-12-13")]  # (radar, óptico más cercano)
KM2_10M = 1e-4


def lecturas_conocidas():
    """{fecha: nivel} de todos los días con lectura ya bajada: los de las fotos usadas y los de las candidatas."""
    lecturas = {}
    for nombre in ("escenas_candidatas.csv", "niveles.csv"):
        with open(DATOS / nombre, newline="") as fh:
            lecturas |= {date.fromisoformat(f["fecha"]): float(f["nivel_m"]) for f in csv.DictReader(fh) if f["nivel_m"]}
    return lecturas


def leer_fechas(rio, zona):
    """Las fechas con agua observada. `subiendo` dice si el río estaba en lo más alto de los días anteriores.

    Cuando el río baja queda agua atrapada en los bajos: una foto de la bajada muestra más agua de
    la que hay con ese mismo nivel en una subida. Esas fotos sirven para saber qué estaba seco,
    no qué se moja.
    """
    lecturas = lecturas_conocidas()
    fechas = []
    with open(DATOS / "agua" / "resumen.csv", newline="") as fh:
        for fila in csv.DictReader(fh):
            ruta = DATOS / "agua" / f"{fila['fecha']}_{fila['sensor']}.tif"
            ruta_seco = ruta.with_name(f"{ruta.stem}_seco.tif")
            with rasterio.open(ruta) as ds:
                w = ds.read(1)
            seco = None
            if ruta_seco.exists():
                with rasterio.open(ruta_seco) as ds:
                    seco = ds.read(1) == 1
            agua, nodata = w == 1, w == 255
            conectada = agua_conectada(agua, nodata, rio)
            dia, nivel = date.fromisoformat(fila["fecha"]), float(fila["nivel_m"])
            previas = [n for d, n in lecturas.items() if 0 < (dia - d).days <= DIAS_PREVIOS]
            fechas.append({
                "fecha": fila["fecha"], "sensor": fila["sensor"], "nivel": nivel,
                "subiendo": not previas or nivel >= max(previas) - MARGEN_SUBIDA_M,
                "agua": agua, "nodata": nodata, "conectada": conectada, "seco": seco,
                "puntos": borde_observado(conectada, nodata, zona),
                "pct_valido_zona": 100 * (~nodata[zona]).mean(),
            })
    return sorted(fechas, key=lambda f: f["fecha"])


def evaluar(nivel_px, f, zona, permanente, cobertura):
    """Compara el agua del modelo con el agua vista en la fecha `f`, dentro de Asunción."""
    m = nivel_px <= f["nivel"]
    vista = f["conectada"] & zona & ~permanente
    solo_modelo = m & zona & ~f["agua"] & ~f["nodata"] & ~permanente
    r = {
        "fecha": f["fecha"], "sensor": f["sensor"], "nivel_m": f["nivel"],
        "agua_vista_km2": round(vista.sum() * KM2, 2),
        "pct_agua_vista_que_el_modelo_moja": round(100 * m[vista].mean(), 1),
        "solo_modelo_km2": round(solo_modelo.sum() * KM2, 2),
    }
    for nombre, clases in COBERTURAS.items():
        r[f"solo_modelo_{nombre}_km2"] = round((solo_modelo & np.isin(cobertura, clases)).sum() * KM2, 2)
    borde = resumen_error(campo_de_error(m)[f["puntos"]])
    r.update({f"borde_{k}": round(v, 1) if isinstance(v, float) else v for k, v in borde.items()})
    return r


def mapa(f, nivel_px, variante, cobertura, calles, barrios, transform):
    """Dónde coinciden y dónde no el agua vista y el agua del modelo."""
    m = nivel_px <= f["nivel"]
    visible = np.isin(cobertura, COBERTURAS["abierto"])
    cls = np.zeros(m.shape, "uint8")  # seco en los dos
    cls[m & f["agua"]] = 1
    cls[m & ~f["agua"] & ~visible] = 2
    cls[m & ~f["agua"] & visible] = 3
    cls[~m & f["conectada"]] = 4
    cls[f["nodata"]] = 5
    colores = ["#ffffff", "#3b7dd8", "#f6d6a8", "#f08a24", "#d62728", "#d9d9d9"]
    oeste, sur, este, norte = barrios.total_bounds
    izq, arriba = transform * (0, 0)
    der, abajo = transform * (m.shape[1], m.shape[0])
    fig, ax = plt.subplots(figsize=(11, 11), dpi=120)
    ax.imshow(cls, extent=[izq, der, abajo, arriba], cmap=ListedColormap(colores), vmin=0, vmax=5, interpolation="nearest")
    calles.plot(ax=ax, color="#555555", linewidth=0.15)
    barrios.boundary.plot(ax=ax, color="#222222", linewidth=0.5)
    ax.set_xlim(oeste - 0.01, este + 0.005)
    ax.set_ylim(sur - 0.005, norte + 0.01)
    ax.set_aspect(1 / np.cos(np.radians(25.29)))
    ax.set_axis_off()
    ax.set_title(f"{f['fecha']} · hidrómetro {f['nivel']:.2f} m · satélite {f['sensor'].upper()} · modelo: {variante}\n"
                 "Prueba de validación. No usar para decidir evacuaciones.", fontsize=11)
    ax.legend(handles=[
        Patch(fc=colores[1], label="Agua vista por el satélite y agua del modelo"),
        Patch(fc=colores[4], label="Agua vista que el modelo no marca (se queda corto)"),
        Patch(fc=colores[2], ec="#999999", label="Solo el modelo, entre casas o árboles: el satélite ahí no ve el agua"),
        Patch(fc=colores[3], label="Solo el modelo, en suelo abierto"),
        Patch(fc=colores[5], label="Nubes o sin dato"),
    ], loc="lower right", fontsize=9, framealpha=0.95)
    FIGURAS.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURAS / f"{f['fecha']}_{f['sensor']}.png", bbox_inches="tight")
    plt.close(fig)


def que_vio_el_satelite(p, fil, col, fechas):
    """Qué muestra en ese punto la imagen más cercana en la que el estado informado tiene que valer."""
    dia, nivel, mojado = date.fromisoformat(p["fecha"]), float(p["nivel_m"]), p["estado"] == "mojado"
    sirven = [f for f in fechas
              if f["sensor"] != "s1"  # el radar deja sin dato lo edificado, que es donde están casi todos los lugares
              and abs((date.fromisoformat(f["fecha"]) - dia).days) <= 30
              and (f["nivel"] >= nivel - 0.05 if mojado else f["nivel"] <= nivel + 0.05)]
    if not sirven:
        return "", ""
    f = min(sirven, key=lambda f: abs((date.fromisoformat(f["fecha"]) - dia).days))
    ventana = (slice(max(fil - 1, 0), fil + 2), slice(max(col - 1, 0), col + 2))
    if f["nodata"][fil, col]:
        visto = "nube"
    elif f["agua"][fil, col]:
        visto = "agua"
    else:
        visto = "agua al lado" if f["agua"][ventana].any() else "tierra"
    return f["fecha"], visto


def leer_puntos(transform, forma, ruta=DATOS / "puntos_control.csv"):
    """Filas de un CSV de lugares (por omisión `puntos_control.csv`) con su píxel de la grilla."""
    puntos = []
    with open(ruta, newline="") as fh:
        for p in csv.DictReader(fh):
            col, fil = ~transform * (float(p["lon"]), float(p["lat"]))
            fil, col = int(np.floor(fil)), int(np.floor(col))
            assert 0 <= fil < forma[0] and 0 <= col < forma[1], p["id"]
            puntos.append(p | {"fil": fil, "col": col, "nivel": float(p["nivel_m"]), "mojado": p["estado"] == "mojado"})
    return puntos


def acierto(nivel_px, p):
    """¿El modelo da el estado informado en el lugar `p`? En el punto y a una cuadra."""
    m = nivel_px <= p["nivel"]
    igual = m if p["mojado"] else ~m
    dist = ndimage.distance_transform_edt(~igual, sampling=PIXEL_M)[p["fil"], p["col"]]
    return {
        "lectura_que_lo_moja": round(float(nivel_px[p["fil"], p["col"]]), 1),
        "acierta_en_el_punto": bool(igual[p["fil"], p["col"]]),
        "distancia_m": round(float(dist)),
        "acierta_a_una_cuadra": bool(dist <= TOLERANCIA_M),
    }


def evaluar_puntos(variantes, fechas, puntos):
    """Lugares con nombre: ¿el modelo da el estado informado, en el punto y a una cuadra?"""
    filas = []
    for p in puntos:
        imagen, visto = que_vio_el_satelite(p, p["fil"], p["col"], fechas)
        fila = {"id": p["id"], "lugar": p["lugar"], "fecha": p["fecha"], "nivel_m": p["nivel"], "estado": p["estado"],
                "incertidumbre_m": p["incertidumbre_m"], "imagen_satelite": imagen, "satelite_vio": visto}
        for nombre, nivel_px in variantes.items():
            fila |= {f"{nombre}|{k}": v for k, v in acierto(nivel_px, p).items()}
        filas.append(fila)
    return filas


def agua_fina(f, comun):
    """Celdas de la grilla que toca el agua unida al río en la máscara de 10 m de esa fecha; None si no hay.

    La máscara de 30 m no ve los riachos de menos de un píxel de ancho. La de 10 m sí: se parte
    del agua unida al río a 30 m y se sigue por la de 10 m hasta donde llegue.
    """
    ruta = DATOS / "agua" / f"{f['fecha']}_{f['sensor']}_10m.tif"
    if not ruta.exists():
        return None
    transform, forma, crs = comun
    with rasterio.open(ruta) as ds:
        m, t_fina, crs_fina = ds.read(1), ds.transform, ds.crs
    semilla = np.zeros(m.shape, "uint8")
    reproject(f["conectada"].astype("uint8"), semilla, src_transform=transform, src_crs=crs,
              dst_transform=t_fina, dst_crs=crs_fina, resampling=Resampling.nearest)
    etiquetas, _ = ndimage.label((m == 1) | (m == 255), structure=OCHO)
    ids = np.unique(etiquetas[(semilla == 1) & (m == 1)])
    unida = (m == 1) & np.isin(etiquetas, ids[ids > 0])
    tocada = np.zeros(forma, "uint8")
    reproject(unida.astype("uint8"), tocada, src_transform=t_fina, src_crs=crs_fina,
              dst_transform=transform, dst_crs=crs, resampling=Resampling.max)
    return tocada == 1


def observado(f, comun, abierto):
    """(con agua, seco) que deja ver la foto `f` en la grilla.

    Con agua: el agua unida al río, afinada con la máscara de 10 m si la hay. Seco: suelo abierto
    y brillante en el infrarrojo, a más de un píxel del agua vista (ahí el píxel mezcla agua y
    tierra). Entre casas y bajo árboles la foto no dice nada: se ven techos y copas.
    """
    fina = agua_fina(f, comun)
    agua = f["conectada"] if fina is None else f["conectada"] | fina
    cerca = ndimage.binary_dilation(agua | f["agua"], structure=OCHO)
    return agua, f["seco"] & abierto & ~cerca


def limites_vistos(fotos):
    """(desde, hasta): entre qué lecturas tiene que mojarse cada píxel según las fotos, de la más vieja a la más nueva.

    Una foto de subida con agua baja `hasta`; una con suelo seco sube `desde`. Se deja un margen
    para que, con la regla en el nivel de la foto, lo visto quede del lado correcto. Si dos fotos
    se contradicen (seco con más río que otra con agua), manda la más nueva: el terreno pudo cambiar.
    """
    forma = fotos[0]["vista"].shape
    desde, hasta = np.full(forma, -np.inf, "float32"), np.full(forma, np.inf, "float32")
    for f in sorted(fotos, key=lambda f: f["fecha"]):
        agua, seca = f["vista"] & f["subiendo"], f["seca"]
        hasta[agua] = np.minimum(hasta[agua], f["nivel"] - MARGEN_AJUSTE_M)
        desde[agua & (desde > hasta)] = -np.inf
        desde[seca] = np.maximum(desde[seca], f["nivel"] + MARGEN_AJUSTE_M)
        hasta[seca & (hasta < desde)] = np.inf
    return desde, hasta


def probar_fotos(lectura, fotos, zona, permanente, rio, costanera):
    """Para cada foto: corrige con todas las demás y mira si la lectura coincide con lo que esa foto muestra.

    Dentro de Asunción, sin el agua permanente y solo donde el modelo llega a mojar con la regla en su tope.
    """
    donde = zona & ~permanente & (lectura <= REGLA_MAX_M)
    filas = []
    for f in fotos:
        desde, hasta = limites_vistos([g for g in fotos if g is not f])
        sin_ella = con_camino_al_rio(np.clip(lectura, desde, hasta), rio, costanera)
        agua, seca = f["vista"] & donde & f["subiendo"], f["seca"] & donde

        def pct(mascara, acierta):
            return round(100 * float(acierta[mascara].mean()), 1) if mascara.any() else ""

        filas.append({
            "fecha": f["fecha"], "sensor": f["sensor"], "nivel_m": f["nivel"], "rio": "subiendo" if f["subiendo"] else "bajando",
            "agua_vista_km2": round(agua.sum() * KM2, 2),
            "sin_ajustar|pct_del_agua_vista_que_moja": pct(agua, lectura <= f["nivel"]),
            "dejandola_afuera|pct_del_agua_vista_que_moja": pct(agua, sin_ella <= f["nivel"]),
            "suelo_seco_visto_km2": round(seca.sum() * KM2, 2),
            "sin_ajustar|pct_del_suelo_seco_que_deja_seco": pct(seca, lectura > f["nivel"]),
            "dejandola_afuera|pct_del_suelo_seco_que_deja_seco": pct(seca, sin_ella > f["nivel"]),
        })
    return filas


def agrupar_lugares(puntos):
    """Un lugar por píxel: entre qué lecturas tiene que mojarse según todos sus informes."""
    lugares = {}
    for p in puntos:
        g = lugares.setdefault((p["fil"], p["col"]), {"fil": p["fil"], "col": p["col"], "desde": -np.inf, "hasta": np.inf, "informes": []})
        if p["mojado"]:
            g["hasta"] = min(g["hasta"], p["nivel"] - MARGEN_AJUSTE_M)
        else:
            g["desde"] = max(g["desde"], p["nivel"] + MARGEN_AJUSTE_M)
        g["informes"].append(p)
    for g in lugares.values():
        if g["desde"] > g["hasta"]:
            raise ValueError(f"informes incompatibles en un mismo píxel: {[p['id'] for p in g['informes']]}")
    return list(lugares.values())


def ajustar(lectura, lugares, radio, costanera, rio):
    """Lectura corregida con los lugares informados.

    En cada lugar se mueve lo justo para quedar dentro de lo informado. Alrededor, la corrección
    es el promedio de las de los lugares vecinos, pesado por la inversa del cuadrado de la
    distancia, y se apaga a `radio` metros del lugar más cercano. La Costanera conserva su cresta, y
    cada píxel se moja recién cuando tiene camino al río (la Costanera no lo corta).
    """
    fil, col = np.indices(lectura.shape)
    suma, pesos = np.zeros(lectura.shape), np.zeros(lectura.shape)
    cerca = np.full(lectura.shape, np.inf)
    for g in lugares:
        aqui = float(lectura[g["fil"], g["col"]])
        d = np.hypot((fil - g["fil"]) * PIXEL_M[0], (col - g["col"]) * PIXEL_M[1])
        peso = 1.0 / np.maximum(d, 1.0) ** 2
        suma += peso * (min(max(aqui, g["desde"]), g["hasta"]) - aqui)
        pesos += peso
        cerca = np.minimum(cerca, d)
    apagado = np.clip(1.0 - (cerca / radio) ** 2, 0.0, None) ** 2
    corregida = lectura + suma / pesos * apagado
    return con_camino_al_rio(np.where(costanera, np.maximum(corregida, CRESTA_COSTANERA), corregida), rio, costanera)


def probar_dejando_afuera(cruda, lectura, lugares, radio, costanera, rio):
    """Para cada lugar: ajusta con todos los demás y mira si acierta en ese.

    `cruda` es el modelo sin corregir; `lectura`, corregido solo con las fotos de satélite.
    """
    filas = []
    for g in lugares:
        sin_el = ajustar(lectura, [otro for otro in lugares if otro is not g], radio, costanera, rio)
        for p in g["informes"]:
            filas.append({"id": p["id"], "lugar": p["lugar"], "fecha": p["fecha"], "nivel_m": p["nivel"], "estado": p["estado"],
                          "radio_m": radio, **{f"modelo|{k}": v for k, v in acierto(cruda, p).items()},
                          **{f"sin_ajustar|{k}": v for k, v in acierto(lectura, p).items()},
                          **{f"dejandolo_afuera|{k}": v for k, v in acierto(sin_el, p).items()}})
    return filas


def aciertos(filas, campo):
    return sum(f[campo] for f in filas)


def radar_contra_optico(nivel):
    """Agua del radar contra agua de la imagen óptica más cercana, a 10 m, donde los dos tienen dato."""
    filas = []
    for f_radar, f_optico in PARES_RADAR:
        with rasterio.open(DATOS / "agua" / f"{f_radar}_s1_10m.tif") as ds:
            r = ds.read(1)
        with rasterio.open(DATOS / "agua" / f"{f_optico}_s2_10m.tif") as ds:
            o = ds.read(1)
        comun = (r != 255) & (o != 255)
        radar, optico = (r == 1) & comun, (o == 1) & comun
        ambos = (radar & optico).sum()
        filas.append({
            "fecha_radar": f_radar, "nivel_radar_m": nivel[f_radar], "fecha_optico": f_optico, "nivel_optico_m": nivel[f_optico],
            "pct_del_area_que_ve_el_radar": round(100 * (r != 255).mean(), 1),
            "agua_optico_km2": round(optico.sum() * KM2_10M, 1), "agua_radar_km2": round(radar.sum() * KM2_10M, 1),
            "pct_del_agua_optica_que_encuentra_el_radar": round(100 * ambos / optico.sum(), 1),
            "pct_del_agua_radar_que_confirma_el_optico": round(100 * ambos / radar.sum(), 1),
            "agua_optica_donde_el_radar_no_ve_km2": round(((o == 1) & (r == 255)).sum() * KM2_10M, 1),
        })
    return filas


def escribir_raster(ruta, datos, transform, crs, **etiquetas):
    with rasterio.open(ruta, "w", driver="GTiff", height=datos.shape[0], width=datos.shape[1], count=1,
                       dtype=datos.dtype, crs=crs, transform=transform, compress="deflate") as ds:
        ds.write(datos, 1)
        ds.update_tags(**etiquetas)


def escribir(ruta, filas):
    with open(ruta, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)


def main():
    transform, forma, crs = grilla()
    dems = {"FABDEM": leer_dem(FABDEM), "GLO-30": leer_dem(GLO30)}
    niv0 = {k: cota_de_inundacion(v) - CERO_HIDROMETRO for k, v in dems.items()}  # lectura que moja cada píxel
    rio = cauce(dems["FABDEM"])
    barrios = gpd.read_file(ZIP + "BARRIOS_ASU.shp").to_crs(crs)
    calles = gpd.read_file(ZIP + "CALLES_VERS_30_01_2026.shp").to_crs(crs)
    zona = rasterize(((g, 1) for g in barrios.geometry), out_shape=forma, transform=transform, fill=0, dtype="uint8") == 1
    with rasterio.open(DATOS / "cobertura_worldcover_2021.tif") as ds:
        cobertura = ds.read(1)
    nombres = calles["nombre"].fillna("").str.upper()
    es_costanera = nombres.str.contains("COSTANERA") | (nombres == "AVENIDA JOSE ASUNCION FLORES")  # Sur y Norte
    costanera = rasterize(((g, 1) for g in calles.geometry[es_costanera]), out_shape=forma, transform=transform,
                          fill=0, all_touched=True, dtype="uint8") == 1
    # Parte edificada de cada píxel y sus vecinos: el desfase se apaga de a poco al entrar en las manzanas.
    edificado = ndimage.uniform_filter(np.isin(cobertura, COBERTURAS["edificado"]).astype("float32"), 3)
    con_desfase = niv0["FABDEM"] + DESFASE_MOJON * (1 - edificado)
    variantes = {
        "FABDEM": niv0["FABDEM"],
        f"FABDEM desfase {DESFASE_MOJON:+.2f}": niv0["FABDEM"] + DESFASE_MOJON,
        "FABDEM + Costanera": np.where(costanera, np.maximum(niv0["FABDEM"], CRESTA_COSTANERA), niv0["FABDEM"]),
        MEJOR_VARIANTE: np.where(costanera, np.maximum(con_desfase, CRESTA_COSTANERA), con_desfase),
        "GLO-30": niv0["GLO-30"],
    }
    # El desfase cambia píxeles sueltos: cada variante moja solo lo que tiene camino al río.
    variantes = {k: con_camino_al_rio(v, rio, costanera if "Costanera" in k else None) for k, v in variantes.items()}
    escribir_raster(DATOS / "zona_asuncion.tif", zona.astype("uint8"), transform, crs, CONTENIDO="1 = dentro de Asunción")
    escribir_raster(DATOS / "costanera.tif", costanera.astype("uint8"), transform, crs, CONTENIDO="1 = Costanera Norte o Sur")

    fechas = leer_fechas(rio, zona)
    baja = min(fechas, key=lambda f: f["nivel"])
    permanente = baja["conectada"] | rio
    utiles = [f for f in fechas if f is not baja and f["puntos"].sum() >= MIN_PUNTOS]
    print(f"Asunción: {zona.sum() * KM2:.1f} km2. Agua permanente: la vista el {baja['fecha']} con {baja['nivel']:.2f} m. "
          f"Costanera: {costanera.sum()} píxeles.")
    print("Fechas sin datos útiles:", [f["fecha"] for f in fechas if f not in utiles and f is not baja])

    filas = []
    for f in utiles:
        for nombre, nivel_px in variantes.items():
            filas.append({"variante": nombre, **evaluar(nivel_px, f, zona, permanente, cobertura)})
        mapa(f, variantes["FABDEM"], "FABDEM sin corregir", cobertura, calles, barrios, transform)
    escribir(DATOS / "validacion.csv", filas)
    print("\nSATÉLITE. Dentro de Asunción, sin el agua permanente:")
    print(f"{'fecha':10} {'sens':4} {'nivel':>5} {'variante':22} | {'agua vista km2':>14} {'% que el modelo moja':>20} |"
          f" {'solo modelo km2':>15} {'edif.':>6} {'árbol':>6} {'abier.':>6} | {'borde: % a 100 m':>16} {'% corto':>7} {'% de más':>8}")
    for r in filas:
        print(f"{r['fecha']:10} {r['sensor']:4} {r['nivel_m']:5.2f} {r['variante']:22} | {r['agua_vista_km2']:14.2f}"
              f" {r['pct_agua_vista_que_el_modelo_moja']:20.1f} | {r['solo_modelo_km2']:15.2f} {r['solo_modelo_edificado_km2']:6.2f}"
              f" {r['solo_modelo_arboles_km2']:6.2f} {r['solo_modelo_abierto_km2']:6.2f} | {r['borde_pct_dentro_100m']:16.1f}"
              f" {r['borde_pct_corto']:7.1f} {r['borde_pct_de_mas']:8.1f}")

    pares = radar_contra_optico({f["fecha"]: f["nivel"] for f in fechas})
    escribir(DATOS / "validacion_radar.csv", pares)
    print("\nRADAR contra la imagen óptica más cercana, donde el radar ve:")
    for r in pares:
        print(f"  radar {r['fecha_radar']} ({r['nivel_radar_m']:.2f} m) · óptico {r['fecha_optico']} ({r['nivel_optico_m']:.2f} m): "
              f"el radar ve {r['pct_del_area_que_ve_el_radar']:.0f} % del área, encuentra {r['pct_del_agua_optica_que_encuentra_el_radar']:.0f} % "
              f"del agua óptica y el óptico le confirma {r['pct_del_agua_radar_que_confirma_el_optico']:.0f} %. "
              f"Agua óptica donde el radar no ve: {r['agua_optica_donde_el_radar_no_ve_km2']:.1f} km2")

    informes = leer_puntos(transform, forma)
    puntos = evaluar_puntos(variantes, fechas, informes)
    escribir(DATOS / "validacion_puntos.csv", puntos)
    print(f"\nLUGARES CON NOMBRE: {len(puntos)}. Criterio: acertar a una cuadra en {CRITERIO_PCT:.0f} % o más.")
    print(f"{'variante':22} | {'a una cuadra':>20} | {'en el punto':>13} | mojados (cuadra/punto) | secos (cuadra/punto)")
    for nombre in variantes:
        def cuenta(grupo, campo):
            return sum(p[f"{nombre}|{campo}"] for p in grupo)
        moj = [p for p in puntos if p["estado"] == "mojado"]
        sec = [p for p in puntos if p["estado"] == "seco"]
        cuadra = cuenta(puntos, "acierta_a_una_cuadra")
        pct = 100 * cuadra / len(puntos)
        print(f"{nombre:22} | {cuadra:2d}/{len(puntos)} = {pct:4.1f} % {'PASA' if pct >= CRITERIO_PCT else 'NO PASA':7} |"
              f" {cuenta(puntos, 'acierta_en_el_punto'):2d}/{len(puntos)} = {100 * cuenta(puntos, 'acierta_en_el_punto') / len(puntos):4.1f} % |"
              f" {cuenta(moj, 'acierta_a_una_cuadra'):2d}/{len(moj)} · {cuenta(moj, 'acierta_en_el_punto'):2d}/{len(moj)}"
              f"         | {cuenta(sec, 'acierta_a_una_cuadra'):2d}/{len(sec)} · {cuenta(sec, 'acierta_en_el_punto'):2d}/{len(sec)}")
    print("\nPor crecida (FABDEM): a una cuadra · en el punto")
    for anio in sorted({p["fecha"][:4] for p in puntos}):
        g = [p for p in puntos if p["fecha"][:4] == anio]
        print(f"  {anio}: {sum(p['FABDEM|acierta_a_una_cuadra'] for p in g)}/{len(g)} · {sum(p['FABDEM|acierta_en_el_punto'] for p in g)}/{len(g)}")
    con_imagen = [p for p in puntos if p["estado"] == "mojado" and p["satelite_vio"] not in ("", "nube")]
    print(f"\n¿Ve el satélite el agua en los lugares que la prensa dio por mojados? {len(con_imagen)} lugares con imagen útil:",
          {v: sum(p["satelite_vio"] == v for p in con_imagen) for v in ("agua", "agua al lado", "tierra")})
    print("\nError de altura donde se puede acotar (FABDEM): lectura que moja el punto según el modelo, contra lo informado")
    for p in puntos:
        lectura = p["FABDEM|lectura_que_lo_moja"]
        if not p["FABDEM|acierta_en_el_punto"]:
            signo = "alto" if p["estado"] == "mojado" else "bajo"
            print(f"  {p['id']} {p['fecha']} {p['estado']:6} con {p['nivel_m']:.2f} m; modelo lo moja con {lectura:5.1f} m ->"
                  f" modelo {abs(lectura - p['nivel_m']):.1f} m o más demasiado {signo} · {p['lugar'][:60]}")

    # Modelo ajustado con todo lo observado: es el que dibuja el visor.
    cruda = variantes[MEJOR_VARIANTE]
    abierto = np.isin(cobertura, COBERTURAS["abierto"])
    fotos = [f for f in fechas if f["sensor"] in FOTOS_ACTUALES and f["fecha"] >= DESDE and f["seco"] is not None]
    for f in fotos:
        f["vista"], f["seca"] = observado(f, (transform, forma, crs), abierto)
    desde, hasta = limites_vistos(fotos)
    con_agua = con_camino_al_rio(np.clip(cruda, desde, hasta), rio, costanera)
    lugares = agrupar_lugares(informes)
    print(f"\nAJUSTE. {len(fotos)} fotos desde {DESDE} ({sum(f['subiendo'] for f in fotos)} con el río subiendo o en el pico), entre "
          f"{min(f['nivel'] for f in fotos):.2f} y {max(f['nivel'] for f in fotos):.2f} m. "
          f"En Asunción bajan la lectura en {((con_agua < cruda) & zona).sum() * KM2:.2f} km2 "
          f"(agua vista) y la suben en {((con_agua > cruda) & zona).sum() * KM2:.2f} km2 (suelo abierto visto seco).")
    print(f"Con la regla en 5,50 m, sin el agua permanente: el modelo moja {((cruda <= 5.5) & zona & ~permanente).sum() * KM2:.2f} km2 "
          f"de Asunción; corregido con las fotos, {((con_agua <= 5.5) & zona & ~permanente).sum() * KM2:.2f} km2.")
    pruebas_fotos = probar_fotos(cruda, fotos, zona, permanente, rio, costanera)
    escribir(DATOS / "validacion_fotos.csv", pruebas_fotos)

    def mediana(campo):
        return float(np.median([f[campo] for f in pruebas_fotos if f[campo] != ""]))

    print("Prueba dejando afuera cada foto (mediana de las fotos): "
          f"del agua vista, el modelo moja {mediana('sin_ajustar|pct_del_agua_vista_que_moja'):.0f} % y corregido "
          f"{mediana('dejandola_afuera|pct_del_agua_vista_que_moja'):.0f} %; del suelo abierto visto seco, el modelo deja seco "
          f"{mediana('sin_ajustar|pct_del_suelo_seco_que_deja_seco'):.0f} % y corregido "
          f"{mediana('dejandola_afuera|pct_del_suelo_seco_que_deja_seco'):.0f} %.")
    solo_fotos = [acierto(con_agua, p) for p in informes]
    print(f"Los {len(informes)} informes de prensa no entran en esa corrección. Solo con fotos acierta "
          f"{aciertos(solo_fotos, 'acierta_a_una_cuadra')}/{len(informes)} a una cuadra y "
          f"{aciertos(solo_fotos, 'acierta_en_el_punto')}/{len(informes)} en el punto.")
    print(f"Lugares informados: {len(lugares)} píxeles distintos con {len(informes)} informes.")
    print("Prueba dejando afuera cada lugar (a una cuadra · en el punto), según el radio del ajuste:")
    pruebas = {radio: probar_dejando_afuera(cruda, con_agua, lugares, radio, costanera, rio) for radio in RADIOS_AJUSTE_M}
    for radio, filas_r in pruebas.items():
        print(f"  {radio:4.0f} m: {aciertos(filas_r, 'dejandolo_afuera|acierta_a_una_cuadra')}/{len(filas_r)} · "
              f"{aciertos(filas_r, 'dejandolo_afuera|acierta_en_el_punto')}/{len(filas_r)}")
    # El criterio fijado de antemano es "a una cuadra"; a igual resultado, el radio más chico.
    radio = max(RADIOS_AJUSTE_M, key=lambda r: (aciertos(pruebas[r], "dejandolo_afuera|acierta_a_una_cuadra"), -r))
    prueba = pruebas[radio]
    escribir(DATOS / "validacion_ajuste.csv", prueba)
    ajustado = ajustar(con_agua, lugares, radio, costanera, rio)
    dentro = [acierto(ajustado, p) for p in informes]
    print(f"  solo con fotos: {aciertos(prueba, 'sin_ajustar|acierta_a_una_cuadra')}/{len(prueba)} · "
          f"{aciertos(prueba, 'sin_ajustar|acierta_en_el_punto')}/{len(prueba)}")
    print(f"Radio elegido: {radio:.0f} m. Con todos los lugares adentro (no es una prueba): "
          f"{aciertos(dentro, 'acierta_a_una_cuadra')}/{len(dentro)} · {aciertos(dentro, 'acierta_en_el_punto')}/{len(dentro)}")
    for f in prueba:
        if f["sin_ajustar|acierta_a_una_cuadra"] != f["dejandolo_afuera|acierta_a_una_cuadra"]:
            print(f"  {f['id']} {f['estado']:6} con {f['nivel_m']:.2f} m: a una cuadra pasa de "
                  f"{f['sin_ajustar|acierta_a_una_cuadra']} a {f['dejandolo_afuera|acierta_a_una_cuadra']} · {f['lugar'][:60]}")
    escribir_raster(DATOS / "modelo_lectura.tif", ajustado.astype("float32"), transform, crs, VARIANTE=AJUSTADA,
                    RADIO_AJUSTE_M=f"{radio:.0f}", CONTENIDO="lectura del hidrómetro (m) con la que el modelo moja cada píxel")

    # Fotos de prensa ubicadas: no entran en ninguna corrección, así que sirven de prueba aparte.
    fotos_prensa = leer_puntos(transform, forma, DATOS / "fotos_prensa.csv")
    def lejos(p):
        """¿Está a más del radio del ajuste de todos los lugares informados? Ahí el ajuste no llega."""
        return min(np.hypot((p["fil"] - q["fil"]) * PIXEL_M[0], (p["col"] - q["col"]) * PIXEL_M[1]) for q in informes) > radio

    prueba_prensa = [{"id": p["id"], "lugar": p["lugar"], "fecha": p["fecha"], "nivel_m": p["nivel"], "estado": p["estado"],
                      "lejos_de_los_informes": bool(lejos(p)),
                      **{f"modelo|{k}": v for k, v in acierto(cruda, p).items()},
                      **{f"ajustado|{k}": v for k, v in acierto(ajustado, p).items()}} for p in fotos_prensa]
    escribir(DATOS / "validacion_fotos_prensa.csv", prueba_prensa)
    print(f"\nFOTOS DE PRENSA UBICADAS: {len(prueba_prensa)}. A una cuadra · en el punto: sin corregir "
          f"{aciertos(prueba_prensa, 'modelo|acierta_a_una_cuadra')} · {aciertos(prueba_prensa, 'modelo|acierta_en_el_punto')}; "
          f"corregido {aciertos(prueba_prensa, 'ajustado|acierta_a_una_cuadra')} · {aciertos(prueba_prensa, 'ajustado|acierta_en_el_punto')}.")
    apartadas = [f for f in prueba_prensa if f["lejos_de_los_informes"]]
    print(f"  A más de {radio:.0f} m de todo lugar informado hay {len(apartadas)}: corregido acierta "
          f"{aciertos(apartadas, 'ajustado|acierta_a_una_cuadra')} a una cuadra y {aciertos(apartadas, 'ajustado|acierta_en_el_punto')} en el punto.")
    for f in prueba_prensa:
        if not f["ajustado|acierta_a_una_cuadra"]:
            print(f"  {f['id']} {f['estado']:6} con {f['nivel_m']:.2f} m; corregido lo moja con {f['ajustado|lectura_que_lo_moja']:.1f} m · {f['lugar'][:70]}")


if __name__ == "__main__":
    main()
