# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "rasterio", "pystac-client", "planetary-computer", "pillow", "scipy"]
# ///
"""Reúne las fotos de prensa ubicadas y escribe datos/fotos_prensa.csv, que es lo que muestra el visor.

Parte de datos/fotos_prensa/*.csv: una fila por foto, con el lugar, sus coordenadas, la URL de
la imagen en el sitio del medio y la frase de la nota que dice dónde es. Este paso:

- saca las filas de DESCARTADAS: se miró cada foto y no muestra lo que dice la fila;
- completa el nivel del río del día con la lectura de la DMH cuando la nota no lo dice;
- comprueba que la imagen siga en el sitio del medio: si no responde, la fila no entra.

Las fotos no se copian al visor: se muestran desde el sitio de cada medio, con su crédito.
"""
import csv
import subprocess

import agua_satelite as satelite
import grilla

ORIGEN = grilla.DATOS / "fotos_prensa"
SALIDA = grilla.DATOS / "fotos_prensa.csv"
COLUMNAS = ["id", "crecida", "fecha", "fecha_aprox", "nivel_m", "nivel_fuente", "lugar", "lat", "lon", "incertidumbre_m",
            "estado", "imagen_url", "pie", "credito", "medio", "nota_url", "evidencia"]
PICO = {"1983": "1983-05-29"}  # fecha que se usa cuando de una foto vieja solo se sabe la crecida
# id -> por qué no entra. Se llena después de mirar cada foto.
DESCARTADAS = {
    "F26-05": "el pie anuncia trabajos en el ex Autocine, no dice que la foto sea de ahí",
    "F19-01": "la foto muestra la calle con colectivos, no el borde del agua",
    "F19-02": "la esquina estaba seca (PC17): el agua quedó a media cuadra y no se sabe dónde se sacó la foto",
    "F14-03": "el pie dice que el agua estaba por llegar, no que había llegado",
    "F14-06": "solo se sabe que es una zona baja cerca del Parque Caballero",
}


def crecida_de(fecha):
    anio = fecha[:4]   # dos crecidas cruzan el año: la de 2015-16 y esta (igual que en visor/armar.py)
    return {"2015": "2015-16", "2016": "2015-16", "2027": "2026"}.get(anio, anio)


def responde(url):
    """¿El sitio del medio sigue entregando una imagen en esa dirección?"""
    r = subprocess.run(["curl", "-s", "-L", "-o", "/dev/null", "-m", "30", "-A", "Mozilla/5.0", "-w", "%{http_code} %{content_type}", url],
                       capture_output=True, text=True)
    return r.stdout.startswith("200 image/")


def revisar(f):
    """Motivo por el que la fila no entra, o None."""
    if f["id"] in DESCARTADAS:
        return DESCARTADAS[f["id"]]
    oeste, sur, este, norte = grilla.BBOX
    if not (oeste <= float(f["lon"]) <= este and sur <= float(f["lat"]) <= norte):
        return "coordenadas fuera del área"
    if f["estado"] not in ("mojado", "seco"):
        return f"estado desconocido: {f['estado']}"
    if not f["evidencia"].strip():
        return "sin la frase que dice dónde es"
    if not responde(f["imagen_url"]):
        return "la imagen no responde"
    return None


def main():
    filas = []
    for ruta in sorted(ORIGEN.glob("*.csv")):
        with open(ruta, newline="") as fh:
            filas += list(csv.DictReader(fh))
    buenas = []
    for f in filas:
        f["medio"] = f["medio"].split(" (")[0]  # "Imagoteca Paraguaya (archivo fotográfico)" -> "Imagoteca Paraguaya"
        # De una foto de archivo sin fecha solo se sabe la crecida: se le pone la fecha del pico.
        f["fecha_aprox"] = ""
        if crecida_de(f["fecha"]) != f["crecida"] or f["fecha"] == PICO.get(f["crecida"]):
            if f["crecida"] not in PICO:
                print(f"{f['id']}: afuera, la fecha {f['fecha']} no es de la crecida de {f['crecida']}")
                continue
            f["fecha"], f["fecha_aprox"], f["nivel_m"] = PICO[f["crecida"]], "si", ""
        motivo = revisar(f)
        if motivo:
            print(f"{f['id']}: afuera, {motivo}")
            continue
        buenas.append(f)
    nivel = satelite.niveles(sorted({f["fecha"] for f in buenas if not f["nivel_m"]}))
    for f in buenas:
        f["nivel_fuente"] = "nota" if f["nivel_m"] else "DMH"
        f["nivel_m"] = f["nivel_m"] or nivel[f["fecha"]]
    sin_nivel = [f["id"] for f in buenas if not f["nivel_m"]]
    buenas = [f for f in buenas if f["nivel_m"]]
    with open(SALIDA, "w", newline="") as fh:
        w = csv.DictWriter(fh, COLUMNAS, extrasaction="ignore")
        w.writeheader()
        w.writerows(sorted(buenas, key=lambda f: (f["fecha"], f["id"])))
    print(f"{len(buenas)} fotos de {len(filas)} en {SALIDA.relative_to(grilla.RAIZ)}:",
          {c: sum(f["crecida"] == c for f in buenas) for c in sorted({f["crecida"] for f in buenas})})
    if sin_nivel:
        print("Sin lectura del río para su fecha (no entran):", ", ".join(sin_nivel))


if __name__ == "__main__":
    main()
