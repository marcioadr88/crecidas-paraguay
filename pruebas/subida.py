"""El gráfico "Cómo subió el río" (pedido 30): el botón que lo abre, la reproducción, el arrastre, el teclado y la vuelta a las marcas.

En teléfonos, teléfono acostado, tableta y computadora comprueba que:
- el botón "Ver cómo subió el río" esté entre la regla y las marcas, fuera de su fila y a la vista;
- al tocarla se abra el gráfico, se reproduzca la subida y termine en el último dato;
- arrastrar en el gráfico lleve el mapa y la regla al nivel de ese día, y la fecha grande diga ese día;
- la flecha izquierda vaya al día anterior;
- mover la regla pause la reproducción;
- achicar el tablero con el asa durante la reproducción no rompa nada;
- "‹ Marcas" se vea, tenga lugar para el dedo y vuelva a "Hoy"; en computadora, también la tecla Escape;
- cada cosa se anote para el contador de uso.
Además, con menos de dos días de subida el botón no aparece. Dice el alto del tablero con el gráfico abierto.
Uso: ./correr.sh subida.py
"""
import json
import pathlib
import sys

from lab import TAMANIOS, Lab

capas = json.loads((pathlib.Path(__file__).parent.parent / 'visor/datos/capas.json').read_text())
lab = Lab('subida')
fallas = []

ESTADO = '''() => {
  const $ = id => document.getElementById(id), b = $('ver-subida'), entrada = b && !b.hidden ? b : null;
  const caja = e => e && (r => ({ x: r.left, y: r.top, d: r.right, a: r.bottom, w: r.width, h: r.height }))(e.getBoundingClientRect());
  return {
    entrada: !!entrada, caja_entrada: caja(entrada), aparte: !!entrada && entrada.parentElement.nextElementSibling === $('marcas') && !entrada.closest('.marcas') && !entrada.classList.contains('marca'),
    abierto: !!$('subida') && !$('subida').hidden, fecha_visible: !!$('fecha-dia') && $('fecha-dia').getClientRects().length > 0,
    contexto: $('contexto').textContent, regla_visible: $('regla').getClientRects().length > 0,
    cabecera_visible: document.querySelector('.cabecera').getClientRects().length > 0,
    fecha: $('fecha-dia') ? $('fecha-dia').textContent : '', nivel, regla: $('regla').valueAsNumber,
    dia: typeof diaElegido === 'undefined' ? null : diaElegido, n: typeof subida === 'undefined' ? null : subida.length,
    reproduciendo: typeof reproduciendo === 'undefined' ? null : !!reproduciendo,
    elegida: marcaElegida && marcaElegida.titulo, partes: [...uso.partes],
    volver: caja($('volver-a-marcas')), ventana: [innerWidth, innerHeight],
    boton: $('texto-reproducir') ? $('texto-reproducir').textContent : '', enlace: location.hash,
    pie: $('pie').getClientRects().length ? $('pie').textContent : null,
    resumen: $('subida-resumen') ? $('subida-resumen').textContent : '', total: entrada ? entrada.querySelector('small').textContent.split(' m en ')[0] + ' m' : '', boton_visible: !!b && !!b.getClientRects().length,
    alto: Math.round($('tablero').getBoundingClientRect().height), plegado: $('tablero').classList.contains('plegado'),
  };
}'''
DIA_LARGO = "i => dia(subida[i].fecha, { day: 'numeric', month: 'long' })"


def esperar(nombre, bien, dato=''):
    print(('bien ' if bien else 'MAL  ') + nombre + ('' if bien else f': {dato}'))
    if not bien:
        fallas.append(nombre)


def dentro(caja, ventana):
    return caja and caja['x'] >= 0 and caja['y'] >= 0 and caja['d'] <= ventana[0] + 0.5 and caja['a'] <= ventana[1] + 0.5


for tamanio in ('tel-chico', 'tel', 'tel-apaisado', 'ipad', 'escritorio'):
    p = lab.abrir(tamanio)
    tactil = TAMANIOS[tamanio][3]
    tocar = p.tap if tactil else p.click
    e = p.evaluate(ESTADO)
    esperar(f'{tamanio}: el botón "Cómo subió el río" está entre la regla y las marcas, fuera de su fila y a la vista', e['entrada'] and e['aparte'] and dentro(e['caja_entrada'], e['ventana']), (e['aparte'], e['caja_entrada']))
    if not e['entrada']:
        p.context.close()
        continue

    tocar('#ver-subida')
    p.wait_for_timeout(300)
    e = p.evaluate(ESTADO)
    # La fecha grande sobre el mapa va solo en computadora: en teléfono y tableta el tablero ya dice el día y el nivel.
    tarjeta = p.evaluate('disposicion()') == 'tarjeta'
    esperar(f'{tamanio}: abre el gráfico y reproduce', e['abierto'] and e['reproduciendo'], e)
    esperar(f'{tamanio}: la fecha grande sobre el mapa ' + ('se ve' if tarjeta else 'no se ve'), e['fecha_visible'] == tarjeta, e['fecha_visible'])
    esperar(f'{tamanio}: con el gráfico abierto el botón no se ve', not e['boton_visible'], e['boton_visible'])
    esperar(f'{tamanio}: se anota "subida"', 'subida' in e['partes'], e['partes'])
    tocar('#reproducir')
    p.wait_for_timeout(100)
    e = p.evaluate(ESTADO)
    esperar(f'{tamanio}: pausar no se anota como "reprodujo"', 'subida-reproducir' not in e['partes'], e['partes'])
    nivel_del_dia, dia_largo = p.evaluate('i => subida[i].nivel', e['dia']), p.evaluate(DIA_LARGO, e['dia'])
    esperar(f'{tamanio}: al pausar, el mapa, la regla y la fecha grande dicen el mismo día', abs(e['nivel'] - nivel_del_dia) < 0.001 and dia_largo in e['fecha'], (e['dia'], e['nivel'], nivel_del_dia, e['fecha']))
    tocar('#reproducir')
    # Se pregunta cada 200 ms: preguntando en cada cuadro (lo de siempre), la espera no veía terminar la reproducción.
    p.wait_for_function('() => !reproduciendo', timeout=30000, polling=200)
    e = p.evaluate(ESTADO)
    esperar(f'{tamanio}: termina en el último dato', e['dia'] == e['n'] - 1 and abs(e['nivel'] - capas['ultimo_dato']['nivel']) < 0.001, (e['dia'], e['nivel']))
    p.wait_for_timeout(600)
    esperar(f'{tamanio}: el enlace no lleva nivel después de la reproducción', p.evaluate('location.hash') == '', p.evaluate('location.hash'))
    print(f'      tablero con el gráfico abierto: {e["alto"]} px de {e["ventana"][1]}')
    # Con el tablero abajo, el gráfico no puede tapar el mapa: sin el título ni la regla, que repiten lo que dice el gráfico.
    if p.evaluate('disposicion()') == 'hoja':
        esperar(f'{tamanio}: con el gráfico abierto se esconden el título y la regla', not e['regla_visible'] and not e['cabecera_visible'], (e['regla_visible'], e['cabecera_visible']))
        esperar(f'{tamanio}: con el gráfico abierto el tablero deja ver el mapa (60 % o menos; antes, 80 %)', e['alto'] <= e['ventana'][1] * 0.6, (e['alto'], e['ventana'][1]))
    lab.foto(p, f'{tamanio}-final')

    # Arrastre: del primer tercio a la mitad del gráfico.
    g = p.locator('#grafico').bounding_box()
    y = g['y'] + g['height'] * 0.5
    p.mouse.move(g['x'] + g['width'] * 0.3, y)
    p.mouse.down()
    p.mouse.move(g['x'] + g['width'] * 0.55, y, steps=6)
    p.mouse.up()
    e = p.evaluate(ESTADO)
    nivel_del_dia = p.evaluate('i => subida[i].nivel', e['dia'])
    dia_largo = p.evaluate(DIA_LARGO, e['dia'])
    esperar(f'{tamanio}: el arrastre lleva al día de en medio', abs(e['dia'] - (e['n'] - 1) * 0.5) <= 2, e['dia'])
    esperar(f'{tamanio}: el mapa y la regla quedan en el nivel de ese día', abs(e['nivel'] - nivel_del_dia) < 0.001 and abs(e['regla'] - nivel_del_dia) < 0.026, (e['nivel'], e['regla'], nivel_del_dia))
    esperar(f'{tamanio}: la fecha grande y el tablero dicen ese día', dia_largo in e['fecha'] and dia_largo in e['contexto'], (dia_largo, e['fecha'], e['contexto']))
    esperar(f'{tamanio}: se anota "subida-grafico"', 'subida-grafico' in e['partes'], e['partes'])
    esperar(f'{tamanio}: después de arrastrar, el botón dice "Seguir"', e['boton'] == 'Seguir', e['boton'])
    p.wait_for_timeout(600)
    esperar(f'{tamanio}: el enlace no lleva nivel después de arrastrar', p.evaluate('location.hash') == '', p.evaluate('location.hash'))
    # Los días con menos río que el informe de prensa más bajo llevan su aviso de precisión también con el gráfico abierto.
    k = p.evaluate('''() => subida.findIndex(d => d.nivel >= capas.alertas.niveles[0].desde && d.nivel <= capas.prueba.informes_desde - CERCA_DE_FOTO_M)''')
    p.evaluate('k => irA(k)', k)
    pie = p.evaluate(ESTADO)['pie']
    esperar(f'{tamanio}: con el gráfico abierto se ve el aviso de precisión de ese nivel', k >= 0 and pie and 'informes de prensa' in pie, (k, pie))
    p.evaluate('k => irA(k)', e['dia'])

    p.focus('#grafico')
    p.keyboard.press('ArrowLeft')
    antes = e['dia']
    e = p.evaluate(ESTADO)
    esperar(f'{tamanio}: la flecha izquierda va al día anterior', e['dia'] == antes - 1, (antes, e['dia']))

    # Mover la regla pausa la reproducción (donde la regla se ve con el gráfico abierto).
    tocar('#reproducir')
    p.wait_for_timeout(500)
    e = p.evaluate(ESTADO)
    esperar(f'{tamanio}: ▶ reproduce y se anota', e['reproduciendo'] and 'subida-reproducir' in e['partes'], e)
    if e['regla_visible']:
        p.focus('#regla')
        p.keyboard.press('ArrowRight')
        p.wait_for_timeout(200)
        e = p.evaluate(ESTADO)
        esperar(f'{tamanio}: mover la regla pausa', e['reproduciendo'] is False, e['reproduciendo'])
    else:
        tocar('#reproducir')

    # Con el tablero abajo: achicarlo durante la reproducción y volver a agrandarlo.
    if p.evaluate('disposicion()') == 'hoja':
        tocar('#reproducir')
        p.wait_for_timeout(400)
        tocar('#asa')
        p.wait_for_timeout(600)
        tocar('#asa')
        p.wait_for_timeout(300)
        e = p.evaluate(ESTADO)
        esperar(f'{tamanio}: achicar y agrandar el tablero durante la reproducción', not e['plegado'] and e['abierto'], e)

    e = p.evaluate(ESTADO)
    v = e['volver']
    esperar(f'{tamanio}: "‹ Marcas" a la vista y con lugar para el dedo', dentro(v, e['ventana']) and v['h'] >= 32 and v['w'] >= 44, v)
    tocar('#volver-a-marcas')
    p.wait_for_timeout(300)
    e = p.evaluate(ESTADO)
    esperar(f'{tamanio}: "‹ Marcas" vuelve a "Hoy"', not e['abierto'] and not e['fecha_visible'] and e['elegida'] == p.evaluate('marcas[0].titulo') and abs(e['nivel'] - capas['ultimo_dato']['nivel']) < 0.001, e)

    if not tactil:
        tocar('#ver-subida')
        p.wait_for_timeout(300)
        p.keyboard.press('Escape')
        p.wait_for_timeout(300)
        e = p.evaluate(ESTADO)
        esperar(f'{tamanio}: Escape vuelve a las marcas', not e['abierto'] and not e['fecha_visible'], e)
    p.context.close()


# Con un solo día de subida (el río venía bajando y hoy es el más bajo) la marca no aparece.
def un_dia(pagina):
    def servir(ruta):
        datos = json.loads(ruta.fetch().text())
        datos['subida'] = datos.get('subida', [])[-1:]
        ruta.fulfill(json=datos)
    pagina.route('**/datos/capas.json', servir)


p = lab.abrir('tel', antes=un_dia)
e = p.evaluate(ESTADO)
esperar('con un solo día de subida no hay botón', not e['entrada'], e['entrada'])
p.context.close()


# El río empieza a bajar y a la DMH le falta un día: la subida se cuenta hasta el pico, en días de calendario, y dice cuánto bajó.
# Los días se toman de la serie real: el pico pasa a ser el antepenúltimo y se saca un día del medio.
serie = capas['subida']
pico = serie[-3]
tras_el_pico = [[serie[-2][0], round(pico[1] - 0.10, 2)], [serie[-1][0], round(pico[1] - 0.40, 2)]]
con_bajada = serie[:10] + serie[11:-2] + tras_el_pico


def bajando(pagina):
    def servir(ruta):
        datos = json.loads(ruta.fetch().text())
        datos['subida'] = con_bajada
        ruta.fulfill(json=datos)
    pagina.route('**/datos/capas.json', servir)


p = lab.abrir('tel', antes=bajando)
p.evaluate("document.getElementById('ver-subida').click()")
p.wait_for_function('() => !reproduciendo', timeout=30000, polling=200)
e = p.evaluate(ESTADO)
from datetime import date
dias_hasta_el_pico = (date.fromisoformat(pico[0]) - date.fromisoformat(serie[0][0])).days
subio = f'{pico[1] - serie[0][1]:.2f}'.replace('.', ',')
esperar('río que baja: el botón dice cuánto subió hasta el pico', e['total'] == f'+{subio} m', (e['total'], subio))
esperar('río que baja: el resumen cuenta días de calendario hasta el pico y dice cuánto bajó',
        f'Subió {subio} m en {dias_hasta_el_pico} días' in e['resumen'] and 'bajó 0,40 m' in e['resumen'], e['resumen'])
barras = p.evaluate('''() => { const g = document.getElementById('grafico'), h = g.clientHeight;
  return [...g.querySelectorAll('.barra')].map(r => [+r.getAttribute('y'), +r.getAttribute('y') + +r.getAttribute('height'), h]); }''')
esperar('río que baja: las barras de los días que baja no pisan las fechas del eje', barras and all(a >= 0 and b <= h - 14 for a, b, h in barras), [b for b in barras if b[1] > b[2] - 14][:3])
pasos = p.evaluate('() => { const { x } = medidasDelGrafico(); return [x(10) - x(9), x(9) - x(8)]; }')
esperar('río que baja: el día que falta deja su hueco en el gráfico', abs(pasos[0] - 2 * pasos[1]) < 0.5, pasos)
lab.foto(p, 'bajando')
p.context.close()


# Recién empieza a subir: dos días.
def dos_dias(pagina):
    def servir(ruta):
        datos = json.loads(ruta.fetch().text())
        datos['subida'] = serie[-2:]
        ruta.fulfill(json=datos)
    pagina.route('**/datos/capas.json', servir)


p = lab.abrir('tel', antes=dos_dias)
e = p.evaluate(ESTADO)
esperar('con dos días, "1 día" y no "1 días"', 'en 1 día' in e['resumen'] and '1 días' not in e['resumen'], e['resumen'])
p.context.close()

lab.cerrar()
if fallas or lab.errores:
    sys.exit(1)
print('todo bien')
