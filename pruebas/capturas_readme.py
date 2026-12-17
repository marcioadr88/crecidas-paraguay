"""Las seis capturas del README."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from lab import Lab
lab = Lab('readme')
PIN = '''(lugar) => { const f = mapa.queryRenderedFeatures({ layers: ['lugares'] }).find(f => f.properties.imagen && f.properties.lugar.includes(lugar)); if (!f) return null;
  const q = mapa.project(f.geometry.coordinates), r = document.getElementById('mapa').getBoundingClientRect(); return [q.x + r.left, q.y + r.top]; }'''
p = lab.abrir('escritorio'); lab.esperar_mapa(p, 1500); lab.foto(p, 'captura')
p.evaluate('elegir(3)'); lab.esperar_mapa(p, 1200); lab.foto(p, 'captura-normal')
p.evaluate('marcas.find(m => m.titulo === "Última foto satelital").boton.click()'); p.wait_for_timeout(400)
p.evaluate('''() => { const o = document.getElementById('opacidad'); o.value = 0.6; o.dispatchEvent(new Event('input', { bubbles: true })); }''')
p.wait_for_function('enMapa !== "" && opacidad > 0.5', timeout=60000); lab.esperar_mapa(p, 2500); lab.foto(p, 'captura-foto')
p.evaluate('marcas.find(m => m.titulo === "Crecida de 2014").boton.click()'); lab.esperar_mapa(p, 1200)   # los pines de 2014
print('campos de un lugar:', p.evaluate('''() => Object.keys(mapa.queryRenderedFeatures({ layers: ['lugares'] })[0].properties)'''))
punto = p.evaluate(PIN, 'Club Oriental')
print('pin del Club Oriental:', punto)
p.mouse.click(punto[0], punto[1]); p.wait_for_selector('.maplibregl-popup'); p.wait_for_timeout(4000); lab.foto(p, 'captura-prensa')
p.context.close()
p = lab.abrir('tel-alto'); lab.esperar_mapa(p, 1500); lab.foto(p, 'captura-telefono')
print('teléfono:', p.evaluate('[innerWidth, innerHeight, devicePixelRatio]'))
# "Cómo subió el río", quieto en un día de en medio de la subida.
p.evaluate("document.querySelector('.marca.entrada').click()")
p.wait_for_function('() => !reproduciendo', timeout=30000, polling=200)
p.evaluate('irA(Math.round((subida.length - 1) / 2))'); lab.esperar_mapa(p, 1500); lab.foto(p, 'captura-subida')
print('subida, día de en medio:', p.evaluate('[subida[diaElegido].fecha, subida[diaElegido].nivel]'))
p.context.close(); lab.cerrar()
