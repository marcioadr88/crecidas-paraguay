"""La lista de ciudades, que se abre desde el nombre de la ciudad en el título (pedido 35).

En teléfonos, teléfono acostado, tableta y computadora comprueba que:
- el título entre en una línea, sin tocar el interruptor 2D/3D ni tapar el asa del tablero;
- el toque abra la lista, se anote para el contador, marque la ciudad actual y ofrezca proponer otra;
- "Cerrar" la cierre y la regla siga andando.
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
    anotado: uso.partes.has('ciudades'), enlaces: [...d.querySelectorAll('.ciudades a:not(.otra):not([aria-current])')].map(a => a.href) };
}'''
lab = Lab('ciudades')
fallas = []


def esperar(nombre, bien, dato=''):
    print(('bien ' if bien else 'MAL  ') + nombre + f': {dato}')
    if not bien:
        fallas.append(nombre)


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
    p.context.close()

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
