"""El gráfico "Cómo subió el río" con el dedo, en Safari de un simulador de iOS: abrirlo, verlo reproducir, arrastrar y volver.

Saca capturas del aparato entero, para ver la franja de la hora con el tablero más alto.
Uso: ios_subida.py <UDID> <nombre> [dirección]
"""
import sys, time, atexit
from ios import Safari
udid, nombre = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'iphone'
url = sys.argv[3] if len(sys.argv) > 3 else 'http://127.0.0.1:8765/'
s = Safari(udid, 'ios'); atexit.register(s.__exit__)
s.ir(url); time.sleep(1)
s.js('localStorage.setItem("aviso-leido", "1"); location.reload()'); time.sleep(2)
s.esperar_mapa(2)
ESTADO = '''return { abierto: !document.getElementById('subida').hidden, dia: diaElegido, de: subida.length, nivel, reproduciendo: !!reproduciendo,
  fecha: document.getElementById('fecha-dia').hidden ? null : document.getElementById('fecha-dia').textContent, marca: marcaElegida && marcaElegida.titulo,
  alto: Math.round(document.querySelector('.tablero').getBoundingClientRect().height), arriba: Math.round(scrollY) }'''
fallas = []


def esperar(que, bien, dato):
    print(('bien ' if bien else 'MAL  ') + que + f': {dato}')
    if not bien:
        fallas.append(que)


print('ventana', s.js('return [innerWidth, innerHeight, disposicion()]'))
print('toque en "Cómo subió":', s.tocar('.marca.entrada')); time.sleep(4)
e = s.js(ESTADO); s.foto(f'{nombre}-subida-1-reproduciendo')
esperar('se abre y reproduce', e['abierto'] and e['reproduciendo'] and e['fecha'], e)
s.esperar('!reproduciendo', 30)
e = s.js(ESTADO); s.foto(f'{nombre}-subida-2-final')
esperar('termina en el último día', e['dia'] == e['de'] - 1, e)

g = s.js('const r = document.getElementById("grafico").getBoundingClientRect(); return [r.x, r.y, r.width, r.height]')
x, y, ancho, alto = g
s.arrastrar(x + ancho * 0.85, y + alto * 0.5, x + ancho * 0.45, y + alto * 0.5, 600); time.sleep(1)
e = s.js(ESTADO); s.foto(f'{nombre}-subida-3-arrastre')
esperar('el arrastre va hacia la mitad', abs(e['dia'] - (e['de'] - 1) * 0.45) <= 3 and e['fecha'], e)

print('toque en "‹ Marcas":', s.tocar('#volver-a-marcas')); time.sleep(1)
e = s.js(ESTADO)
esperar('vuelve a "Hoy"', not e['abierto'] and e['fecha'] is None and e['marca'] == s.js('return marcas[0].titulo'), e)
if fallas:
    sys.exit(1)
print('todo bien')
