"""El enlace "Acerca de" del aviso y su hoja (pedido 27).

En teléfonos, teléfono acostado, tableta y computadora comprueba que:
- los dos enlaces del aviso queden en la misma línea, a la vista, sin pisarse sus zonas para el dedo (8 px de cada lado);
- "Acerca de" abra su hoja, con los enlaces del autor, del repositorio y para colaborar, y que "Cerrar" la cierre;
- en teléfono la hoja suba desde abajo, a todo el ancho, como "Cómo se calcula";
- el toque se anote para el contador de uso;
- "Quién lo hizo" ya no esté al final de "Cómo se calcula".
Dice además cuánto hay que deslizar la hoja para leerla entera en cada tamaño.
"""
import sys

from lab import TAMANIOS, Lab

REPO = 'https://github.com/marcioadr88/crecidas-paraguay'
ENLACES = {
    'enlace-x': 'https://x.com/warxio_',
    'enlace-repo': REPO,
    # Formularios de Google, que no piden cuenta ("me arrepentí, que sea un form de google y ya"). Los de GitHub quedan en CONTRIBUTING.md.
    'enlace-aviso': 'https://forms.gle/edvD6J69rE9WjJDM8',
    'enlace-ciudad': 'https://forms.gle/AEhRvMN3qkUspbpE6',
    'enlace-pasos': REPO + '/blob/main/docs/otra-ciudad.md',
}
AVISO = '''() => {
  const a = document.getElementById('abrir-info').getBoundingClientRect(), b = document.getElementById('abrir-acerca').getBoundingClientRect();
  return { misma_linea: Math.abs(a.top - b.top) < 2, separacion: Math.round(b.left - a.right), a_la_vista: b.right <= innerWidth && b.bottom <= innerHeight,
    alto_del_aviso: Math.round(document.querySelector('.aviso').getBoundingClientRect().height) };
}'''
HOJA = '''() => {
  const d = document.getElementById('acerca'), r = d.getBoundingClientRect();
  return { abierta: d.open, titulo: d.querySelector('h2').textContent, abajo: Math.round(r.bottom), ancho: Math.round(r.width),
    alto_hoja: Math.round(r.height), falta_deslizar: d.scrollHeight - d.clientHeight, ventana: [innerWidth, innerHeight],
    enlaces: Object.fromEntries([...d.querySelectorAll('a[data-uso]')].map(a => [a.dataset.uso, a.href])),
    anotado: uso.partes.has('acerca-de'),
    quien_en_info: [...document.querySelectorAll('#info h3')].some(h => /Quién lo hizo/.test(h.textContent)) };
}'''

lab = Lab('acerca')
fallas = []


def esperar(nombre, bien, dato=''):
    print(('bien ' if bien else 'MAL  ') + nombre + ('' if bien else f': {dato}'))
    if not bien:
        fallas.append(nombre)


for tamanio in ('tel-chico', 'tel-se', 'tel', 'tel-alto', 'tel-apaisado', 'tableta-chica', 'escritorio'):
    p = lab.abrir(tamanio)
    tocar = p.tap if TAMANIOS[tamanio][3] else p.click
    aviso = p.evaluate(AVISO)
    esperar(f'{tamanio}: los dos enlaces juntos, a la vista y sin pisarse',
            aviso['misma_linea'] and aviso['a_la_vista'] and aviso['separacion'] >= 16, aviso)
    tocar('#abrir-acerca')
    p.wait_for_selector('#acerca[open]')
    p.wait_for_timeout(300)
    hoja = p.evaluate(HOJA)
    esperar(f'{tamanio}: abre "Acerca de"', hoja['abierta'] and hoja['titulo'] == 'Acerca de', hoja)
    esperar(f'{tamanio}: con los cinco enlaces', hoja['enlaces'] == ENLACES, hoja['enlaces'])
    esperar(f'{tamanio}: el toque se anota', hoja['anotado'])
    ancho, alto = hoja['ventana']
    if ancho < 600:
        esperar(f'{tamanio}: sube desde abajo, a todo el ancho', (hoja['abajo'], hoja['ancho']) == (alto, ancho), hoja)
    esperar(f'{tamanio}: "Quién lo hizo" ya no está en "Cómo se calcula"', not hoja['quien_en_info'])
    print(f'      aviso de {aviso["alto_del_aviso"]} px; hoja de {hoja["alto_hoja"]} px en una ventana de {alto};',
          f'falta deslizar {hoja["falta_deslizar"]} px' if hoja['falta_deslizar'] > 0 else 'entra entera')
    lab.foto(p, tamanio)
    tocar('#acerca .cerrar .boton')
    p.wait_for_timeout(300)
    esperar(f'{tamanio}: "Cerrar" la cierra', not p.evaluate("document.getElementById('acerca').open"))

print('errores de JavaScript:', lab.errores or 'ninguno')
lab.cerrar()
if fallas or lab.errores:
    sys.exit(1)
print('todo bien')
