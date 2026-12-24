"""Ayuda (pedido 47) con el dedo, en Safari de un simulador de iOS: entrar por /ayuda, abrir un lugar, sumar uno con el pin y volver.

Suma un lugar en la base de prueba: necesita `npx wrangler dev --ip 127.0.0.1 --port 8787`. Ver el principio de ayuda.py.
Uso: uv run ios_ayuda.py <UDID> <nombre> [dirección]
"""
import sys, time, atexit
from ios import Safari
udid, nombre = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'iphone'
url = sys.argv[3] if len(sys.argv) > 3 else 'http://127.0.0.1:8787/'
s = Safari(udid, 'ios'); atexit.register(s.__exit__)
fallas = []


def esperar(que, bien, dato=''):
    print(('bien ' if bien else 'MAL  ') + que + f': {dato}')
    if not bien:
        fallas.append(que)


s.ir(url + 'ayuda'); time.sleep(1)
s.js('localStorage.setItem("aviso-leido", "1"); location.reload()'); time.sleep(2)
s.esperar_mapa(2); s.esperar('ayudas.length > 0', 20)
e = s.js('return [enAyuda, location.pathname, mapa.getLayoutProperty("lugares", "visibility"), mapa.getLayoutProperty("ayuda", "visibility")]')
esperar('/ayuda abre directo, sin los pines de prensa', e == [True, '/ayuda', 'none', 'visible'], e)
s.foto(f'{nombre}-ayuda-1')
print('toque en "Sumar un lugar":', s.tocar('#sumar-lugar')); time.sleep(2.5)
e = s.js('''const r = document.getElementById('pin-fijo').getBoundingClientRect(), m = document.getElementById('mapa').getBoundingClientRect(), c = mapa.project(mapa.getCenter());
  return [poniendo, Math.round(r.left + r.width / 2 - m.left - c.x), Math.round(r.bottom - m.top - c.y)]''')
esperar('la punta del pin marca el centro', e == [True, 0, 0], e)
s.foto(f'{nombre}-ayuda-2-pin')
print('toque en "Es acá":', s.tocar('#es-aca')); time.sleep(1)
s.js('''const f = document.getElementById('form-sumar'); for (const t of ['comida', 'donar']) document.querySelector(`#elegir-tipo [value="${t}"]`).checked = true; f.nombre.value = 'Olla de prueba del iPhone'; f.telefono.value = '0981 000 111'; f.nombre.focus();'''); time.sleep(1)
e = s.js('const r = document.getElementById("sumar").getBoundingClientRect(); return [document.getElementById("sumar").open, Math.round(r.top), Math.round(r.bottom), innerHeight, Math.round(visualViewport.height), Math.round(visualViewport.scale * 100)]')
esperar('el formulario entra en lo que se ve y la página no se acerca', e[0] and e[1] >= -1 and e[2] <= e[4] + 1 and e[5] == 100, e)
s.foto(f'{nombre}-ayuda-3-formulario')
s.js('document.activeElement.blur(); document.getElementById("mandar-lugar").scrollIntoView(); document.getElementById("mandar-lugar").click()')
s.esperar('document.querySelector("#ficha .lugar-ayuda")', 15); time.sleep(1)
e = s.js('return [...document.querySelectorAll("#ficha .accion")].map(a => a.dataset.uso + " " + a.offsetHeight)')
esperar('aparece, con sus tres botones', len(e) == 3 and all(int(x.split()[1]) >= 44 for x in e), e)
s.foto(f'{nombre}-ayuda-4-sumado')
s.js('document.getElementById("ficha").close()')
print('toque en "‹ Volver al río":', s.tocar('#volver-al-rio')); time.sleep(1)
e = s.js('return [enAyuda, location.pathname, mapa.getLayoutProperty("lugares", "visibility"), mapa.getLayoutProperty("ayuda", "visibility")]')
esperar('vuelve al río', e == [False, '/', 'visible', 'none'], e)
s.foto(f'{nombre}-ayuda-5-inicio')
if fallas:
    sys.exit(1)
