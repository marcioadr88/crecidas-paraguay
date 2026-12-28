"""La simulación se baja por zonas, a medida que el mapa se acerca a cada una (pedido 40).

Comprueba, contando los pedidos de verdad:
- que un teléfono en Asunción no baje ni el norte ni el sur;
- que al arrastrar el mapa hacia el sur se pida esa zona antes de que se vea, y una sola vez;
- que lo que todavía no llegó se vea aclarado, y al llegar quede pintado con el nivel elegido;
- que entrar por la dirección de una ciudad baje solo lo que hace falta ahí (necesita `wrangler dev`);
- que si una zona falla, el resto siga andando y se vuelva a intentar.
    ./correr.sh zonas.py [dirección]     (sin dirección, http://127.0.0.1:8765/)
"""
import json, sys, time, urllib.request
ver, inicio = '--ver' in sys.argv, time.time()
import lab as laboratorio
from lab import Lab

if len(sys.argv) > 1:
    laboratorio.URL = sys.argv[1]
capas = json.load(urllib.request.urlopen(laboratorio.URL + 'datos/capas.json'))
ZONA = {capas['simulacion']: 'asuncion', **{p['simulacion']: p['nombre'][1:] for p in capas['pedazos']}}
lab, fallas = Lab('zonas'), []


def esperar(nombre, bien, dato=''):
    print(('bien ' if bien else 'MAL  ') + nombre + f': {dato}')
    if not bien:
        fallas.append(nombre)


def abrir(tamanio, camino='', romper=None):
    pedidas = []
    def antes(p):
        p.on('request', lambda r: 'simulacion-' in r.url and pedidas.append(ZONA[r.url.split('/')[-1]]) or ver and 'simulacion-' in r.url and print('   pide', ZONA[r.url.split('/')[-1]], round(time.time() - inicio, 1)))
        if romper:
            romper(p)
    raiz = laboratorio.URL
    laboratorio.URL = raiz + camino
    p = lab.abrir(tamanio, antes=antes)
    laboratorio.URL = raiz
    return p, pedidas


p, pedidas = abrir('tel')
# La franja del este pesa 0,02 MB y en un teléfono chico queda al lado de lo que se ve. Las pesadas son el norte y el sur.
esperar('teléfono en Asunción: no baja ni el norte ni el sur', pedidas[0] == 'asuncion' and set(pedidas) <= {'asuncion', 'este'}, pedidas)
esperar('las otras zonas se ven aclaradas', p.evaluate("fueraDelArea().features.length === 1 + pedazos.filter(p => !p.indices).length && pedazos.filter(p => !p.indices).length >= 2"), p.evaluate("fueraDelArea().features.length"))
pasos = 0
while 'sur' not in pedidas and pasos < 40:   # de a poco, como con el dedo
    p.evaluate("void mapa.panBy([0, 60], { duration: 0 }, { originalEvent: {} })"); p.wait_for_timeout(60); pasos += 1
esperar('al bajar por el mapa, pide el sur antes de que se vea', 'sur' in pedidas and p.evaluate("mapa.unproject([0, $('tablero').getBoundingClientRect().top - $('mapa').getBoundingClientRect().top]).lat > -25.4"), f'{pasos} pasos, {pedidas}')
lab.esperar_mapa(p)
p.evaluate("elegir(6, 'regla'); irALugar('villeta')"); p.wait_for_timeout(1800); lab.esperar_mapa(p)
esperar('llegó, una sola vez, y está pintado con el nivel elegido', pedidas.count('sur') == 1 and p.evaluate("pedazos.find(p => p.nombre === '-sur').pintado === 6"), pedidas)
esperar('el norte no se bajó', 'norte' not in pedidas, pedidas)
p.context.close()

p, pedidas = abrir('tel-chico', 'villeta')
antes = list(pedidas); p.evaluate('plegar(true)'); p.wait_for_timeout(2500)
esperar('lo que tapaba el tablero llega al achicarlo', 'asuncion' not in antes and p.evaluate('pedazos.filter(p => aLaVista(p)).every(p => p.pintado === nivel)'), f'{antes} → {pedidas}')
p.context.close()

# Elegir una ciudad con el mapa a medio cargar: su zona llega antes que las teselas. Una vez se agregaba dos veces y el mapa no terminaba de armarse.
retenidas, soltar = [], []
p = lab.abrir('tel', espera=False, antes=lambda p: p.route('**/*.pbf', lambda r: r.continue_() if soltar else retenidas.append(r)))
p.wait_for_function('typeof mapa !== "undefined" && mapa?.style?._loaded', timeout=30000)
a_medias = not p.evaluate('mapaListo')
p.tap('#ciudad-mapa'); p.tap('#ciudades a[data-lugar="villeta"]')
p.wait_for_function("pedazos.find(p => p.nombre === '-sur').indices", timeout=20000); p.wait_for_timeout(300)
soltar.append(True)
for r in retenidas:
    r.continue_()
lab.esperar_mapa(p)
esperar('elegir Villeta antes de que el mapa termine de cargar', a_medias and p.evaluate("lugar === 'villeta' && pedazos.find(p => p.nombre === '-sur').pintado === nivel && !!mapa.getLayer('simulacion-sur')"), p.evaluate("[lugar, pedazos.map(p => p.pintado)]"))
p.context.close()

p, pedidas = abrir('escritorio')
esperar('computadora en Asunción: primero lo suyo y después lo que se ve alrededor', pedidas[0] == 'asuncion' and len(pedidas) == len(set(pedidas)), pedidas)
p.context.close()

if lab.navegador.new_context().request.get(laboratorio.URL + 'villeta').status == 200:
    for camino, hacen_falta in (('villeta', {'sur'}), ('limpio', {'norte'}), ('san-antonio', {'asuncion', 'sur'}), ('mariano-roque-alonso', {'asuncion', 'norte'}), ('san-bernardino', {'este', 'lago'})):
        p, pedidas = abrir('tel', camino)
        n = len(hacen_falta)
        esperar(f'/{camino}: espera solo lo que hace falta ahí', set(pedidas[:n]) == hacen_falta and len(pedidas) == len(set(pedidas)), pedidas)
        p.context.close()
else:
    print('las direcciones de cada ciudad NO se prueban: este servidor no las tiene (usar wrangler dev)')

# Con el sur caído: el mapa sigue andando, no insiste con cada movimiento y a los 10 segundos vuelve a intentar
sur = next(a for a, z in ZONA.items() if z == 'sur')
errores_de_antes = len(lab.errores)
p, pedidas = abrir('tel', romper=lambda p: p.route(f'**/{sur}', lambda r: r.abort()))
p.evaluate("irALugar('villeta')"); p.wait_for_timeout(2500)
for _ in range(10):
    p.evaluate("void mapa.panBy([0, 5], { duration: 0 })"); p.wait_for_timeout(50)
esperar('con el sur caído no insiste', pedidas.count('sur') == 1 and p.evaluate("nivel > 0 && !cargas.size"), pedidas)
p.unroute(f'**/{sur}'); p.wait_for_timeout(11000)
esperar('y a los 10 segundos lo trae solo', p.evaluate("pedazos.find(p => p.nombre === '-sur').pintado === nivel"), pedidas)
del lab.errores[errores_de_antes:]   # los de la caída, que se buscó
p.context.close()
lab.cerrar()
print('fallas:', fallas or 'ninguna', '· errores:', lab.errores or 'ninguno')
sys.exit(bool(fallas or lab.errores))
