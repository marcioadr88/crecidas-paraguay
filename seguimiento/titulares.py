# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Lista las notas recientes de los portales que podrían traer evidencia nueva de la crecida.

No decide nada: solo junta títulos, fechas y direcciones de los índices que publica cada medio
(los mapas del sitio para buscadores y los canales RSS) y deja los que nombran el río o un barrio
de la costa. Los separa por ciudad, con las palabras de cada una en seguimiento/ciudades.py. Al final van aparte, en "Ayuda", las que
pueden decir dónde donar, dónde retirar comida o dónde hay un albergue. Leer cada nota y decidir si entra al mapa es el paso siguiente, con los criterios de
seguimiento/LEEME.md.

Se usa así:
    uv run seguimiento/titulares.py            notas de los últimos 2 días que todavía no se revisaron
    uv run seguimiento/titulares.py --dias 4   lo mismo, mirando 4 días para atrás
    uv run seguimiento/titulares.py --todas    también las que ya están anotadas en el revisadas.csv de cada ciudad

No se usa un buscador web: probado el 16-12-2026, mezclaba notas de crecidas viejas con las de esta.
"""
import argparse
import csv
import html
import re
import subprocess
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import quote, urlparse

from ciudades import CIUDADES, RAIZ

PARAGUAY = timezone(timedelta(hours=-3))  # sin horario de invierno desde octubre de 2024
POR_SITIO = 8  # pedidos a la vez; cada sitio recibe los suyos de a uno

# Cada medio: de dónde se leen sus notas recientes.
#   mapas     mapas del sitio. Si es un índice, se siguen los que nombra `seguir` (o todos, si no dice nada).
#   canales   canales RSS.
#   buscador  sitios hechos con WordPress: su buscador devuelve un canal RSS por cada palabra de BUSQUEDAS.
ARC = "/arc/outboundfeeds/news-sitemap/?outputType=xml"
MEDIOS = {
    "ABC Color": {"mapas": [f"https://www.abc.com.py{ARC}"] + [f"https://www.abc.com.py{ARC}&from={n}" for n in range(100, 1300, 100)]},
    "La Nación": {"mapas": [f"https://www.lanacion.com.py{ARC}"] + [f"https://www.lanacion.com.py{ARC}&from={n}" for n in range(100, 500, 100)]},
    "Última Hora": {"mapas": ["https://www.ultimahora.com/news-sitemap-latest.xml", "https://www.ultimahora.com/sitemap-latest.xml"]},
    "NPY": {"mapas": ["https://www.npy.com.py/news-sitemap-latest.xml", "https://www.npy.com.py/sitemap-latest.xml"]},
    "Monumental": {"mapas": ["https://www.monumental.com.py/news-sitemap-latest.xml", "https://www.monumental.com.py/sitemap-latest.xml"]},
    "Extra": {"mapas": ["https://www.extra.com.py/news-sitemap-latest.xml", "https://www.extra.com.py/sitemap-latest.xml"]},
    # Desde el 17-12-2026 "news-sitemap-latest" llega vacío y las notas están en "news-sitemap-content".
    "Telefuturo": {"mapas": ["https://www.telefuturo.com.py/news-sitemap-content.xml", "https://www.telefuturo.com.py/news-sitemap-latest.xml"]},
    "Crónica": {"mapas": ["https://www.cronica.com.py/arc/outboundfeeds/sitemap-news-index/?outputType=xml"]},
    "El Nacional": {"mapas": ["https://elnacional.com.py/sitemapNews.xml"]},
    "SNT": {"mapas": ["https://www.snt.com.py/sitemap-news.xml"], "canales": ["https://www.snt.com.py/feed/"]},
    "C9N": {"mapas": ["https://www.c9n.com.py/sitemap-news.xml"]},
    "RDN": {"canales": ["https://www.rdn.com.py/rss.xml"]},
    "Hoy": {"buscador": "https://www.hoy.com.py"},
    "780 AM y Megacadena": {"buscador": "https://megacadena.com.py"},
    "Pausa": {"buscador": "https://www.pausa.com.py"},
    "ADN Digital": {"buscador": "https://www.adndigital.com.py"},
    "Municipalidad de Asunción": {"buscador": "https://www.asuncion.gov.py"},
    "DMH": {"buscador": "https://www.meteorologia.gov.py"},
    "MOPC": {"buscador": "https://mopc.gov.py"},
}
BUSQUEDAS = ["crecida", "río Paraguay", "inundación", "damnificados", "bañado", "donaciones", "albergue"] + [b for c in CIUDADES for b in c.get("buscar", [c["nombre"]])]

# Una nota pasa si su título o su dirección nombra el río, la inundación o un lugar de la costa.
RIO = ["crecida", "rio paraguay", "nivel del rio", "del rio", "el rio", "hidromet", "inundac", "inundad", "damnificad", "evacuad",
       "desbord", "riberen", "bajo agua", "anegad", "refugi", "albergue", "riada"]
LUGARES = ["banado", "chacarita", "costanera", "cateura", "tacumbu", "sajonia", "chaco i", "chacoi", "zeballos", "vinas cue",
           "stella maris", "botanico", "ita enramada", "remansito", "ricardo brugada", "mburicao", "puerto de asuncion",
           "bahia de asuncion", "san jeronimo", "santa ana", "san cayetano", "puerto sajonia", "cerro guy", "jukyty", "tablada"]


# Las que pueden traer un lugar para "Ayuda" (datos/ayuda/lugares.csv). Se anotan en su propia lista de revisadas: una nota ya vista
# por dónde llegó el agua puede decir también dónde se dona.
AYUDA = ["donacion", "donar", "donativ", "acopio", "olla popular", "ollas populares", "viveres", "albergue", "refugio", "solidaria", "colecta", "dispensario", "recoleccion"]
SIN_RELACION = ["sangre", "organos", "animal", "mascota", "refugio de fauna"]
LISTA_DE_AYUDA = {"nombre": "Ayuda", "revisadas": "datos/ayuda/revisadas.csv"}


def llano(texto):
    """En minúsculas, sin tildes y con espacios en vez de signos: así se comparan títulos y direcciones."""
    sin_tildes = unicodedata.normalize("NFD", texto.lower()).encode("ascii", "ignore").decode()
    return " " + re.sub(r"[^a-z0-9]+", " ", sin_tildes) + " "


def bajar(url):
    r = subprocess.run(["curl", "-s", "-L", "-m", "40", "--retry", "1", "-A", "Mozilla/5.0", url], capture_output=True, text=True, errors="replace")
    return r.stdout


def limpio(texto):
    return html.unescape(re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", texto, flags=re.S)).strip()


def cuando(texto):
    """La fecha de una nota, en hora de Paraguay. Los mapas la dan en ISO 8601 y los canales RSS, a la manera del correo."""
    texto = texto.strip()
    try:
        fecha = datetime.fromisoformat(texto.replace("Z", "+00:00"))
    except ValueError:
        try:
            fecha = parsedate_to_datetime(texto)
        except (TypeError, ValueError):
            return None
    if fecha.tzinfo is None:
        fecha = fecha.replace(tzinfo=PARAGUAY)
    return fecha.astimezone(PARAGUAY)


def del_mapa(url, seguir=True):
    """Notas (dirección, fecha, título) de un mapa del sitio. De un índice se sigue un solo nivel."""
    texto = bajar(url)
    if "<sitemapindex" in texto:
        hijos = [limpio(u) for u in re.findall(r"<loc>(.*?)</loc>", texto, flags=re.S)]
        return [nota for hijo in hijos[:6] for nota in del_mapa(hijo, False)] if seguir else []
    notas = []
    for bloque in re.findall(r"<url>(.*?)</url>", texto, flags=re.S):
        campo = lambda nombre: (re.search(rf"<{nombre}>(.*?)</{nombre}>", bloque, flags=re.S) or [None, ""])[1]
        fecha = cuando(limpio(campo("news:publication_date") or campo("lastmod")))
        notas.append((limpio(campo("loc")), fecha, limpio(campo("news:title"))))
    return notas


def del_canal(url):
    texto = bajar(url)
    notas = []
    for bloque in re.findall(r"<item[ >](.*?)</item>", texto, flags=re.S):
        campo = lambda nombre: (re.search(rf"<{nombre}[^>]*>(.*?)</{nombre}>", bloque, flags=re.S) or [None, ""])[1]
        notas.append((limpio(campo("link")), cuando(limpio(campo("pubDate"))), limpio(campo("title"))))
    return notas


def de_un_medio(medio):
    fuentes, notas = MEDIOS[medio], []
    for url in fuentes.get("mapas", []):
        notas += del_mapa(url)
    for url in fuentes.get("canales", []):
        notas += del_canal(url)
    if "buscador" in fuentes:
        for palabra in BUSQUEDAS:
            notas += del_canal(f"{fuentes['buscador']}/?s={quote(palabra)}&feed=rss2")
    return medio, notas


# En las ciudades que no son Asunción, además de las de RIO: ahí la nota ya nombra la ciudad.
AGUA = ["evacuac", "aguas", "muro de", "emergencia", "motobomba", "bajo el agua", "9 metros", "metros en"]


# Las ciudades vecinas van en el mapa de Asunción. Se nombran por mil cosas: la nota tiene que hablar también del agua.
VECINAS = ["roque alonso", "limpio", "piquete cue", "remanso", "villa hayes", "villeta", "guyrati", "san bernardino", "san ber", "ypacarai", "tarumandy", "ecovia", "rio salado"]


def ciudades_de(url, titulo):
    """En qué listas va la nota: las ciudades de las que habla y "Ayuda". La que no nombra a ninguna otra va a Asunción, si habla del río o de un barrio de su costa."""
    donde = llano(titulo) + llano(urlparse(url).path)
    dice = lambda palabras: any(f" {p}" in donde for p in palabras)
    otras = [c["nombre"] for c in CIUDADES if c["palabras"] and dice(c["palabras"])]
    san_antonio = dice(["san antonio"]) and not otras   # Concepción tiene un barrio con ese nombre
    asuncion = dice(LUGARES) or (dice(RIO) and (not otras or dice(["asuncion"]))) or ((dice(VECINAS) or san_antonio) and dice(RIO + AGUA))
    ayuda = dice(AYUDA) and not dice(SIN_RELACION)
    return (["Asunción"] if asuncion else []) + (otras if dice(RIO + AGUA) else []) + (["Ayuda"] if ayuda else [])


def revisadas(ciudad):
    archivo = RAIZ / ciudad["revisadas"]
    if not archivo.exists():
        return set()
    with open(archivo, newline="") as f:
        return {fila["url"] for fila in csv.DictReader(f)}


def main():
    opciones = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    opciones.add_argument("--dias", type=int, default=2, help="cuántos días para atrás mirar (2)")
    opciones.add_argument("--todas", action="store_true", help="incluir las notas que ya se revisaron")
    args = opciones.parse_args()
    desde = datetime.now(PARAGUAY) - timedelta(days=args.dias)
    listas = [*CIUDADES, LISTA_DE_AYUDA]
    ya = {c["nombre"]: revisadas(c) for c in listas}

    halladas, sin_respuesta = {c["nombre"]: {} for c in listas}, []
    with ThreadPoolExecutor(POR_SITIO) as tanda:
        for medio, notas in tanda.map(de_un_medio, MEDIOS):
            if not notas:
                sin_respuesta.append(medio)
            for url, fecha, titulo in notas:
                # Sin fecha no se puede saber si es de estos días: los buscadores de los sitios devuelven también notas viejas.
                if not url or fecha is None or fecha < desde:
                    continue
                url = url.split("?")[0]
                for ciudad in ciudades_de(url, titulo):
                    if url in ya[ciudad] and not args.todas:
                        continue
                    previa = halladas[ciudad].get(url)
                    halladas[ciudad][url] = (fecha, medio, titulo or (previa[2] if previa else ""))

    for ciudad, notas in halladas.items():
        print(f"\n===== {ciudad} =====")
        for url, (fecha, medio, titulo) in sorted(notas.items(), key=lambda par: par[1][0], reverse=True):
            nombre = titulo or urlparse(url).path.rstrip("/").split("/")[-1].replace("-", " ")
            print(f"{fecha:%d-%m %H:%M}  {medio}: {nombre}\n             {url}")
        print(f"{len(notas)} notas desde el {desde:%d-%m %H:%M}" + ("" if args.todas else f", sin contar las {len(ya[ciudad])} ya revisadas"))
    if sin_respuesta:
        print(f"Sin respuesta (revisar a mano): {', '.join(sin_respuesta)}")


if __name__ == "__main__":
    main()
