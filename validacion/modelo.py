"""Modelo de inundación por nivel del río y medida de su error contra agua observada.

El modelo: un píxel está bajo agua cuando su cota de inundación es menor o igual que
la cota del agua. La cota de inundación de un píxel es la cota de agua más baja con la
que queda mojado Y conectado al río (no alcanza con estar bajo: tiene que haber un
camino de agua hasta el cauce).
"""
import numpy as np
from scipy import ndimage
from skimage.morphology import reconstruction

from grilla import CERO_HIDROMETRO

OCHO = np.ones((3, 3), bool)
CRUZ = ndimage.generate_binary_structure(2, 1)
PIXEL_M = (30.87, 27.91)  # alto y ancho de un píxel en metros a 25,3° S
TOLERANCIA_M = 100.0  # una cuadra


def cauce(dem):
    """Píxeles del río en el DEM: el cuerpo conectado más grande a menos de 1 m del mínimo."""
    bajo = dem <= np.nanmin(dem) + 1.0
    etiquetas, n = ndimage.label(bajo, structure=OCHO)
    tam = ndimage.sum(bajo, etiquetas, range(1, n + 1))
    return etiquetas == 1 + int(np.argmax(tam))


def cota_de_inundacion(dem):
    """Cota de agua más baja (m, marco del DEM) con la que cada píxel queda mojado y conectado al río."""
    tope = 9999.0
    terreno = np.where(np.isnan(dem), tope, dem).astype("float64")
    semilla = np.full(terreno.shape, tope)
    rio = cauce(dem)
    semilla[rio] = terreno[rio]
    return reconstruction(semilla, terreno, method="erosion", footprint=OCHO).astype("float32")


def mojado(cota, nivel, desfase=0.0):
    """Máscara de agua del modelo con el hidrómetro en `nivel` metros.

    `desfase` = cota local menos altura del DEM (m). La cota del agua en el marco del
    DEM es 54,04 + nivel - desfase.
    """
    return cota <= CERO_HIDROMETRO + nivel - desfase


def agua_conectada(agua, nodata, rio):
    """Agua observada unida al río. Las nubes (nodata) no cortan la conexión."""
    etiquetas, _ = ndimage.label(agua | nodata, structure=OCHO)
    ids = np.unique(etiquetas[rio & (agua | nodata)])
    return agua & np.isin(etiquetas, ids[ids > 0])


def borde_observado(agua, nodata, zona):
    """Píxeles de tierra pegados al agua observada, dentro de `zona` y lejos de nubes."""
    sin_nubes = ~ndimage.binary_dilation(nodata, structure=OCHO)
    tierra = ~agua & ~nodata
    return tierra & ndimage.binary_dilation(agua, structure=CRUZ) & zona & sin_nubes


def campo_de_error(modelo):
    """Error con signo (m) del borde del modelo, evaluable en cualquier punto del borde observado.

    En un píxel de tierra pegado al agua observada: 0 = el modelo pone la orilla en el
    mismo lugar. Positivo = el modelo moja de más (su agua pasa el punto por esa
    distancia). Negativo = se queda corto.
    """
    adentro = ndimage.distance_transform_edt(modelo, sampling=PIXEL_M)
    afuera = ndimage.distance_transform_edt(~modelo, sampling=PIXEL_M)
    return np.where(modelo, adentro, -np.maximum(afuera - max(PIXEL_M), 0.0))


def resumen_error(e):
    """Cifras del error de borde: cuántos puntos caen a menos de una cuadra, y hacia qué lado falla."""
    a = np.abs(e)
    return {
        "puntos": int(e.size),
        "pct_dentro_100m": float((a <= TOLERANCIA_M).mean() * 100) if e.size else float("nan"),
        "mediana_m": float(np.median(a)) if e.size else float("nan"),
        "p90_m": float(np.percentile(a, 90)) if e.size else float("nan"),
        "pct_corto": float((e < -TOLERANCIA_M).mean() * 100) if e.size else float("nan"),
        "pct_de_mas": float((e > TOLERANCIA_M).mean() * 100) if e.size else float("nan"),
    }
