# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Los lugares de "Ayuda": dónde donar, dónde retirar comida, albergues y salud (pedido 47).

    uv run seguimiento/ayuda.py            trae lo del Portal Municipal de Emergencia y dice qué cambió. Lo corre también ciudades.py
    uv run seguimiento/ayuda.py --numeros  cuántos lugares sumó la gente (los últimos 7 días; --dias 30 para más)
    uv run seguimiento/ayuda.py --gente    lista lo que sumó la gente desde la página, con su número
    uv run seguimiento/ayuda.py --sacar 12 saca de la página ese lugar que sumó la gente. No lo borra: --volver 12 lo devuelve

De dónde sale cada cosa:
- El Portal Municipal de Emergencia: los albergues (su planilla), los puntos de donación y los dispensarios (su página). Queda en
  datos/ayuda/portal.json, que no va al repositorio: trae los teléfonos que la Municipalidad muestra, y si allá los sacan, acá se van
  en la próxima corrida.
- Lo que sale en la prensa, y otras ciudades: datos/ayuda/lugares.csv, que se edita a mano.
- Lo que suma la gente: la base de Cloudflare (servidor/ayuda.js). Aparece al instante, sin pasar por acá.

`visor/armar.py` junta los dos primeros en visor/datos/ayuda.json.
"""
import argparse
import csv
import html
import io
import json
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import unquote

RAIZ = Path(__file__).resolve().parent.parent
CARPETA = RAIZ / "datos/ayuda"
DEL_PORTAL, ENLACES, LUGARES = CARPETA / "portal.json", CARPETA / "enlaces.json", CARPETA / "lugares.csv"
AVISOS_PARA_SACARLO = 3   # el mismo de servidor/ayuda.js
PORTAL = "https://emergencia.asuncion.gov.py/"
QUE_DONAR = "Alimentos no perecederos, agua, ropa y calzado en buen estado, frazadas, higiene, limpieza, chapas y carpas"   # resumen de "Qué donar", del portal
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "set", "oct", "nov", "dic"]
PARAGUAY = timezone(timedelta(hours=-3))
CAJA = (-57.72, -25.40, -57.50, -25.18)   # la planilla es de Asunción: un punto afuera es un enlace mal cargado
TELEFONO = re.compile(r"(?:\+?595|0)[\d .()-]{7,14}\d")


def curl(*partes):
    r = subprocess.run(["curl", "-sSL", "--fail", "-m", "30", "--retry", "1", *partes], capture_output=True, text=True, errors="replace")
    if r.returncode:
        raise RuntimeError(r.stderr.strip())
    return r.stdout


def punto(enlace):
    """Las coordenadas de un enlace corto de Google Maps. Las trae la dirección a la que lleva: no hace falta abrir el mapa.
    Primero el pin (!3d!4d): lo que va después de la @ es solo el centro de la pantalla."""
    try:
        url = unquote(curl("--no-location", "-o", "/dev/null", "-w", "%{redirect_url}", enlace))
    except RuntimeError:
        return None
    m = re.search(r"!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)", url) or re.search(r"(?:search/|q=|place/|@|ll=)\s*(-?\d+\.\d+),[+\s]*(-?\d+\.\d+)", url)
    return [round(float(m[2]), 6), round(float(m[1]), 6)] if m else None


def limpio(texto):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", texto))).strip()


def contactos(texto):
    """Nombre y teléfono de cada contacto. Van varios en la misma celda, separados de cualquier manera; sin teléfono no sirve."""
    lista, desde = [], 0
    for m in TELEFONO.finditer(texto):
        nombre = re.sub(r"\s+", " ", texto[desde:m.start()]).strip(" /:;,.·-–()")
        lista.append({"nombre": nombre, "telefono": re.sub(r"\s+", " ", m[0]).strip()})
        desde = m.end()
    return lista


def leer_pagina():
    """Los puntos de donación y los dispensarios, que están escritos en la página del portal."""
    pagina = curl(PORTAL)
    hoy = datetime.now(PARAGUAY)
    ayuda = re.search(r"Números de contacto</strong>(.*?)</div>", pagina, flags=re.S)
    quienes = contactos(limpio(ayuda[1])) if ayuda else []
    lugares = []
    for nombre, direccion, lat, lon in re.findall(r"\{ nombre: '([^']+)', dir: '([^']+)', lat: (-[\d.]+), lon: (-[\d.]+) \}", pagina):
        if tope := re.search(r"Hasta el \w+ (\d+)/(\w{3})", direccion):   # "Hasta el sáb 19/dic"
            if (MESES.index(tope[2]) + 1, int(tope[1])) < (hoy.month, hoy.day):
                continue
        lugares.append({"tipos": ["donar"], "nombre": nombre, "direccion": direccion, "detalle": QUE_DONAR, "contactos": quienes, "lon": float(lon), "lat": float(lat), "fecha": f"{hoy:%Y-%m-%d}"})
    donar = len(lugares)
    for nombre, lon, lat, texto in re.findall(r"\{ nombre: '([^']+)', lon: (-[\d.]+), lat: (-[\d.]+),\s*desc: '([^']+)' \}", pagina):
        renglones = [limpio(x) for x in texto.split("<br>")]
        encargado = [x for x in renglones if x.startswith("Encargad")]
        detalle = ". ".join(re.sub(r"\s*\(\d+\)", "", x).rstrip(".") for x in renglones if x not in encargado)
        lugares.append({"tipos": ["salud"], "nombre": nombre, "detalle": detalle, "contactos": contactos(re.sub(r"^Encargad[oa]:", "", encargado[0])) if encargado else [], "lon": float(lon), "lat": float(lat), "fecha": f"{hoy:%Y-%m-%d}"})
    assert donar >= 3 and len(lugares) - donar >= 3, f"la página del portal cambió: {donar} puntos de donación y {len(lugares) - donar} dispensarios"
    return lugares


def leer_planilla():
    filas = list(csv.reader(io.StringIO(curl(f"{PORTAL}api/refugios").lstrip("\ufeff"))))
    i = next(i for i, f in enumerate(filas) if f[0].strip() == "ID")
    titulos = [re.sub(r"\s+", " ", t).strip() for t in filas[i]]
    def columna(nombre):
        return titulos.index(nombre)
    dias = [k for k, t in enumerate(titulos) if re.fullmatch(r"\d{1,2}/\d{1,2}", t)]
    nombre, enlace, notas, activo, zona, contacto = map(columna, ("Nombre del refugio", "Link Google Maps", "Observaciones", "ACTIVO", "Zona", "CONTACTO MUN ASU"))
    assert dias, "la planilla ya no trae una columna por día"
    hoy = datetime.now(PARAGUAY)
    albergues = []
    for f in filas[i + 1:]:
        como = re.sub(r"\s+", " ", f[nombre]).strip()
        if not como or f[activo].strip().upper() == "NO":
            continue
        a = {"tipos": ["albergue"], "nombre": como, "zona": f[columna("GRUPO")].strip().capitalize() or f[zona].strip().capitalize(), "enlace": f[enlace].strip()}
        for k in reversed(dias):   # el último día con dato
            familias = re.sub(r"\D", "", f[k])
            if familias:
                d, m = map(int, titulos[k].split("/"))
                a |= {"familias": int(familias), "fecha": f"{hoy.year - (m > hoy.month)}-{m:02}-{d:02}"}
                break
        if "LLENO" in f[notas].upper():
            a["lleno"] = True
        if c := contactos(f[contacto]):
            a["contactos"] = c
        albergues.append(a)
    assert len(albergues) > 20, f"la planilla trae solo {len(albergues)} albergues: algo cambió"
    return albergues


def traer():
    antes = json.loads(DEL_PORTAL.read_text())["lugares"] if DEL_PORTAL.exists() else []
    albergues, resto = leer_planilla(), leer_pagina()
    enlaces = json.loads(ENLACES.read_text()) if ENLACES.exists() else {}
    faltan = sorted({a["enlace"] for a in albergues if a["enlace"].startswith("http")} - enlaces.keys())
    with ThreadPoolExecutor(4) as tanda:
        enlaces |= {e: p for e, p in zip(faltan, tanda.map(punto, faltan)) if p}   # los que fallan se vuelven a intentar la próxima vez
    ENLACES.write_text(json.dumps(enlaces, indent=0, sort_keys=True) + "\n")
    oeste, sur, este, norte = CAJA
    for a in albergues:
        p = enlaces.get(a.pop("enlace"))
        if p and oeste <= p[0] <= este and sur <= p[1] <= norte:
            a["lon"], a["lat"] = p
    lugares = resto + albergues
    DEL_PORTAL.write_text(json.dumps({"leido": f"{datetime.now(PARAGUAY):%Y-%m-%dT%H:%M}", "lugares": lugares}, ensure_ascii=False, indent=1))
    print(f"Ayuda, del portal municipal: {len(albergues)} albergues, {sum('lon' in a for a in albergues)} con ubicación y {sum('lleno' in a for a in albergues)} llenos; "
          + ", ".join(f"{sum(t in p['tipos'] for p in resto)} {n}" for t, n in (("donar", "puntos de donación"), ("salud", "de salud"))))
    if antes:
        viejos, nuevos = {a["nombre"] for a in antes}, {a["nombre"] for a in lugares}
        print("  nuevos:", ", ".join(sorted(nuevos - viejos)) or "ninguno")
        print("  ya no están:", ", ".join(sorted(viejos - nuevos)) or "ninguno")


def cargados():
    """Los de lugares.csv, comprobando lo que se carga a mano."""
    with open(LUGARES, newline="") as archivo:
        filas = list(csv.DictReader(archivo))
    for f in filas:
        assert f["tipos"] and set(f["tipos"].split()) <= {"donar", "comida", "albergue", "salud", "otro"} and f["nombre"] and f["fuente"] and f["fuente_url"].startswith("http"), f
        datetime.fromisoformat(f["fecha"]), f["hasta"] and datetime.fromisoformat(f["hasta"])
        assert -62.7 < float(f["lon"]) < -54.2 and -27.7 < float(f["lat"]) < -19.2, f
    return filas


def para_la_pagina():
    """Lo que lee la página. Los campos vacíos no van. Sin lo del portal (una copia recién bajada del repositorio), van solo los cargados a mano."""
    lugares = []
    for f in cargados():
        lugares.append({"tipos": f["tipos"].split(), "nombre": f["nombre"], "direccion": f["direccion"], "detalle": f["detalle"], "horario": f["horario"], "hasta": f["hasta"], "fecha": f["fecha"],
                        "contactos": [{"nombre": "", "telefono": f["telefono"]}] if f["telefono"] else None, "lon": float(f["lon"]), "lat": float(f["lat"]), "fuente": f["fuente"], "fuente_url": f["fuente_url"]})
    datos = {"leido": ""}
    if DEL_PORTAL.exists():
        portal = json.loads(DEL_PORTAL.read_text())
        datos["leido"] = portal["leido"]
        lugares += [{"portal": True, "fuente": "Portal Municipal de Emergencia", "fuente_url": PORTAL} | p for p in portal["lugares"]]
    return datos | {"lugares": [{k: v for k, v in p.items() if v not in ("", None, [])} for p in lugares]}


DONDE = "--remote"   # con --prueba, la base de esta computadora, la que usa `wrangler dev`


def base(orden):
    """Una orden a la base de Cloudflare, con la sesión de wrangler de esta computadora."""
    r = subprocess.run(["npx", "wrangler", "d1", "execute", "crecidas-ayuda", DONDE, "--json", "--command", orden], cwd=RAIZ, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"No se pudo leer la base:\n{(r.stdout + r.stderr)[-1200:]}")
    return json.loads(r.stdout[r.stdout.index("["):])[0]


def gente():
    filas = base("SELECT id, tipos, nombre, detalle, horario, telefono, lon, lat, creado, avisos, oculto FROM lugares ORDER BY id DESC LIMIT 200")["results"]
    for f in filas:
        cuando = en_paraguay(f["creado"])
        estado = "  SACADO" if f["oculto"] else f"  {f['avisos']} dicen que no está" if f["avisos"] else ""
        print(f"{f['id']:4}  {cuando:%d-%m %H:%M}  {f['tipos']}: {f['nombre']}{estado}\n      {' | '.join(x for x in (f['detalle'], f['horario'], f['telefono']) if x) or 'sin más datos'}\n      https://www.google.com/maps?q={f['lat']},{f['lon']}")
    print(f"{len(filas)} lugares sumados por la gente")


def en_paraguay(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(PARAGUAY)


def numeros(dias):
    """Lo que sumó la gente. Cuánta gente entra a Ayuda y qué toca está en el panel de Cloudflare: ver panel.md."""
    filas = base("SELECT tipos, creado, avisos, oculto FROM lugares")["results"]
    hoy = datetime.now(PARAGUAY).date()
    nuevas = [f for f in filas if (hoy - en_paraguay(f["creado"]).date()).days < dias]
    a_mano, por_avisos = sum(bool(f["oculto"]) for f in filas), sum(not f["oculto"] and f["avisos"] >= AVISOS_PARA_SACARLO for f in filas)
    print(f"Lugares que sumó la gente: {len(nuevas)} en los últimos {dias} días, {len(filas)} en total")
    for n in range(dias - 1, -1, -1):
        dia = hoy - timedelta(days=n)
        if cuantos := sum(en_paraguay(f["creado"]).date() == dia for f in nuevas):
            print(f"  {dia:%d-%m}: {cuantos}")
    if filas:
        tipos = Counter(t for f in filas for t in f["tipos"].split(","))
        print("  De todos: " + ", ".join(f"{n} {t}" for t, n in tipos.most_common()) + " (uno puede ser varias cosas)")
        print(f"  A la vista, {len(filas) - a_mano - por_avisos}. Sacados a mano, {a_mano}. Sacados porque {AVISOS_PARA_SACARLO} dijeron que ya no están, {por_avisos}")


def main():
    opciones = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    opciones.add_argument("--gente", action="store_true", help="listar lo que sumó la gente")
    opciones.add_argument("--sacar", type=int, metavar="N", help="sacar de la página el lugar N que sumó la gente")
    opciones.add_argument("--volver", type=int, metavar="N", help="devolver a la página el lugar N")
    opciones.add_argument("--numeros", action="store_true", help="cuántos lugares sumó la gente")
    opciones.add_argument("--dias", type=int, default=7, help="con --numeros, cuántos días (7)")
    opciones.add_argument("--prueba", action="store_true", help="usar la base de prueba de esta computadora")
    args = opciones.parse_args()
    if args.prueba:
        global DONDE
        DONDE = "--local"
    if args.numeros:
        numeros(args.dias)
    elif args.gente:
        gente()
    elif args.sacar or args.volver:
        cambio = base(f"UPDATE lugares SET oculto = {int(bool(args.sacar))} WHERE id = {args.sacar or args.volver}")["meta"]["changes"]
        print("Hecho. La página lo refleja en un minuto." if cambio else "No hay un lugar con ese número.")
    else:
        cargados()
        traer()


if __name__ == "__main__":
    main()
