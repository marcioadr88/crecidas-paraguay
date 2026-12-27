"""El cuadro del último dato ("Hoy"): qué dice según el día en que se abre la página y cómo convive con otra marca del mismo nivel.

No depende del día en que se corre ni del dato cargado: fija el reloj del navegador respecto de la fecha de `capas.json`
y, donde hace falta otro dato, cambia `capas.json` al vuelo. Uso: ./correr.sh hoy.py
"""
import json
import pathlib
import sys
from datetime import datetime, timedelta, timezone

from lab import Lab

PARAGUAY = timezone(timedelta(hours=-3))
capas = json.loads((pathlib.Path(__file__).parent.parent / 'visor/datos/capas.json').read_text())
dato = capas['ultimo_dato']
dia = datetime.fromisoformat(dato['fecha']).replace(tzinfo=PARAGUAY)
dia_mes = lambda iso: f'{iso[8:10]}-{iso[5:7]}'
lab = Lab('hoy')
fallas = []

ESTADO = '''() => {
  const b = document.querySelector('.marca.dato'), texto = e => e ? e.textContent : '';
  return {
    titulo: b.querySelector('span').firstChild.textContent, sello: texto(b.querySelector('em')), extra: texto(b.querySelector('i')), clase: b.className,
    elegida: marcaElegida ? marcaElegida.titulo : null, foto: fotoActiva ? fotoActiva.id : null, contexto: document.getElementById('contexto').textContent,
    ancla: location.hash, marcas: document.querySelectorAll('.marca').length, mezcla: !document.getElementById('mezcla').hidden,
    titulos: [...document.querySelectorAll('.marca')].map(m => m.querySelector('span').firstChild.textContent), de: document.getElementById('de-que-crecida').textContent,
    caja: (r => [Math.round(r.left), Math.round(r.right)])(b.getBoundingClientRect()),
  };
}'''


def comprobar(que, obtenido, esperado):
    bien = obtenido == esperado
    print(f"  {'bien' if bien else 'MAL '} {que}: {obtenido!r}" + ('' if bien else f'  (se esperaba {esperado!r})'))
    if not bien:
        fallas.append(que)


def abrir(reloj, cambio=None, tamanio='escritorio', ancla=''):
    """Abre la página con el reloj fijo en `reloj` y, si hay `cambio`, con capas.json pasado por esa función."""
    def antes(p):
        p.clock.set_fixed_time(reloj)
        if cambio:
            def servir(ruta):
                datos = ruta.fetch().json()
                cambio(datos)
                ruta.fulfill(json=datos)
            p.route('**/datos/capas.json', servir)
    p = lab.abrir(tamanio, ancla=ancla, antes=antes)
    p.wait_for_timeout(600)   # el enlace se escribe 400 ms después de elegir
    return p


def mover_regla(p, tecla):
    p.locator('#regla').focus()
    p.keyboard.press(tecla)
    p.wait_for_timeout(600)


def correr_la_regla(p):
    """Lleva la regla al nivel más cercano al dato que no cae sobre ninguna marca. Devuelve cómo tiene que decirlo el tablero."""
    niveles = [f['nivel'] for f in capas['fotos']] + [r['nivel'] for r in capas['referencias']] + [dato['nivel']]
    # La regla va en pasos de 5 cm desde su mínimo: un dato como 8,07 m la deja en 8,05 y cada tecla la lleva al paso siguiente.
    minimo, paso = capas['regla']['min'], capas['regla']['paso']
    base = minimo + round((dato['nivel'] - minimo) / paso) * paso
    # Por debajo del récord: en el récord y por encima el tablero compara con el récord, no con el dato (eso lo prueba el último caso).
    record = capas['record']['nivel']
    pasos = next(k for n in range(1, 40) for k in (-n, n) if all(abs(base + paso * k - m) >= 0.04 for m in [*niveles, record]) and base + paso * k < record)
    for _ in range(abs(pasos)):
        mover_regla(p, 'ArrowRight' if pasos > 0 else 'ArrowLeft')
    destino = round(base + paso * pasos, 2)
    cm = round(abs(destino - dato['nivel']) * 100)
    return f"{cm} cm {'más' if destino > dato['nivel'] else 'menos'}", f"#{destino:.2f}"


print(f"dato: {dato['nivel']} m del {dato['fecha']}, consultado {dato['consultado']}; anterior {dato['anterior']}")

print('\nEl mismo día, a las 23:30 de Paraguay (ya es el día siguiente en hora universal)')
p = abrir(dia + timedelta(hours=23, minutes=30))
e = p.evaluate(ESTADO)
comprobar('título', e['titulo'], 'Hoy')
comprobar('contexto', e['contexto'].split(',')[0], 'Hoy')
comprobar('arranca elegido', e['elegida'], 'Hoy')
comprobar('sin nivel en el enlace', e['ancla'], '')
if dato['consultado'][:10] == dato['fecha']:
    comprobar('sello', e['sello'], f"actualizado a las {dato['consultado'][11:]}")
cuanto, enlace = correr_la_regla(p)
e = p.evaluate(ESTADO)
comprobar('con la regla corrida, contexto', e['contexto'], f'{cuanto} que hoy')
comprobar('y el enlace lleva el nivel', e['ancla'], enlace)
p.locator('.marca.dato').click(); p.wait_for_timeout(600)
comprobar('al volver al dato, enlace sin nivel', p.evaluate('location.hash'), '')
p.context.close()

print('\nEl día siguiente, a las 00:30 de Paraguay')
p = abrir(dia + timedelta(days=1, minutes=30))
e = p.evaluate(ESTADO)
comprobar('título', e['titulo'], 'Ayer')
comprobar('contexto', e['contexto'].split(',')[0], 'Ayer')
if dato['consultado'][:10] == dato['fecha']:
    comprobar('sello', e['sello'], 'actualizado ayer')
cuanto, _ = correr_la_regla(p)
comprobar('con la regla corrida', p.evaluate(ESTADO)['contexto'], f'{cuanto} que ayer')
p.context.close()

print('\nTres días después')
p = abrir(dia + timedelta(days=3, hours=12))
e = p.evaluate(ESTADO)
comprobar('título', e['titulo'], f"Dato del {dia_mes(dato['fecha'])}")
comprobar('contexto', e['contexto'].split(':')[0], 'Último dato')
comprobar('sello', e['sello'], f"actualizado el {dia_mes(dato['consultado'])}")
cuanto, _ = correr_la_regla(p)
comprobar('con la regla corrida', p.evaluate(ESTADO)['contexto'], f"{cuanto} que el {dia_mes(dato['fecha'])}")
p.context.close()

print('\nCuánto cambió desde el día anterior')
anterior = (dia - timedelta(days=1)).date().isoformat()
def subio(d): d['ultimo_dato']['anterior'] = {'fecha': anterior, 'nivel': round(d['ultimo_dato']['nivel'] - 0.2, 2)}
def bajo(d): d['ultimo_dato']['anterior'] = {'fecha': anterior, 'nivel': round(d['ultimo_dato']['nivel'] + 1.2, 2)}
def igual(d): d['ultimo_dato']['anterior'] = {'fecha': anterior, 'nivel': d['ultimo_dato']['nivel']}
def falta_un_dia(d): d['ultimo_dato']['anterior'] = {'fecha': (dia - timedelta(days=2)).date().isoformat(), 'nivel': 1.0}
for nombre, cambio, esperado in (('subió 20 cm', subio, '20 cm más que ayer'), ('bajó 1,20 m', bajo, '1,20 m menos que ayer'),
                                 ('quedó igual', igual, 'igual que ayer'), ('a la DMH le falta el día anterior', falta_un_dia, '')):
    p = abrir(dia + timedelta(hours=12), cambio)
    comprobar(nombre, p.evaluate(ESTADO)['extra'], esperado)
    p.context.close()

print('\nOtra marca con el mismo nivel que el dato')
vieja = next(f for f in capas['fotos'] if f['crecida_id'] != capas['crecida_actual'])
def mismo_nivel(d):
    next(f for f in d['fotos'] if f['id'] == vieja['id'])['nivel'] = d['ultimo_dato']['nivel']
p = abrir(dia + timedelta(hours=12), mismo_nivel)
comprobar('arranca en el dato', p.evaluate(ESTADO)['elegida'], 'Hoy')
p.locator('.marca', has_text=vieja['crecida']).click(); p.wait_for_timeout(600)
e = p.evaluate(ESTADO)
comprobar('al tocar la otra, queda esa', [e['elegida'], e['foto'], e['de']], [vieja['crecida'], vieja['id'], f"de la crecida de {vieja['crecida_id']}"])
comprobar('una sola apretada', p.evaluate('[...document.querySelectorAll(".marca[aria-pressed=true]")].length'), 1)
comprobar('el enlace lleva el nivel', e['ancla'], f"#{dato['nivel']:.2f}")
# Dos pasos y no uno: con un dato fuera de los pasos de 5 cm (8,07 m), un paso (8,10) sigue cerca de las dos marcas.
for tecla in ('ArrowRight', 'ArrowRight', 'ArrowLeft', 'ArrowLeft'):
    mover_regla(p, tecla)
e = p.evaluate(ESTADO)
comprobar('al volver con la regla, el dato', [e['elegida'], e['foto']], ['Hoy', None])
p.context.close()

print('\nLa última foto satelital es del mismo día que el dato')
def foto_de_hoy(d):
    f = next(f for f in d['fotos'] if f.get('ultima'))
    f['fecha'], f['nivel'] = d['ultimo_dato']['fecha'], d['ultimo_dato']['nivel']
ultima = next(f for f in capas['fotos'] if f.get('ultima'))
p = abrir(dia + timedelta(hours=12), foto_de_hoy)
e = p.evaluate(ESTADO)
comprobar('una marca menos', e['marcas'], len(capas['fotos']) + len(capas['referencias']))
comprobar('no hay marca aparte de la foto', 'Última foto satelital' in e['titulos'], False)
comprobar('el dato lleva la foto', [e['foto'], e['mezcla'], 'con foto satelital' in e['extra'], 'sola' in e['clase']], [ultima['id'], True, True, True])
p.context.close()

print('\nSin foto del mismo día (lo normal): la última va aparte')
p = abrir(dia + timedelta(hours=12))
e = p.evaluate(ESTADO)
if ultima['fecha'] != dato['fecha']:
    comprobar('orden de las dos primeras', e['titulos'][:2], ['Hoy', 'Última foto satelital'])
    comprobar('el resto, de menor a mayor', p.evaluate('marcas.slice(2).every((m, i, v) => !i || v[i - 1].nivel <= m.nivel)'), True)
    p.locator('.marca', has_text='Última foto satelital').click(); p.wait_for_timeout(600)
    comprobar('la última foto se puede elegir', p.evaluate(ESTADO)['foto'], ultima['id'])
p.context.close()

print('\nEn teléfono, el cuadro del dato entra entero al arrancar')
p = abrir(dia + timedelta(hours=12), tamanio='tel-chico')
e = p.evaluate(ESTADO)
comprobar('dentro de la pantalla', e['caja'][0] >= 0 and e['caja'][1] <= 360, True)
p.context.close()

print('\nUn enlace con otro nivel se respeta')
p = abrir(dia + timedelta(hours=12), ancla='6.00')
e = p.evaluate(ESTADO)
comprobar('nivel y enlace', [p.evaluate('nivel'), e['ancla'], e['elegida']], [6, '#6.00', None])
p.context.close()

print('\nEl río pasó el récord de antes de esta crecida')
viejo = capas['record_anterior']
minimo, paso = capas['regla']['min'], capas['regla']['paso']
arriba = round(minimo + (int((viejo['nivel'] - minimo) / paso + 1e-6) + 1) * paso, 2)   # el primer paso de la regla por encima: 9,05
en_metros = lambda n: f'{n:.2f}'.replace('.', ',')
def nuevo_record(d):
    """Lo que escribe `armar.py` el día en que la DMH publica un nivel más alto que el récord."""
    d['ultimo_dato']['nivel'] = d['subida'][-1][1] = arriba
    d['record'] = {'nivel': arriba, 'fecha': d['ultimo_dato']['fecha'], 'fuente': viejo['fuente']}
p = abrir(dia + timedelta(hours=12), nuevo_record)
e = p.evaluate(ESTADO)
comprobar('arranca en el dato', [e['elegida'], e['contexto'].split(',')[0]], ['Hoy', 'Hoy'])
comprobar('la hoja dice desde dónde nunca se registró', p.evaluate("document.getElementById('regla-record').textContent"),
          f'Por encima de {en_metros(arriba)} m nunca se registró: ahí es solo el cálculo, sin nada con qué compararlo.')
mover_regla(p, 'ArrowRight')
comprobar('un paso más arriba', p.evaluate(ESTADO)['contexto'], '5 cm más que el récord: nunca se registró')
mover_regla(p, 'ArrowLeft'); mover_regla(p, 'ArrowLeft')
comprobar('un paso más abajo ya no es "el récord"', p.evaluate(ESTADO)['contexto'], '5 cm menos que hoy')
p.locator('#ver-subida').click(); p.wait_for_timeout(600)
comprobar('el gráfico compara con el récord de antes', p.evaluate("document.querySelector('#grafico .rec').textContent"),
          f"Récord de {viejo['fecha'][:4]}: {en_metros(viejo['nivel'])} m")
p.context.close()

lab.cerrar()
if fallas:
    sys.exit(f'\n{len(fallas)} fallas: {", ".join(fallas)}')
print('\ntodo bien')
