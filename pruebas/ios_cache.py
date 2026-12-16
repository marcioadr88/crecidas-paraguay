"""La caché con datos que cambian, en Safari de un simulador de iOS: el caso principal de cache.py.

Sirve una copia del visor como un alojamiento que manda guardar los archivos (un día, y diez minutos), la abre,
cambia los datos como la rutina diaria (nivel nuevo y un lugar nuevo) y la abre de nuevo. La segunda visita tiene
que mostrar lo nuevo sin pedir otra vez la simulación, que no cambió. La pestaña que quedó abierta no se prueba acá.
Uso: ios_cache.py <UDID> [--republicar] [carpeta del visor]
     --republicar le cambia además la fecha a todos los archivos, como hace GitHub Pages en cada publicación.

Safari no sabe preguntar "¿cambió?" con `cache: 'no-cache'`: manda el pedido sin `If-None-Match` y baja el archivo
entero (visto el 16-12-2026 en iOS 27.0). Por eso la simulación no se pide así: lleva una huella en el nombre.
"""
import atexit, os, pathlib, sys, tempfile, time
from ios import Safari
from sitio import Sitio, LUGAR_DE_PRUEBA, copiar_visor, publicar_dato_nuevo

udid, resto = sys.argv[1], sys.argv[2:]
con_fecha_nueva = '--republicar' in resto
resto = [a for a in resto if a != '--republicar']
VISOR = pathlib.Path(resto[0]).resolve() if resto else pathlib.Path(__file__).resolve().parent.parent / 'visor'
VISTO = '''return { nivel, cuadro: document.querySelector('.marca.dato').textContent.replace(/\\s+/g, ' ').trim(),
  lugar: mapa.querySourceFeatures('lugares').some(f => f.properties.lugar === arguments[0]),
  pide: typeof SIN_DATO_VIEJO === 'undefined' ? 'como diga el alojamiento' : SIN_DATO_VIEJO.cache }'''

s = Safari(udid, 'ios'); atexit.register(s.__exit__)
fallas = 0


def visitar(sitio):
    # Entre una visita y otra se pasa por otra página: ir dos veces a la misma dirección sería recargar, que pregunta siempre.
    s.ir('about:blank'); time.sleep(0.5)
    sitio.pedidos.clear()
    s.ir(sitio.url)
    s.esperar_mapa(2)
    pedidos = {ruta.rsplit('/', 1)[-1] or 'index.html': codigo for ruta, codigo in sitio.pedidos}
    return s.js(VISTO, LUGAR_DE_PRUEBA), pedidos


with tempfile.TemporaryDirectory() as temporal:
    copia = pathlib.Path(temporal) / 'visor'
    for politica in ('un-dia', 'diez-minutos'):
        copiar_visor(VISOR, copia)
        sitio = Sitio(copia, cache=politica)
        primera, _ = visitar(sitio)
        nuevo = publicar_dato_nuevo(copia)
        if con_fecha_nueva:
            for archivo in copia.rglob('*'):
                os.utime(archivo)
        segunda, pedidos = visitar(sitio)
        al_dia = abs(segunda['nivel'] - nuevo) < 0.001 and segunda['lugar']
        sin_pedir = not any(nombre.startswith('simulacion') for nombre in pedidos)
        fallas += (not al_dia) + (not sin_pedir)
        print(f'== alojamiento que dice "{sitio.politica}" · la página pide los datos: {segunda["pide"]}')
        print(f'   primera visita: {primera["cuadro"]}')
        print(f'   segunda visita: {segunda["cuadro"]} · lugar nuevo: {segunda["lugar"]}')
        print('   pedidos de la segunda visita:', ', '.join(f'{n} {c}' for n, c in pedidos.items()) or 'ninguno')
        print(f'   {"bien" if al_dia else "MAL "}  muestra el nivel nuevo ({nuevo}) y el lugar nuevo')
        print(f'   {"bien" if sin_pedir else "MAL "}  no pidió de nuevo la simulación{", con la fecha de todos los archivos cambiada" if con_fecha_nueva else ""}')
        sitio.cerrar()
print('todo bien' if not fallas else f'{fallas} cosas mal')
sys.exit(1 if fallas else 0)
