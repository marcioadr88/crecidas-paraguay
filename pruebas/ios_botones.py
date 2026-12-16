"""Los botones de acercar y alejar, con el dedo, en Safari de un simulador de iOS. Uso: ios_botones.py <UDID> <nombre>."""
import sys, time, atexit
from ios import Safari
udid, nombre = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'iphone'
s = Safari(udid, 'ios'); atexit.register(s.__exit__)
s.ir('http://127.0.0.1:8765/'); time.sleep(1)
s.js('localStorage.setItem("aviso-leido", "1"); location.reload()'); time.sleep(2)
s.esperar_mapa(2)
CAMARA = 'return [+mapa.getZoom().toFixed(2), +mapa.getBearing().toFixed(1), +mapa.getPitch().toFixed(1), scrollY]'


def quieto():
    time.sleep(0.3); s.esperar('!mapa.isMoving()', 20); time.sleep(0.5)


print('ventana', s.js('return [innerWidth, innerHeight, disposicion()]'))
print('botones', s.js('return [...document.querySelectorAll(".maplibregl-ctrl-top-right button")].map(b => { const r = b.getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; })'))
print('inicio [zoom, rumbo, inclinación, corrimiento]', s.js(CAMARA), '· arranca en', s.js('return document.getElementById("ver-3d").checked ? "3D" : "2D"'), '· relieve', s.js('return !!mapa.getTerrain()')); s.foto(f'{nombre}-botones-0')
print(s.tocar('.maplibregl-ctrl-zoom-in')); quieto(); print('botón +          ', s.js(CAMARA))
print(s.tocar('.maplibregl-ctrl-zoom-in')); quieto(); print('botón + otra vez ', s.js(CAMARA)); s.foto(f'{nombre}-botones-1-acercado')
print(s.tocar('.maplibregl-ctrl-zoom-out')); quieto(); print('botón −          ', s.js(CAMARA))
# el teléfono arranca en 2D: el primer toque en el interruptor lo pasa a 3D y el segundo lo devuelve
EN = 'return document.getElementById("ver-3d").checked ? "3D" : "2D"'
print(s.tocar('.vista')); time.sleep(2.5); s.esperar_mapa(1); print('interruptor →', s.js(EN), s.js(CAMARA))
print(s.tocar('.maplibregl-ctrl-zoom-out')); quieto(); print('ahí, botón −     ', s.js(CAMARA)); s.foto(f'{nombre}-botones-2-interruptor')
print(s.tocar('.vista')); time.sleep(2.5); s.esperar_mapa(1); print('interruptor →', s.js(EN), s.js(CAMARA))
print('selección de texto:', repr(s.js('return String(getSelection())')))
