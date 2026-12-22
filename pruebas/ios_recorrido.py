"""Recorrido táctil en Safari de un simulador de iOS: aviso, asa, 2D/3D, hoja de explicación y un pin con foto.
Uso: ios_recorrido.py <UDID del simulador> <nombre para las capturas>. Necesita `safaridriver -p 4723` corriendo."""
import sys, time, atexit, subprocess
from ios import Safari
udid, nombre = sys.argv[1], sys.argv[2]
s = Safari(udid, 'ios'); atexit.register(s.__exit__)
def franja(n):
    """Colores de la columna x=900 px, de arriba hacia abajo: los primeros seis caen detrás de la hora."""
    ruta = s.foto(f'{nombre}-{n}')
    r = subprocess.run(['magick', str(ruta), '-crop', '1x200+900+0', '+repage', '-depth', '8', 'txt:-'], capture_output=True, text=True)
    filas = [l.split()[2] for l in r.stdout.splitlines()[1:]]
    return ' '.join(filas[i][:7] for i in range(10, 200, 24))
ESTADO = '''const t = document.getElementById('tablero'), r = t.getBoundingClientRect(), m = document.getElementById('mapa').getBoundingClientRect();
  return { forma: disposicion(), plegado: t.classList.contains('plegado'), tablero: [Math.round(r.y), Math.round(r.height)], ventana: [innerWidth, innerHeight], scrollY, mapa: [m.top, m.height],
    en3d: document.getElementById('ver-3d').checked, pitch: +mapa.getPitch().toFixed(1), tope: mapa.getMaxPitch(), nivel, opacidad, margen: mapa.getPadding().top + '/' + mapa.getPadding().bottom };'''
s.ir('http://127.0.0.1:8765/'); time.sleep(1)
s.js('localStorage.removeItem("aviso-leido"); location.reload()'); time.sleep(2)
s.esperar('document.getElementById("bienvenida").open', 30); time.sleep(4)
print('aviso abierto   ', franja('0-aviso'))
print('  toque en Entendido:', s.tocar('#entendido')); time.sleep(1.5)
print('  aviso abierto:', s.js('return document.getElementById("bienvenida").open'), '| página:', s.js('return location.host'))
s.esperar_mapa(3)
print('normal          ', franja('1-normal')); print('  ', s.js(ESTADO))
print('  toque en el asa:', s.tocar('#asa')); time.sleep(1.5)
print('achicado        ', franja('2-achicado')); print('  ', s.js(ESTADO))
print('  toque en el asa:', s.tocar('#asa')); time.sleep(1.2); print('  ', s.js(ESTADO))
print('  toque en 2D/3D:', s.tocar('.vista')); time.sleep(2.5); s.esperar_mapa(1.5)
print('2D              ', franja('3-2d')); print('  ', s.js(ESTADO))
print('  toque en 2D/3D:', s.tocar('.vista')); time.sleep(2.5); s.esperar_mapa(1.5); print('  ', s.js(ESTADO))
print('  Cómo se calcula:', s.tocar('#abrir-info')); time.sleep(2)
print('info abierta    ', franja('4-info'))
s.js('document.getElementById("info").close()'); time.sleep(2)
print('info cerrada    ', franja('5-info-cerrada'))
s.js('document.querySelector(".marca.dato").click()'); s.esperar_mapa(1.5)
punto = s.js('''const r = document.getElementById('mapa').getBoundingClientRect(); return mapa.queryRenderedFeatures({ layers: ['lugares'] }).filter(f => f.properties.imagen).map(f => { const q = mapa.project(f.geometry.coordinates); return [q.x + r.left, q.y + r.top]; }).find(([x, y]) => document.elementFromPoint(x, y)?.matches('.maplibregl-canvas'));''')
s.tocar_en(*punto); time.sleep(4)
print('ficha abierta con un toque en el pin:', s.js('return document.getElementById("ficha").open'))
print('ficha abierta   ', franja('6-ficha'))
s.js('document.getElementById("ficha").close()'); time.sleep(2)
print('ficha cerrada   ', franja('7-ficha-cerrada')); print('  ', s.js(ESTADO))
