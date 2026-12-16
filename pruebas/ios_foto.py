"""Una marca con foto satelital y su control, con el dedo, en Safari de un simulador de iOS. Uso: ios_foto.py <UDID> <nombre>."""
import sys, time, atexit, subprocess
from ios import Safari
udid, nombre = sys.argv[1], sys.argv[2]
s = Safari(udid, 'ios'); atexit.register(s.__exit__)
def franja(n):
    ruta = s.foto(f'{nombre}-{n}')
    r = subprocess.run(['magick', str(ruta), '-crop', '1x130+900+0', '+repage', '-depth', '8', 'txt:-'], capture_output=True, text=True)
    filas = [l.split()[2] for l in r.stdout.splitlines()[1:]]
    return ' '.join(filas[i][:7] for i in range(10, 130, 24))
E = 'return { nivel, opacidad, enMapa, scrollY, fila: Math.round(document.getElementById("marcas").scrollLeft), alto: document.getElementById("tablero").offsetHeight, plegado: document.getElementById("tablero").classList.contains("plegado") }'
s.ir('http://127.0.0.1:8765/'); time.sleep(1)
s.js('localStorage.setItem("aviso-leido", "1"); location.reload()'); time.sleep(2); s.esperar_mapa(2)
s.js('marcas.find(m => m.titulo === "Crecida de 2014").boton.click()'); time.sleep(1.2)   # con la marca de 2014 el tablero crece y sus controles quedan al alcance del arnés
print('inicio', s.js(E))
s.js('''const b = [...document.querySelectorAll('.marca')].find(b => b.textContent.includes('2019')); b.scrollIntoView({ inline: 'center', block: 'nearest' }); b.id = 'm2019';'''); time.sleep(0.8)
print('toque en la marca de 2019:', s.tocar('#m2019')); time.sleep(1.5); print('  ', s.js(E))
c = s.js('const r = document.getElementById("opacidad").getBoundingClientRect(); return [r.x + r.width * 0.7, r.y + r.height / 2]')
s.tocar_en(*c); time.sleep(1); s.esperar('enMapa !== ""', 40); s.esperar_mapa(2)
print('control de la foto al 70 %:', s.js(E)); print('  franja de arriba:', franja('9-foto'))
r = s.js('const r = document.getElementById("regla").getBoundingClientRect(); return [r.x, r.y, r.width, r.height, +getComputedStyle(document.getElementById("regla")).getPropertyValue("--valor")]')
x0 = r[0] + 15 + r[4] * (r[2] - 30)
s.arrastrar(x0, r[1] + r[3] / 2, r[0] + r[2] * 0.25, r[1] + r[3] / 2, 600); time.sleep(1.2); print('regla arrastrada:', s.js(E))
print('errores:', s.js('return window.__errores || "sin registro"'))
