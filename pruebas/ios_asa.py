"""El asa del tablero (toque y arrastre) y la regla, con el dedo, en Safari de un simulador de iOS. Uso: ios_asa.py <UDID>."""
import sys, time, atexit
from ios import Safari
udid = sys.argv[1]
s = Safari(udid, 'ios'); atexit.register(s.__exit__)
s.ir('http://127.0.0.1:8765/'); time.sleep(1)
s.js('localStorage.setItem("aviso-leido", "1"); location.reload()'); time.sleep(2)
s.esperar_mapa(2)
E = 'const t = document.getElementById("tablero"); return [t.classList.contains("plegado"), t.offsetHeight, mapa.getPadding().bottom, scrollY]'
print('inicio            ', s.js(E))
s.tocar('#asa'); time.sleep(1.5); print('toque en el asa   ', s.js(E)); s.foto('mini-2-achicado')
s.tocar('#asa'); time.sleep(1.5); print('otro toque        ', s.js(E))
c = s.js('const r = document.getElementById("asa").getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]')
s.arrastrar(c[0], c[1], c[0], c[1] + 70, 400); time.sleep(1.5); print('arrastre hacia abajo', s.js(E))
c = s.js('const r = document.getElementById("asa").getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]')
s.arrastrar(c[0], c[1], c[0], c[1] - 70, 400); time.sleep(1.5); print('arrastre hacia arriba', s.js(E))
# la regla del nivel, con el dedo
r = s.js('const r = document.getElementById("regla").getBoundingClientRect(); return [r.x, r.y, r.width, r.height, +getComputedStyle(document.getElementById("regla")).getPropertyValue("--valor")]')
x0 = r[0] + 15 + r[4] * (r[2] - 30)
s.arrastrar(x0, r[1] + r[3] / 2, r[0] + r[2] * 0.25, r[1] + r[3] / 2, 600); time.sleep(1.2)
print('regla arrastrada: nivel', s.js('return nivel'))
