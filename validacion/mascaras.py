"""Limpieza de máscaras de agua, común al radar y a las capas del visor."""
import numpy as np
from scipy import ndimage

# Techos oscuros, sombras, piletas y el moteado del radar dan píxeles sueltos de "agua".
MANCHA_MINIMA_M2 = 2500.0


def sin_manchas(agua, minimo_px):
    """Descarta los grupos de píxeles de agua más chicos que `minimo_px`."""
    etiquetas, n = ndimage.label(agua)
    tamanio = ndimage.sum(agua, etiquetas, range(1, n + 1))
    return agua & np.isin(etiquetas, 1 + np.flatnonzero(tamanio >= minimo_px))
