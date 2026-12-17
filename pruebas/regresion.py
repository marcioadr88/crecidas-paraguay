"""Lo que el README dice que se probó, sobre la versión nueva."""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from lab import Lab
lab = Lab('regresion')
p = lab.abrir('escritorio'); lab.esperar_mapa(p)
# las diez marcas, y en las que tienen foto, el control hasta "Foto satelital"
marcas = p.evaluate('''() => [...document.querySelectorAll('.marca:not(.entrada)')].map(b => b.textContent.trim().replace(/\\s+/g, ' '))''')
bien = 0; fotos = []
for i, texto in enumerate(marcas):
    p.locator('.marca:not(.entrada)').nth(i).click(); p.wait_for_timeout(250)
    e = p.evaluate('({ nivel, activa: fotoActiva ? fotoActiva.id || fotoActiva.archivo || true : null, opacidad, apretada: document.querySelector(".marca[aria-pressed=true]")?.textContent.trim().replace(/\\s+/g, " "), mezcla: !document.getElementById("mezcla").hidden })')
    bien += e['apretada'] == texto
    if e['mezcla']:
        p.evaluate('''() => { const o = document.getElementById('opacidad'); o.value = 1; o.dispatchEvent(new Event('input', { bubbles: true })); }''')
        p.wait_for_function('enMapa !== "" && opacidad === 1 && mapa.getLayer("imagen") && mapa.getPaintProperty("imagen", "raster-opacity") === 1', timeout=60000)
        fotos.append(p.evaluate('enMapa'))
print(f'marcas: {bien} de {len(marcas)} quedan apretadas al elegirlas; fotos satelitales cargadas: {len(set(fotos))}', sorted(set(fotos)))
# niveles con su alerta
for n in (1.5, 3, 4.5, 5.5, 9, 12):
    p.evaluate(f'elegir({n})'); p.wait_for_timeout(150)
    print(f'  {n:>4} m →', p.evaluate('[document.getElementById("valor")?.textContent || document.querySelector(".nivel").textContent, document.getElementById("alerta").textContent, document.getElementById("pie").textContent.slice(0, 70)]'))
# teclado: la regla, el control de la foto y el interruptor 2D/3D
p.evaluate('elegir(7.30)'); p.locator('#regla').focus(); p.keyboard.press('ArrowRight'); p.wait_for_timeout(150)
print('teclado en la regla: 7,30 →', p.evaluate('nivel'))
p.evaluate('marcas.find(m => m.titulo === "Crecida de 2014").boton.click()'); p.locator('#opacidad').focus(); p.keyboard.press('ArrowRight'); p.keyboard.press('ArrowRight'); p.wait_for_timeout(300)
print('teclado en el control de la foto: 0 →', p.evaluate('opacidad'))
p.locator('#ver-3d').focus(); p.keyboard.press('Space'); p.wait_for_timeout(1200)
print('barra espaciadora en 2D/3D →', p.evaluate('[document.getElementById("ver-3d").checked, mapa.getPitch(), mapa.getMaxPitch()]'))
p.keyboard.press('Space'); p.wait_for_timeout(1200)
# la regla con arrastre
c = p.locator('#regla').bounding_box(); y = c['y'] + c['height'] / 2
p.mouse.move(c['x'] + c['width'] * 0.5, y); p.mouse.down(); p.mouse.move(c['x'] + c['width'] * 0.2, y, steps=8); p.mouse.up(); p.wait_for_timeout(200)
print('regla arrastrada →', p.evaluate('nivel'))
# las fotos de prensa cargan desde sus sitios
r = p.evaluate('''async () => { const datos = await (await fetch('datos/lugares.geojson')).json(); const con = datos.features.filter(f => f.properties.imagen);
  const res = await Promise.all(con.map(f => new Promise(listo => { const i = new Image(); i.referrerPolicy = 'no-referrer'; i.onload = () => listo(true); i.onerror = () => listo(f.properties.medio); i.src = f.properties.imagen; setTimeout(() => listo('tarda: ' + f.properties.medio), 30000); })));
  return { con_foto: con.length, cargaron: res.filter(x => x === true).length, fallaron: res.filter(x => x !== true) }; }''')
print('fotos de prensa:', json.dumps(r, ensure_ascii=False))
p.context.close()
# enlaces con nivel
for ancla, tam in (('3.00', 'escritorio'), ('7.30', 'tel'), ('12', 'tel')):   # sin el #: lo pone lab.abrir
    q = lab.abrir(tam, ancla=ancla); lab.esperar_mapa(q); print(f'enlace #{ancla} en {tam} → nivel', q.evaluate('nivel')); q.context.close()
# una bajada lenta y una fallida de la foto satelital
for caso in ('lenta', 'fallida'):
    q = lab.abrir('tel', espera=False)
    if caso == 'lenta':
        q.route('**/datos/fotos/*.webp', lambda ruta: (q.wait_for_timeout(2500), ruta.continue_()))
    else:
        q.route('**/datos/fotos/*.webp', lambda ruta: ruta.abort())
    lab.esperar_mapa(q); q.evaluate('marcas.find(m => m.titulo === "Crecida de 2014").boton.click()'); q.wait_for_timeout(300)
    q.evaluate('''() => { const o = document.getElementById('opacidad'); o.value = 0.8; o.dispatchEvent(new Event('input', { bubbles: true })); }''')
    q.wait_for_timeout(700); durante = q.evaluate('document.querySelector("#mezcla span:last-child").textContent')
    q.wait_for_timeout(5000); despues = q.evaluate('[document.querySelector("#mezcla span:last-child").textContent, enMapa, opacidad]')
    print(f'bajada {caso}: cartel durante = "{durante}", después =', despues)
    q.context.close()
# La bajada fallida se cortó a propósito: el aviso de la consola por ese pedido no es una falla de la página.
esperados = [e for e in lab.errores if e.startswith('[tel] consola: Failed to load resource: net::ERR_FAILED')]
lab.errores = [e for e in lab.errores if e not in esperados]
print('avisos de la consola por la bajada cortada a propósito:', len(esperados))
lab.cerrar()
