"""El contador de uso (pedido 26): qué anota la página, qué manda y si el Worker de `servidor/uso.js` lo acepta.

Necesita la página servida como en Cloudflare, con el Worker, desde la carpeta del proyecto:
    npx wrangler dev --ip 127.0.0.1 --port 8787

En la computadora la página no cuenta, porque va por http: el guion prende `contarUso` a mano. Para hacer como que la pestaña
quedó atrás, cambia `document.visibilityState` y avisa el cambio. Lo que la página manda se anota al pasar por
`navigator.sendBeacon` y se le vuelve a mandar al Worker, que tiene que contestar 204.
"""
import json, sys, pathlib, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lab as laboratorio
from lab import Lab

SITIO = 'http://127.0.0.1:8787/'
laboratorio.URL = SITIO
lab = Lab(sys.argv[1] if len(sys.argv) > 1 else 'uso')
fallas = []

ANOTAR_ENVIOS = '''(() => {
  window.__envios = [];
  const original = navigator.sendBeacon.bind(navigator);
  navigator.sendBeacon = (direccion, cuerpo) => { window.__envios.push([direccion, cuerpo]); return original(direccion, cuerpo); };
})()'''
QUEDA_ATRAS = '''() => {
  Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true });
  document.dispatchEvent(new Event('visibilitychange'));
  Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true });
}'''
PUNTO_CON_FOTO = '''() => { const r = document.getElementById('mapa').getBoundingClientRect(); return mapa.queryRenderedFeatures({ layers: ['lugares'] }).filter(f => f.properties.imagen).map(f => { const q = mapa.project(f.geometry.coordinates); return [q.x + r.left, q.y + r.top]; }).find(([x, y]) => document.elementFromPoint(x, y)?.matches('.maplibregl-canvas')); }'''


def dedos(p, pasos_de_puntos, pausa=30):
    """Toques de varios dedos por el protocolo de depuración, como en acercar.py: para el navegador son toques de verdad."""
    cdp = p.context.new_cdp_session(p)
    for i, puntos in enumerate(pasos_de_puntos):
        tipo = 'touchStart' if i == 0 else 'touchMove'
        cdp.send('Input.dispatchTouchEvent', {'type': tipo, 'touchPoints': [{'x': x, 'y': y, 'id': n} for n, (x, y) in enumerate(puntos)]})
        p.wait_for_timeout(pausa)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    cdp.detach()


def abrir(tamanio, **extra):
    return lab.abrir(tamanio, antes=lambda p: p.add_init_script(ANOTAR_ENVIOS), **extra)


def envios(p):
    return [(d, json.loads(c)) for d, c in p.evaluate('window.__envios')]


def marca(p, titulo):
    p.evaluate("t => [...document.querySelectorAll('.marca')].find(b => b.textContent.includes(t)).click()", titulo)
    lab.esperar_mapa(p, 300)


def esperar(nombre, condicion, detalle=''):
    print(('bien ' if condicion else 'MAL  ') + nombre + (f': {detalle}' if detalle else ''))
    if not condicion:
        fallas.append(nombre)


def al_worker(cuerpo):
    pedido = urllib.request.Request(SITIO + 'uso', data=json.dumps(cuerpo).encode(), method='POST')
    try:
        with urllib.request.urlopen(pedido) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


# --- teléfono, primera vez en este navegador
p = abrir('tel', aviso=True)
p.evaluate("document.getElementById('bienvenida').close()")
p.evaluate(QUEDA_ATRAS)
esperar('en http no manda nada', envios(p) == [], envios(p))
p.evaluate('contarUso = true')
p.focus('#regla'); p.keyboard.press('ArrowRight'); lab.esperar_mapa(p, 200)
marca(p, 'Crecida de 2014')
p.focus('#opacidad'); p.keyboard.press('ArrowRight'); p.wait_for_timeout(300)
p.tap('.vista'); p.wait_for_timeout(1500); lab.esperar_mapa(p, 300)
p.tap('.maplibregl-ctrl-zoom-in'); lab.esperar_mapa(p, 300)
p.tap('#abrir-info'); p.wait_for_timeout(300); p.evaluate("document.getElementById('info').close()")
p.tap('#abrir-acerca'); p.wait_for_timeout(300); p.evaluate("document.getElementById('acerca').close()")
p.tap('#asa'); p.wait_for_timeout(400); p.tap('#asa'); p.wait_for_timeout(400)
marca(p, 'Hoy')
x, y = p.evaluate(PUNTO_CON_FOTO)
p.touchscreen.tap(x, y); p.wait_for_selector('#ficha[open]')
# El enlace a la nota abre el sitio del medio: acá se anota el toque y no se sale de la página.
p.evaluate("(() => { const a = document.querySelector('#ficha a[data-uso]'); a.addEventListener('click', e => e.preventDefault(), { once: true }); a.click(); })()")
p.evaluate("document.getElementById('ficha').close()")
p.evaluate(QUEDA_ATRAS)
lista = envios(p)
esperar('un envío al quedar atrás', len(lista) == 1, len(lista))
direccion, primero = lista[0]
esperado = {'primera-vez', 'regla', 'marca', 'foto-satelital', 'paso-a-3d', 'acercar', 'como-se-calcula', 'acerca-de', 'asa', 'lugar', 'nota-de-prensa'}
esperar('va a /uso', direccion == 'uso', direccion)
esperar('las partes que se usaron', set(primero['partes']) == esperado, sorted(set(primero['partes']) ^ esperado))
esperar('las marcas que se tocaron', primero['marcas'] == ['Crecida de 2014', 'Hoy'], primero['marcas'])
esperar('primer envío, teléfono en 2D', (primero['primera'], primero['modo'], primero['disposicion'], primero['peso']) == (1, '2d', 'hoja', 2), primero)
esperar('cuándo se vio el agua y el mapa entero', 0 < primero['agua'] <= primero['completo'] < 60, (primero['agua'], primero['completo']))
p.evaluate(QUEDA_ATRAS)
esperar('sin nada nuevo no manda otra vez', len(envios(p)) == 1, len(envios(p)))
p.tap('.maplibregl-ctrl-zoom-out'); lab.esperar_mapa(p, 300)
x, y = p.evaluate("[innerWidth / 2, document.getElementById('tablero').getBoundingClientRect().top / 2]")
dedos(p, [[(x - d / 2, y), (x + d / 2, y)] for d in range(60, 200, 10)]); lab.esperar_mapa(p, 300)
p.evaluate(QUEDA_ATRAS)
segundo = envios(p)[-1][1]
esperar('después manda solo lo nuevo', (len(envios(p)), segundo['primera'], sorted(segundo['partes']), segundo['marcas']) == (2, 0, ['alejar', 'zoom-con-gestos'], []), segundo)
for nombre, cuerpo in (('el primer envío', primero), ('el segundo', segundo)):
    estado = al_worker(cuerpo)
    esperar(f'el Worker acepta {nombre}', estado == 204, estado)

# --- computadora, con un enlace con nivel
p = abrir('escritorio', ancla='3.00')
p.evaluate('contarUso = true')
caja = p.locator('#mapa').bounding_box()
cx, cy = caja['x'] + caja['width'] * 0.7, caja['y'] + caja['height'] * 0.5
p.mouse.move(cx, cy); p.mouse.down(); p.mouse.move(cx - 80, cy + 30, steps=8); p.mouse.up(); lab.esperar_mapa(p, 300)
p.mouse.wheel(0, -300); p.wait_for_timeout(800); lab.esperar_mapa(p, 300)
p.evaluate(QUEDA_ATRAS)
tercero = envios(p)[-1][1]
esperado = {'enlace-con-nivel', 'mover-mapa', 'zoom-con-gestos'}
esperar('computadora: partes', set(tercero['partes']) == esperado, sorted(set(tercero['partes']) ^ esperado))
esperar('computadora: 3D y tarjeta', (tercero['modo'], tercero['disposicion']) == ('3d', 'tarjeta'), tercero)
estado = al_worker(tercero)
esperar('el Worker acepta el de la computadora', estado == 204, estado)

# --- una pestaña abierta de fondo: cuenta la visita, pero no sus tiempos de carga
def de_fondo(p):
    p.add_init_script(ANOTAR_ENVIOS)
    p.add_init_script("Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })")
p = lab.abrir('tel', antes=de_fondo, espera=False)
p.wait_for_function('typeof uso !== "undefined"')
p.evaluate("Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true }); contarUso = true")
lab.esperar_mapa(p, 300)
p.evaluate(QUEDA_ATRAS)
cuarto = envios(p)[-1][1]
esperar('de fondo: se anota y va sin tiempos', ('abierta-de-fondo' in cuarto['partes'], cuarto['agua'], cuarto['completo']) == (True, 0, 0), cuarto)
estado = al_worker(cuarto)
esperar('el Worker acepta el de fondo', estado == 204, estado)

lab.cerrar()
print('todo bien' if not fallas else f'FALLARON {len(fallas)}: {fallas}')
sys.exit(1 if fallas else 0)
