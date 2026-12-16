"""El cartel de carga y el arranque en 2D, en Safari de un simulador de iOS. Uso: ios_carga.py <UDID> <nombre>.

La red del simulador es la de la computadora: la página carga en un segundo y el cartel casi no llega a verse.
Para mirarlo se lo pide a la página con su propia función (avisarCarga) y se saca la captura.
"""
import sys, time, atexit
from ios import Safari
udid, nombre = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'iphone'
s = Safari(udid, 'ios'); atexit.register(s.__exit__)
s.ir('http://127.0.0.1:8765/'); time.sleep(1)
s.js('localStorage.setItem("aviso-leido", "1"); location.reload()'); time.sleep(2)
s.esperar_mapa(2)
CAJA = '''const caja = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map(Math.round); };'''
print('ventana [ancho, alto, disposición, corrimiento]', s.js('return [innerWidth, innerHeight, disposicion(), scrollY]'))
print('arranca en', s.js('return document.getElementById("ver-3d").checked ? "3D" : "2D"'),
      '· [inclinación, rumbo, tope de inclinación]', s.js('return [mapa.getPitch(), mapa.getBearing(), mapa.getMaxPitch()]'),
      '· relieve', s.js('return !!mapa.getTerrain()'),
      '· teselas de relieve pedidas', s.js('return performance.getEntriesByType("resource").filter(r => r.name.includes("mapterhorn")).length'))
print('cartel al terminar de cargar', s.js('const c = document.getElementById("carga"); return [getComputedStyle(c).visibility, document.getElementById("carga-texto").textContent]'))
s.foto(f'{nombre}-carga-0-cargado')
for i, (texto, avance) in enumerate((('Cargando la simulación', 0.4), ('Cargando el relieve', 0.8), ('Cargando la foto', None)), 1):
    s.js('avisarCarga("prueba", arguments[0], arguments[1])', texto, avance); time.sleep(1.6)
    print(f'{texto:24s}', s.js(CAJA + '''const c = document.getElementById("carga"), b = [...document.querySelectorAll(".maplibregl-ctrl-top-right .maplibregl-ctrl")].map(caja), k = caja(c);
      return { cartel: k, visible: getComputedStyle(c).visibility, botones: b, pisa: b.some(o => k[0] < o[2] && o[0] < k[2] && k[1] < o[3] && o[1] < k[3]),
               barra: caja(c.querySelector(".lleno")), riel: caja(c.querySelector(".riel")), animada: getComputedStyle(c.querySelector(".lleno")).animationName };'''))
    s.foto(f'{nombre}-carga-{i}')
s.js('terminarCarga("prueba")'); time.sleep(1)
print('al terminar', s.js('const c = document.getElementById("carga"); return [getComputedStyle(c).visibility, cargas.size, scrollY]'))
# pasar a 3D con el dedo: baja el relieve
print(s.tocar('.vista')); time.sleep(3); s.esperar_mapa(1)
print('después de un toque en el interruptor:', s.js('return document.getElementById("ver-3d").checked ? "3D" : "2D"'),
      s.js('return [mapa.getPitch(), mapa.getBearing(), !!mapa.getTerrain(), scrollY]'),
      '· teselas de relieve pedidas', s.js('return performance.getEntriesByType("resource").filter(r => r.name.includes("mapterhorn")).length'),
      '· cartel', s.js('return getComputedStyle(document.getElementById("carga")).visibility'))
s.foto(f'{nombre}-carga-4-en-3d')
