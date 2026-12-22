"""El enlace "Novedades" del aviso, su hoja y su punto rojo (pedido 33).

En teléfonos, teléfono acostado, tableta y computadora comprueba que:
- los tres enlaces del aviso queden en la misma línea, a la vista, sin pisarse sus zonas para el dedo (8 px de cada lado);
- quien ya entró antes vea el punto rojo, y que al abrir la hoja el punto se apague y no vuelva al recargar;
- la hoja abra con las fechas de lo más nuevo a lo más viejo, y que "Cerrar" la cierre;
- en teléfono la hoja suba desde abajo, a todo el ancho;
- el toque se anote para el contador de uso, con y sin punto.
Aparte, que quien entra por primera vez no vea el punto y que quien vio una fecha vieja sí lo vea.
Dice además cuánto mide el aviso y cuánto hay que deslizar la hoja en cada tamaño.
"""
import sys

from lab import TAMANIOS, Lab

AVISO = '''() => {
  const ids = ['abrir-info', 'abrir-acerca', 'abrir-novedades'], r = ids.map(i => document.getElementById(i).getBoundingClientRect());
  return { misma_linea: r.every(x => Math.abs(x.top - r[0].top) < 2), separacion: Math.min(r[1].left - r[0].right, r[2].left - r[1].right),
    a_la_vista: r[2].right <= innerWidth && r[2].bottom <= innerHeight,
    alto_del_aviso: Math.round(document.querySelector('.aviso').getBoundingClientRect().height) };
}'''
PUNTO = '''() => getComputedStyle(document.getElementById('abrir-novedades'), '::before').content !== 'none'
  && document.getElementById('abrir-novedades').classList.contains('hay-nuevo')'''
HOJA = '''() => {
  const d = document.getElementById('novedades'), r = d.getBoundingClientRect();
  return { abierta: d.open, titulo: d.querySelector('h2').textContent, abajo: Math.round(r.bottom), ancho: Math.round(r.width),
    alto_hoja: Math.round(r.height), falta_deslizar: d.scrollHeight - d.clientHeight, ventana: [innerWidth, innerHeight],
    fechas: [...d.querySelectorAll('time')].map(t => t.getAttribute('datetime')),
    vistas: localStorage.getItem('novedades-vistas'), anotado: uso.partes.has('novedades'), con_punto: uso.partes.has('novedades-con-punto') };
}'''

lab = Lab('novedades')
fallas = []


def esperar(nombre, bien, dato=''):
    print(('bien ' if bien else 'MAL  ') + nombre + ('' if bien else f': {dato}'))
    if not bien:
        fallas.append(nombre)


for tamanio in ('tel-chico', 'tel-se', 'tel', 'tel-alto', 'tel-apaisado', 'tableta-chica', 'escritorio'):
    p = lab.abrir(tamanio)
    tocar = p.tap if TAMANIOS[tamanio][3] else p.click
    aviso = p.evaluate(AVISO)
    esperar(f'{tamanio}: los tres enlaces juntos, a la vista y sin pisarse',
            aviso['misma_linea'] and aviso['a_la_vista'] and aviso['separacion'] >= 16, aviso)
    esperar(f'{tamanio}: quien ya entró antes ve el punto', p.evaluate(PUNTO))
    lab.foto(p, f'{tamanio}-aviso')
    tocar('#abrir-novedades')
    p.wait_for_selector('#novedades[open]')
    p.wait_for_timeout(300)
    hoja = p.evaluate(HOJA)
    esperar(f'{tamanio}: abre "Novedades"', hoja['abierta'] and hoja['titulo'] == 'Novedades', hoja)
    esperar(f'{tamanio}: fechas de la más nueva a la más vieja',
            len(hoja['fechas']) >= 2 and hoja['fechas'] == sorted(hoja['fechas'], reverse=True), hoja['fechas'])
    esperar(f'{tamanio}: el punto se apaga y queda anotada la fecha', not p.evaluate(PUNTO) and hoja['vistas'] == hoja['fechas'][0], hoja['vistas'])
    esperar(f'{tamanio}: el toque se anota, con el punto prendido', hoja['anotado'] and hoja['con_punto'])
    ancho, alto = hoja['ventana']
    if ancho < 600:
        esperar(f'{tamanio}: sube desde abajo, a todo el ancho', (hoja['abajo'], hoja['ancho']) == (alto, ancho), hoja)
    print(f'      aviso de {aviso["alto_del_aviso"]} px; hoja de {hoja["alto_hoja"]} px en una ventana de {alto};',
          f'falta deslizar {hoja["falta_deslizar"]} px' if hoja['falta_deslizar'] > 0 else 'entra entera')
    lab.foto(p, tamanio)
    tocar('#novedades .cerrar .boton')
    p.wait_for_timeout(300)
    esperar(f'{tamanio}: "Cerrar" la cierra', not p.evaluate("document.getElementById('novedades').open"))
    p.reload()
    lab.esperar_mapa(p, 300)
    esperar(f'{tamanio}: al recargar, el punto no vuelve', not p.evaluate(PUNTO))
    p.context.close()

# Quien entra por primera vez: para esa persona todo es nuevo, y ya tiene el aviso inicial.
p = lab.abrir('tel', aviso=True)
esperar('primera vez: sin punto, con la fecha anotada',
        not p.evaluate(PUNTO) and p.evaluate("localStorage.getItem('novedades-vistas')") == p.evaluate(
            "document.querySelector('#novedades time').getAttribute('datetime')"))
p.context.close()

# Quien vio la hoja cuando la última fecha era otra, más vieja.
p = lab.abrir('tel', antes=lambda pagina: pagina.context.add_init_script(
    "if (!sessionStorage.getItem('ya')) { localStorage.setItem('novedades-vistas', '2026-12-16'); sessionStorage.setItem('ya', '1'); }"))
esperar('vio una fecha vieja: ve el punto', p.evaluate(PUNTO))
p.context.close()

print('errores de JavaScript:', lab.errores or 'ninguno')
lab.cerrar()
if fallas or lab.errores:
    sys.exit(1)
print('todo bien')
