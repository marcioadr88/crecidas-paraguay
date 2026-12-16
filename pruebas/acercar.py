"""Acercar y alejar el mapa: con los botones, con dos dedos y con la rueda."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from lab import Lab

lab = Lab(sys.argv[1] if len(sys.argv) > 1 else 'acercar')
ZOOM = '+mapa.getZoom().toFixed(2)'
CAMARA = '({ zoom: +mapa.getZoom().toFixed(2), rumbo: +mapa.getBearing().toFixed(1), pitch: +mapa.getPitch().toFixed(1) })'


def quieto(p):
    p.wait_for_timeout(150)
    p.wait_for_function('!mapa.isMoving()', timeout=20000)
    p.wait_for_timeout(250)


def dedos(p, pasos_de_puntos, pausa=30):
    """Toques de varios dedos por el protocolo de depuración: para el navegador son toques de verdad."""
    cdp = p.context.new_cdp_session(p)
    for i, puntos in enumerate(pasos_de_puntos):
        tipo = 'touchStart' if i == 0 else 'touchMove'
        cdp.send('Input.dispatchTouchEvent', {'type': tipo, 'touchPoints': [{'x': x, 'y': y, 'id': n} for n, (x, y) in enumerate(puntos)]})
        p.wait_for_timeout(pausa)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    cdp.detach()


def pellizco(p, desde, hasta, pasos=14):
    """Dos dedos en horizontal, en el medio del mapa que queda a la vista: se separan (acerca) o se juntan (aleja)."""
    x, y = p.evaluate('''() => { const t = document.getElementById('tablero').getBoundingClientRect();
      return disposicion() === 'hoja' ? [innerWidth / 2, t.top / 2] : [(t.right + innerWidth) / 2, innerHeight / 2]; }''')
    dedos(p, [[(x - d / 2, y), (x + d / 2, y)] for d in (desde + (hasta - desde) * i / pasos for i in range(pasos + 1))])


# --- teléfono, con el dedo
p = lab.abrir('tel')
print('tel inicio              ', p.evaluate(CAMARA))
p.tap('.maplibregl-ctrl-zoom-in'); quieto(p); print('tel botón +             ', p.evaluate(ZOOM))
p.tap('.maplibregl-ctrl-zoom-in'); quieto(p); print('tel botón + otra vez    ', p.evaluate(ZOOM))
p.tap('.maplibregl-ctrl-zoom-out'); quieto(p); print('tel botón −             ', p.evaluate(ZOOM))
lab.foto(p, 'tel-1-acercado')
pellizco(p, 60, 220); quieto(p); print('tel dos dedos separando ', p.evaluate(ZOOM))
pellizco(p, 220, 60); quieto(p); print('tel dos dedos juntando  ', p.evaluate(ZOOM))
p.evaluate('mapa.rotateTo(40, { duration: 0 })'); quieto(p)
p.tap('.maplibregl-ctrl-compass'); quieto(p); print('tel brújula, tras girar ', p.evaluate(CAMARA))
print('tel sigue en            ', p.evaluate('document.getElementById("ver-3d").checked ? "3D" : "2D"'), '(el teléfono arranca en 2D: todo lo anterior fue con el mapa plano)')
# en el otro modo los botones y los dos dedos andan igual
p.tap('.vista'); p.wait_for_timeout(1500); lab.esperar_mapa(p, 400)
antes = p.evaluate(ZOOM)
p.tap('.maplibregl-ctrl-zoom-out'); quieto(p)
print('tel en', p.evaluate('document.getElementById("ver-3d").checked ? "3D" : "2D"'), '· botón −      ', antes, '→', p.evaluate(CAMARA))
pellizco(p, 220, 60); quieto(p); print('tel ahí, dos dedos      ', p.evaluate(CAMARA))
# con el tablero achicado los botones quedan donde estaban
p.tap('#asa'); p.wait_for_timeout(600); quieto(p)
print('tel achicado, botones   ', p.evaluate('''() => [...document.querySelectorAll('.maplibregl-ctrl-top-right button')].map(b => Math.round(b.getBoundingClientRect().top))'''))
p.context.close()

# --- tableta en vertical, con el dedo
p = lab.abrir('ipad')
antes = p.evaluate(ZOOM)
p.tap('.maplibregl-ctrl-zoom-in'); quieto(p); mas = p.evaluate(ZOOM)
pellizco(p, 100, 300); quieto(p)
print('ipad                    ', antes, '→ botón +', mas, '→ dos dedos', p.evaluate(ZOOM))
p.context.close()

# --- teléfono acostado: los botones van en columna
p = lab.abrir('tel-apaisado')
antes = p.evaluate(ZOOM)
p.tap('.maplibregl-ctrl-zoom-out'); quieto(p); menos = p.evaluate(ZOOM)
pellizco(p, 60, 220); quieto(p)
print('tel acostado            ', antes, '→ botón −', menos, '→ dos dedos', p.evaluate(ZOOM))
lab.foto(p, 'tel-acostado')
p.context.close()

# --- escritorio, con el ratón y con el teclado
p = lab.abrir('escritorio')
antes = p.evaluate(ZOOM)
p.click('.maplibregl-ctrl-zoom-in'); quieto(p); mas = p.evaluate(ZOOM)
p.click('.maplibregl-ctrl-zoom-out'); quieto(p); menos = p.evaluate(ZOOM)
p.mouse.move(1000, 400); p.mouse.wheel(0, -400); quieto(p); rueda = p.evaluate(ZOOM)
p.locator('.maplibregl-ctrl-zoom-out').focus(); p.keyboard.press('Enter'); quieto(p)
print('escritorio              ', antes, '→ botón +', mas, '→ botón −', menos, '→ rueda', rueda, '→ Enter en −', p.evaluate(ZOOM))
p.context.close()
lab.cerrar()
