"""Los estados que no salen solos: tablero achicado, 2D, ventanas y globo de prensa."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from lab import Lab

carpeta = sys.argv[1] if len(sys.argv) > 1 else 'gestos'
lab = Lab(carpeta)
ESTADO = '''() => ({ forma: disposicion(), plegado: document.getElementById('tablero').classList.contains('plegado'), alto: document.getElementById('tablero').offsetHeight,
  en3d: document.getElementById('ver-3d').checked, pitch: +mapa.getPitch().toFixed(1), rumbo: +mapa.getBearing().toFixed(1), tope: mapa.getMaxPitch(), relieve: !!mapa.getTerrain(),
  edificios: mapa.getLayer('building-3d') ? mapa.getLayoutProperty('building-3d', 'visibility') : null, margen: mapa.getPadding().bottom + '/' + mapa.getPadding().left })'''

# --- teléfono
p = lab.abrir('tel', aviso=True, espera=False)
p.wait_for_selector('#bienvenida[open]')
p.wait_for_timeout(1200)
lab.foto(p, 'tel-0-bienvenida')
p.click('#entendido')
lab.esperar_mapa(p)
print('tel inicio   ', p.evaluate(ESTADO))
p.tap('#asa'); p.wait_for_timeout(500); lab.esperar_mapa(p, 400)
print('tel achicado ', p.evaluate(ESTADO)); lab.foto(p, 'tel-1-achicado')
p.tap('#asa'); p.wait_for_timeout(300)
print('tel agrandado', p.evaluate(ESTADO))
# el interruptor 2D/3D: en teléfono arranca en 2D, así que el primer toque lo pasa a 3D y el segundo lo devuelve
p.tap('.vista'); p.wait_for_timeout(1500); lab.esperar_mapa(p, 500)
print('tel un toque en 2D/3D  ', p.evaluate(ESTADO)); lab.foto(p, 'tel-2-interruptor')
p.tap('.vista'); p.wait_for_timeout(1500); lab.esperar_mapa(p, 500)
print('tel otro toque en 2D/3D', p.evaluate(ESTADO))
p.tap('#abrir-info'); p.wait_for_timeout(500); lab.foto(p, 'tel-3-info')
p.evaluate("document.getElementById('zonas').scrollIntoView({block: 'center'})"); p.wait_for_timeout(300); lab.foto(p, 'tel-4-info-zonas')
p.evaluate("document.getElementById('info').close()")
# un pin con foto: se abre en la hoja
p.evaluate('document.querySelector(".marca.dato").click()'); lab.esperar_mapa(p, 500)
punto = p.evaluate('''() => { const r = document.getElementById('mapa').getBoundingClientRect(); return mapa.queryRenderedFeatures({ layers: ['lugares'] }).filter(f => f.properties.imagen).map(f => { const q = mapa.project(f.geometry.coordinates); return [q.x + r.left, q.y + r.top]; }).find(([x, y]) => document.elementFromPoint(x, y)?.matches('.maplibregl-canvas')); }''')
p.touchscreen.tap(punto[0], punto[1]); p.wait_for_selector('#ficha[open]'); p.wait_for_timeout(2500); lab.foto(p, 'tel-5-ficha')
p.context.close()

# --- escritorio
p = lab.abrir('escritorio')
p.evaluate('document.querySelector(".marca.dato").click()'); lab.esperar_mapa(p, 500)
punto = p.evaluate('''() => { const r = document.getElementById('mapa').getBoundingClientRect(); return mapa.queryRenderedFeatures({ layers: ['lugares'] }).filter(f => f.properties.imagen).map(f => { const q = mapa.project(f.geometry.coordinates); return [q.x + r.left, q.y + r.top]; }).find(([x, y]) => document.elementFromPoint(x, y)?.matches('.maplibregl-canvas')); }''')
p.mouse.click(punto[0], punto[1]); p.wait_for_selector('.maplibregl-popup'); p.wait_for_timeout(3000); lab.foto(p, 'esc-1-globo')
print('globo', p.evaluate('''() => { const r = document.querySelector('.maplibregl-popup').getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; }'''))
p.click('.maplibregl-popup-close-button')
p.click('.vista'); p.wait_for_timeout(1500); lab.esperar_mapa(p, 500)
print('esc 2D', p.evaluate(ESTADO)); lab.foto(p, 'esc-2-2d')
p.click('#abrir-info'); p.wait_for_timeout(500); lab.foto(p, 'esc-3-info')
p.context.close()
lab.cerrar()
