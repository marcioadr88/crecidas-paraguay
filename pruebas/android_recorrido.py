"""Recorrido con toques reales (adb input) en Chrome de Android; el estado se lee por el puerto de depuración."""
import json, os, re, subprocess, time
from playwright.sync_api import sync_playwright

ADB = os.path.expanduser('~/Library/Android/sdk/platform-tools/adb')
ENT = dict(os.environ, ANDROID_SERIAL=os.environ.get('ANDROID_SERIAL', 'emulator-5556'))   # el emulador que se arrancó para la prueba
SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'capturas', 'android')
def adb(*a): return subprocess.run([ADB, *a], env=ENT, capture_output=True)
os.makedirs(SALIDA, exist_ok=True)
def foto(n):
    with open(f'{SALIDA}/{n}.png', 'wb') as f: f.write(adb('exec-out', 'screencap', '-p').stdout)

with sync_playwright() as pw:
    adb('shell', 'am', 'start', '-n', 'com.android.chrome/com.google.android.apps.chrome.Main', '-a', 'android.intent.action.VIEW', '-d', 'http://127.0.0.1:8765/')
    time.sleep(14)
    nav = pw.chromium.connect_over_cdp('http://127.0.0.1:9333')
    pag = [p for c in nav.contexts for p in c.pages if ':8765' in p.url][-1]
    pag.bring_to_front()
    pag.wait_for_function('typeof mapaListo !== "undefined" && mapaListo', timeout=60000)
    errores = []
    pag.on('pageerror', lambda e: errores.append(str(e)))
    # de píxeles de la página a píxeles de la pantalla: la página empieza debajo de la barra de Chrome
    ancho_px = int(re.search(r'(\d+)x\d+', adb('shell', 'wm', 'size').stdout.decode())[1])
    escala = ancho_px / pag.evaluate('innerWidth')
    # La página empieza donde termina la barra de direcciones: Chrome a veces tiene además una barra abajo.
    adb('shell', 'uiautomator', 'dump', '/data/local/tmp/pantalla.xml')
    arriba = int(re.search(r'id/control_container"[^>]*bounds="\[\d+,\d+\]\[\d+,(\d+)\]', adb('shell', 'cat', '/data/local/tmp/pantalla.xml').stdout.decode())[1])
    def pantalla(x, y): return str(round(x * escala)), str(round(arriba + y * escala))
    def centro(sel, fx=0.5, fy=0.5):
        r = pag.evaluate('([s]) => { const r = document.querySelector(s).getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }', [sel])
        return r[0] + r[2] * fx, r[1] + r[3] * fy
    def tocar(sel, fx=0.5, fy=0.5): adb('shell', 'input', 'tap', *pantalla(*centro(sel, fx, fy))); time.sleep(1.6)
    def deslizar(x1, y1, x2, y2, ms=350): adb('shell', 'input', 'swipe', *pantalla(x1, y1), *pantalla(x2, y2), str(ms)); time.sleep(1.4)
    E = '''() => ({ plegado: document.getElementById('tablero').classList.contains('plegado'), alto: document.getElementById('tablero').offsetHeight, scrollY, inner: innerHeight,
      en3d: document.getElementById('ver-3d').checked, pitch: +mapa.getPitch().toFixed(0), tope: mapa.getMaxPitch(), nivel, opacidad, enMapa, fila: Math.round(document.getElementById('marcas').scrollLeft),
      info: document.getElementById('info').open, ficha: document.getElementById('ficha').open })'''
    def estado(que): print(f'{que:26}', json.dumps(pag.evaluate(E), ensure_ascii=False))
    print('pantalla', pag.evaluate('[innerWidth, innerHeight, devicePixelRatio]'), 'origen y', round(arriba))
    estado('inicio'); foto('c0-inicio')
    if pag.evaluate('document.getElementById("bienvenida").open'):
        tocar('#entendido'); print('toque en Entendido, aviso abierto:', pag.evaluate('document.getElementById("bienvenida").open'))
    tocar('#asa'); estado('toque en el asa'); foto('c1-achicado')
    tocar('#asa'); estado('otro toque')
    x, y = centro('#asa'); deslizar(x, y, x, y + 90); estado('asa arrastrada abajo')
    x, y = centro('#asa'); deslizar(x, y, x, y - 90); estado('asa arrastrada arriba')
    tocar('.vista'); time.sleep(1.5); estado('toque en 2D/3D')
    tocar('.vista'); time.sleep(1.5); estado('otro toque en 2D/3D')
    x, y = centro('#marcas'); deslizar(x + 120, y, x - 120, y); estado('fila de marcas deslizada')
    x, y = centro('.leyenda'); deslizar(x, y, x, y - 160); estado('dedo hacia arriba en tablero')
    deslizar(x, y - 100, x, y + 60); estado('dedo hacia abajo en tablero')
    deslizar(200, 250, 200, 120); estado('dedo sobre el mapa')
    pag.evaluate('''() => { const b = [...document.querySelectorAll('.marca')].find(b => b.textContent.includes('2014')); b.scrollIntoView({ inline: 'center', block: 'nearest' }); b.id = 'm2014'; }'''); time.sleep(0.8)
    tocar('#m2014'); estado('toque en marca de 2014')
    tocar('#opacidad', 0.7); time.sleep(3); estado('control de la foto al 70 %'); foto('c2-foto')
    x, y = centro('#regla', 0.5); deslizar(x, y, x - 110, y, 500); estado('regla arrastrada')
    tocar('#abrir-info'); estado('Cómo se calcula'); foto('c3-info')
    x, y = centro('#info'); deslizar(x, y + 150, x, y - 150); print('  hoja deslizada:', pag.evaluate('document.getElementById("info").scrollTop'))
    pag.evaluate('document.getElementById("info").scrollTop = 0'); time.sleep(0.4)
    tocar('#info .cerrar button'); estado('Cerrar')
    pag.evaluate('document.querySelector(".marca.dato").click()'); time.sleep(1)
    p = pag.evaluate('''() => { const r = document.getElementById('mapa').getBoundingClientRect(); return mapa.queryRenderedFeatures({ layers: ['lugares'] }).filter(f => f.properties.imagen).map(f => { const q = mapa.project(f.geometry.coordinates); return [q.x + r.left, q.y + r.top]; }).find(([x, y]) => document.elementFromPoint(x, y)?.matches('.maplibregl-canvas')) || null; }''')
    if p:
        adb('shell', 'input', 'tap', *pantalla(*p)); time.sleep(4); estado('toque en un pin'); foto('c4-ficha')
    else:
        print('sin pines a la vista')
    print('errores de JavaScript:', errores or 'ninguno')
