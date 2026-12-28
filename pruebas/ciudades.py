"""La lista de ciudades, que se abre desde el nombre de la ciudad en el título (pedido 35).

En teléfonos, teléfono acostado, tableta y computadora comprueba que:
- el título entre en una línea, sin tocar el interruptor 2D/3D ni tapar el asa del tablero;
- el toque abra la lista, se anote para el contador, marque la ciudad actual y ofrezca proponer otra;
- "Cerrar" la cierre y la regla siga andando;
- las cinco ciudades vecinas, que están en el mismo mapa, muevan la cámara sin cargar otra página, y que Asunción traiga de vuelta.
Si el sitio está servido con `wrangler dev`, que `/limpio`, `/villeta` y las otras tres abran el mapa ya ubicado ahí.
Después entra a cada ciudad de la lista, y mira que cargue, que su contador llegue a /uso y que se pueda volver.
    ./correr.sh ciudades.py [dirección]     (sin dirección, http://127.0.0.1:8765/)
"""
import sys

import lab as laboratorio
from lab import TAMANIOS, Lab

if len(sys.argv) > 1:
    laboratorio.URL = sys.argv[1]
TITULO = '''() => {
  const h = document.querySelector('h1'), b = document.getElementById('abrir-ciudades'), r = b.getBoundingClientRect(), a = document.getElementById('asa').getBoundingClientRect();
  const v = document.querySelector('.vista').getBoundingClientRect(), rango = document.createRange(); rango.selectNodeContents(h);
  return { lineas: Math.round(h.getBoundingClientRect().height / parseFloat(getComputedStyle(h).lineHeight)),
    libre: Math.round(v.left - r.right), dedo: Math.round(parseFloat(getComputedStyle(b, '::after').height)), texto: h.textContent.trim(),
    // el asa, que en teléfono queda justo arriba, tiene que recibir sus toques en todo su ancho y su alto
    asa: a.width === 0 || [0.1, 0.5, 0.9].every(x => [0.1, 0.5, 0.95].every(y =>
      document.elementFromPoint(a.left + a.width * x, a.top + a.height * y)?.closest('#asa'))) };
}'''
LISTA = '''() => {
  const d = document.getElementById('ciudades'), r = d.getBoundingClientRect();
  return { abierta: d.open, actual: d.querySelectorAll('[aria-current="page"]').length, otra: !!d.querySelector('a.otra'),
    adentro: r.left >= 0 && r.right <= innerWidth + 1 && r.bottom <= innerHeight + 1, falta_deslizar: d.scrollHeight - d.clientHeight,
    anotado: uso.partes.has('ciudades'), enlaces: [...d.querySelectorAll('.ciudades a:not(.otra, [data-lugar])')].map(a => a.href) };
}'''
# El botón de la ciudad sobre el mapa, con el tablero abajo: que se vea entero, sin tocar los botones del mapa ni meterse debajo del tablero.
BOTON = '''() => {
  const b = $('ciudad-mapa'), r = b.getBoundingClientRect(), t = $('tablero').getBoundingClientRect(), m = document.querySelector('.maplibregl-ctrl-top-right .maplibregl-ctrl-group').getBoundingClientRect();
  return { forma: disposicion(), alto: Math.round(r.height), arriba: Math.round(r.top), hastaLosBotones: Math.round(m.left - r.right), hastaElTablero: Math.round(t.top - r.bottom),
    texto: b.innerText.replace('\\n', ' | '), igual: b.querySelector('strong').textContent === $('abrir-ciudades').textContent,
    recibe: [0.1, 0.5, 0.9].every(x => [0.1, 0.5, 0.9].every(y => document.elementFromPoint(r.left + r.width * x, r.top + r.height * y)?.closest('#ciudad-mapa'))) };
}'''
lab = Lab('ciudades')


def mirar_boton(p, nombre, tocar):
    b = p.evaluate(BOTON)
    if b['forma'] != 'hoja':
        esperar(f'{nombre}: sin botón sobre el mapa, porque el título está siempre', b['alto'] == 0, b)
        return
    bien = lambda b: b['alto'] >= 44 and b['arriba'] >= 8 and b['hastaLosBotones'] >= 6 and b['hastaElTablero'] >= 6 and b['igual'] and b['recibe']
    esperar(f'{nombre}: el botón sobre el mapa', bien(b), b)
    p.evaluate('plegar(true)')
    p.wait_for_timeout(400)
    b = p.evaluate(BOTON)
    esperar(f'{nombre}: y con el tablero achicado', bien(b), b)
    lab.foto(p, f'{nombre}-achicado')
    tocar('#ciudad-mapa')
    esperar(f'{nombre}: abre la lista, y anotado', p.evaluate("$('ciudades').open && uso.partes.has('ciudades-mapa')"))
    p.locator('#ciudades .cerrar button').click()
    p.evaluate('plegar(false)')
    p.wait_for_timeout(400)
fallas = []


# Los pedazos que se ven, sin contar lo que tapa el tablero cuando va abajo: eso no se baja hasta que se achica (`zonas.py` lo prueba).
DESTAPADOS = '''pedazos.filter(p => { if (disposicion() !== 'hoja') return aLaVista(p); const m = $('mapa').getBoundingClientRect(), b = mapa.getBounds();
  return sePisan(p, [[b.getWest(), mapa.unproject([m.width / 2, $('tablero').getBoundingClientRect().top - m.top]).lat], [b.getEast(), b.getNorth()]]); })'''


def esperar(nombre, bien, dato=''):
    print(('bien ' if bien else 'MAL  ') + nombre + f': {dato}')
    if not bien:
        fallas.append(nombre)


def en_el_lugar(p, nombre, lugar, centro):
    """Que la página diga esa ciudad en todos lados y que el mapa la tenga a la vista, con agua pintada."""
    p.wait_for_timeout(1700)
    p.wait_for_function(f'({DESTAPADOS}).every(p => p.indices)', timeout=20000)   # cada zona se baja recién al acercarse
    lab.esperar_mapa(p, 300)
    d = p.evaluate('''centro => ({ titulo: $('abrir-ciudades').innerText, pestania: document.title, direccion: location.pathname,
      actual: $('ciudades').querySelector('[aria-current]').dataset.lugar, cuantas: $('ciudades').querySelectorAll('[aria-current]').length,
      aLaVista: mapa.getBounds().contains(centro ||= VISTA.center) && (({ x, y }) => { const t = $('tablero').getBoundingClientRect(); const m = $('mapa').getBoundingClientRect(); x += m.left; y += m.top;
        return y > 0 && !(x > t.left && x < t.right && y > t.top && y < t.bottom); })(mapa.project(centro)),
      pintados: (''' + DESTAPADOS + ''').every(p => p.pintado === nivel) })''', centro)
    esperar(f'{nombre}: queda en {lugar or "asuncion"}', d['actual'] == lugar and d['cuantas'] == 1 and d['direccion'] == '/' + lugar and d['titulo'] in d['pestania'] and d['aLaVista'] and d['pintados'], d)


# Un punto que se tiene que ver al ir a cada una: Remanso, Piquete Cué, la punta norte del lago Ypacaraí, el Paseo Costero de San Antonio, la Costanera de Villeta y, en Asunción, el centro de su vista
LUGARES = {'mariano-roque-alonso': [-57.5411, -25.1829], 'limpio': [-57.4910, -25.1012], 'san-bernardino': [-57.3450, -25.2550], 'san-antonio': [-57.5808, -25.4123], 'villeta': [-57.5729, -25.5029], '': None}


def recorrer_el_mapa(p, nombre, tocar):
    p.evaluate('window.__la_misma = true')
    for lugar, centro in LUGARES.items():
        tocar('#abrir-ciudades')
        tocar(f'#ciudades a[data-lugar="{lugar}"]')
        en_el_lugar(p, nombre, lugar, centro)
        t = p.evaluate(TITULO)
        esperar(f'{nombre}: "{lugar or "asuncion"}" entra en el título', t['lineas'] == 1 and t['asa'] and t['libre'] >= 8, t)
        if lugar in ('', 'mariano-roque-alonso'):   # el nombre más corto de probar y el más largo
            mirar_boton(p, f'{nombre} "{lugar or "asuncion"}"', tocar)
        lab.foto(p, f'{nombre}-{lugar or "asuncion"}')
    esperar(f'{nombre}: sin cargar otra página, y anotado', p.evaluate("window.__la_misma === true && ['limpio', 'mariano-roque-alonso', 'san-bernardino', 'san-antonio', 'villeta'].every(c => uso.partes.has(`ciudad-${c}`))"))


def mirar(p, nombre, tocar):
    t = p.evaluate(TITULO)
    esperar(f'{nombre}: el título en una línea, sin tocar el 2D/3D ni tapar el asa', t['lineas'] == 1 and t['asa'] and t['libre'] >= 8 and t['dedo'] >= 40, t)
    tocar('#abrir-ciudades')
    p.wait_for_selector('#ciudades[open]')
    p.wait_for_timeout(300)
    lista = p.evaluate(LISTA)
    esperar(f'{nombre}: la lista', all(lista[k] for k in ('abierta', 'otra', 'adentro', 'anotado')) and lista['actual'] == 1, lista)
    lab.foto(p, f'{nombre}-lista')
    return lista['enlaces']


enlaces = []
for tamanio in ('tel-chico', 'tel', 'tel-alto', 'tel-apaisado', 'tableta-chica', 'ipad', 'portatil', 'escritorio'):
    p = lab.abrir(tamanio)
    enlaces = mirar(p, tamanio, p.tap if TAMANIOS[tamanio][3] else p.click)
    p.locator('#ciudades .cerrar button').click()
    p.evaluate("elegir(3, 'regla')")
    esperar(f'{tamanio}: cierra y la regla anda', not p.evaluate("document.getElementById('ciudades').open") and p.inner_text('#nivel') == '3,00', p.inner_text('#nivel'))
    recorrer_el_mapa(p, tamanio, p.tap if TAMANIOS[tamanio][3] else p.click)
    p.context.close()

principal = laboratorio.URL
con_direcciones = lab.navegador.new_context().request.get(principal + 'limpio').status == 200
print('\ndirecciones de las ciudades vecinas:', 'se prueban' if con_direcciones else 'NO se prueban, este servidor no las tiene (usar wrangler dev)')
for tamanio in ('tel', 'escritorio') if con_direcciones else ():
    for lugar in filter(None, LUGARES):
        laboratorio.URL = principal + lugar
        p = lab.abrir(tamanio)
        en_el_lugar(p, f'{tamanio} /{lugar}', lugar, LUGARES[lugar])
        p.context.close()
laboratorio.URL = principal

print(f'\notras ciudades en la lista: {enlaces or "ninguna"}')
for direccion in enlaces:
    for tamanio in ('tel-chico', 'escritorio'):
        p = lab.abrir(tamanio)
        principal = p.url
        tocar = p.tap if TAMANIOS[tamanio][3] else p.click
        tocar('#abrir-ciudades')
        p.locator(f'#ciudades a[href="{direccion.removeprefix(principal)}"]').click()
        p.wait_for_url(direccion)
        if p.locator('#bienvenida').is_visible():   # cada ciudad tiene su propio aviso inicial
            p.click('#entendido')
        lab.esperar_mapa(p)
        nombre = f"{tamanio} {direccion.removeprefix(principal)}"
        vuelta = mirar(p, nombre, tocar)
        # http no cuenta: se prende a mano, como en uso.py, y se mira a dónde va el envío
        with p.expect_response(lambda r: r.url.endswith('/uso')) as r:
            p.evaluate("contarUso = true; mandarUso({ type: 'pagehide' })")
        esperar(f'{nombre}: el contador contesta', r.value.status == 204 and r.value.url == principal + 'uso', (r.value.status, r.value.url))
        p.locator('#ciudades .ciudades a:not(.otra):not([aria-current])').first.click()
        p.wait_for_url(vuelta[0])
        esperar(f'{nombre}: vuelve a la principal', p.url == principal, p.url)
        p.context.close()
lab.cerrar()
print('fallas:', fallas or 'ninguna')
sys.exit(bool(fallas or lab.errores))
