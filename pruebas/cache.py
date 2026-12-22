"""¿Puede la caché del navegador dejar a alguien con el dato de ayer?

Sirve una copia del visor como un alojamiento que manda guardar todo (ver sitio.py), la abre, cambia los datos
como lo hace la rutina diaria (nivel nuevo y un lugar nuevo) y la vuelve a abrir en el mismo navegador.
La segunda visita tiene que mostrar lo nuevo y no tiene que volver a pedir la simulación, que no cambió.
Después prueba otras dos publicaciones: una que le pone fecha nueva a todos los archivos sin cambiarlos, como hace
GitHub Pages (tampoco ahí se tiene que pedir la simulación), y una que sí trae una simulación nueva (se tiene que
pedir el archivo nuevo, que nombra capas.json). Y la pestaña que quedó abierta: al volver a ella con datos nuevos,
o al otro día, se carga sola de nuevo.
Uso: ./correr.sh cache.py [carpeta del visor]
"""
import datetime, json, os, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lab as laboratorio
from sitio import Sitio, POLITICAS, LUGAR_DE_PRUEBA, copiar_visor, publicar_dato_nuevo

VISOR = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / 'visor'
LUGAR = LUGAR_DE_PRUEBA

VISTO = '''() => ({
  nivel, cuadro: document.querySelector('.marca.dato').textContent.replace(/\\s+/g, ' ').trim(),
  lugar: mapa.querySourceFeatures('lugares').some(f => f.properties.lugar === %s),
  suma: (pedazos[0].indices || []).reduce((a, b) => a + b, 0),   // la de Asunción: las otras zonas llegan después
})''' % json.dumps(LUGAR)


def copiar(destino):
    copiar_visor(VISOR, destino)


def actualizar(destino):
    return publicar_dato_nuevo(destino)


def de_la_simulacion(pedidos):
    return [nombre for nombre in pedidos if nombre.startswith('simulacion')]


def abrir(contexto, url, reloj=None):
    pagina = contexto.new_page()
    pagina.on('pageerror', lambda e: lab.errores.append(f'excepción: {e}'))
    if reloj:
        pagina.clock.set_fixed_time(reloj)
    pagina.goto(url)
    lab.esperar_mapa(pagina, 1200)
    return pagina


def visitar(contexto, url):
    pagina = abrir(contexto, url)
    visto = pagina.evaluate(VISTO)
    pagina.close()
    return visto


def contexto_nuevo():
    contexto = lab.navegador.new_context(viewport={'width': ancho, 'height': alto}, device_scale_factor=densidad, has_touch=tactil, is_mobile=tactil, locale='es-PY')
    contexto.add_init_script("localStorage.setItem('aviso-leido', '1')")
    return contexto


def volver_a_la_pestania(pagina, reloj, espera_recarga):
    """Pone el reloj de la página en `reloj` y hace de cuenta que la pestaña vuelve a estar a la vista. Devuelve si se cargó de nuevo."""
    pagina.clock.set_fixed_time(reloj)
    pagina.evaluate('window.__la_misma = true')
    volver = "document.dispatchEvent(new Event('visibilitychange'))"
    if espera_recarga:
        try:
            with pagina.expect_navigation(timeout=15000):
                pagina.evaluate(volver)
        except Exception:
            return False
        lab.esperar_mapa(pagina, 1200)
    else:
        pagina.evaluate(volver)
        pagina.wait_for_timeout(2500)
    return not pagina.evaluate('window.__la_misma === true')


lab = laboratorio.Lab('cache')
ancho, alto, densidad, tactil = laboratorio.TAMANIOS['tel']
fallas = 0
print(f'visor: {VISOR}\n')
with tempfile.TemporaryDirectory() as temporal:
    copia = pathlib.Path(temporal) / 'visor'
    for politica in ('un-dia', 'nada', 'diez-minutos', 'preguntar'):
        copiar(copia)
        sitio = Sitio(copia, cache=politica)
        contexto = contexto_nuevo()
        primera = visitar(contexto, sitio.url)
        nuevo = actualizar(copia)
        sitio.pedidos.clear()
        segunda = visitar(contexto, sitio.url)
        pedidos = {ruta.rsplit('/', 1)[-1] or 'index.html': codigo for ruta, codigo in sitio.pedidos}
        bien = {
            'nivel nuevo': abs(segunda['nivel'] - nuevo) < 0.001,
            'lugar nuevo': segunda['lugar'] and not primera['lugar'],
            'simulación igual y sin pedirla de nuevo': segunda['suma'] == primera['suma'] and not de_la_simulacion(pedidos),
        }
        fallas += sum(not v for v in bien.values())
        print(f'== el alojamiento dice: {POLITICAS[politica] or "nada (decide el navegador)"}')
        print(f'   primera visita: {primera["nivel"]} m · "{primera["cuadro"]}"')
        print(f'   segunda visita: {segunda["nivel"]} m · "{segunda["cuadro"]}"  (el dato nuevo es {nuevo} m)')
        print('   pedidos de la segunda visita:', ', '.join(f'{n} {c}' for n, c in pedidos.items()) or 'ninguno: todo salió de la caché')
        for que, v in bien.items():
            print(f'   {"bien" if v else "MAL "}  {que}')
        contexto.close()
        sitio.cerrar()

    # Un alojamiento que en cada publicación le cambia la fecha (y con ella el ETag) a todos los archivos.
    copiar(copia)
    sitio = Sitio(copia, cache='diez-minutos')
    contexto = contexto_nuevo()
    primera = visitar(contexto, sitio.url)
    nuevo = actualizar(copia)
    for archivo in copia.rglob('*'):
        os.utime(archivo)   # la publicación: todo queda con la fecha de ahora
    sitio.pedidos.clear()
    segunda = visitar(contexto, sitio.url)
    pedidos = {ruta.rsplit('/', 1)[-1] or 'index.html': codigo for ruta, codigo in sitio.pedidos}
    bien = {'nivel nuevo y lugar nuevo': abs(segunda['nivel'] - nuevo) < 0.001 and segunda['lugar'],
            'simulación igual y sin pedirla de nuevo': segunda['suma'] == primera['suma'] and not de_la_simulacion(pedidos)}
    fallas += sum(not v for v in bien.values())
    print('== una publicación que le cambia la fecha a todos los archivos, como GitHub Pages')
    print('   pedidos de la segunda visita:', ', '.join(f'{n} {c}' for n, c in pedidos.items()))
    for que, v in bien.items():
        print(f'   {"bien" if v else "MAL "}  {que}')

    # Una publicación con otra simulación: capas.json nombra un archivo nuevo y el viejo ya no está.
    capas = json.loads((copia / 'datos' / 'capas.json').read_text())
    vieja, nueva = capas['simulacion'], 'simulacion-0123456789.webp'
    (copia / 'datos' / vieja).rename(copia / 'datos' / nueva)
    capas['simulacion'] = nueva
    (copia / 'datos' / 'capas.json').write_text(json.dumps(capas, ensure_ascii=False))
    sitio.pedidos.clear()
    tercera = visitar(contexto, sitio.url)
    pedidos = {ruta.rsplit('/', 1)[-1] or 'index.html': codigo for ruta, codigo in sitio.pedidos}
    bien = {'pide el archivo nuevo y lo muestra': pedidos.get(nueva) == 200 and vieja not in pedidos and tercera['suma'] == primera['suma']}
    fallas += sum(not v for v in bien.values())
    print('== una publicación con una simulación nueva (otro nombre en capas.json)')
    print('   pedidos de la tercera visita:', ', '.join(f'{n} {c}' for n, c in pedidos.items()))
    for que, v in bien.items():
        print(f'   {"bien" if v else "MAL "}  {que}')
    contexto.close()
    sitio.cerrar()

    # La pestaña que quedó abierta. El reloj de la página se fija a mano: el día del dato a las 15:00 de Paraguay.
    copiar(copia)
    sitio = Sitio(copia, cache='un-dia')
    dia = datetime.date.fromisoformat(json.loads((copia / 'datos' / 'capas.json').read_text())['ultimo_dato']['fecha'])
    hora = lambda dias, h, m=0: datetime.datetime(dia.year, dia.month, dia.day, h + 3, m, tzinfo=datetime.timezone.utc) + datetime.timedelta(days=dias)   # noqa: E731
    print('== una pestaña que quedó abierta')
    casos = []
    contexto = contexto_nuevo()
    pagina = abrir(contexto, sitio.url, hora(0, 15))
    antes = pagina.evaluate(VISTO)
    sitio.pedidos.clear()
    recargo = volver_a_la_pestania(pagina, hora(0, 15, 2), False)
    casos.append(('a los 2 minutos no pregunta nada', not recargo and not sitio.pedidos, f'pedidos: {sitio.pedidos}'))
    recargo = volver_a_la_pestania(pagina, hora(0, 15, 20), False)
    casos.append(('a los 20 minutos, sin datos nuevos: pregunta y se queda como está', not recargo and sitio.pedidos == [('/datos/capas.json', 304)], f'pedidos: {sitio.pedidos}'))
    nuevo = actualizar(copia)
    recargo = volver_a_la_pestania(pagina, hora(0, 16), True)
    visto = pagina.evaluate(VISTO)
    casos.append(('con datos nuevos el mismo día: se carga de nuevo y muestra el dato nuevo', recargo and abs(visto['nivel'] - nuevo) < 0.001 and visto['lugar'], f'{antes["nivel"]} → {visto["nivel"]} m · "{visto["cuadro"]}"'))
    recargo = volver_a_la_pestania(pagina, hora(2, 9), True)
    visto = pagina.evaluate(VISTO)
    casos.append(('dos días después, sin datos nuevos: se carga de nuevo y ya no dice "Hoy"', recargo and not visto['cuadro'].startswith('Hoy'), f'"{visto["cuadro"]}"'))
    recargo = volver_a_la_pestania(pagina, hora(2, 9, 30), False)
    casos.append(('y después no se recarga de nuevo', not recargo, f'pedidos: {sitio.pedidos[-1:]}'))
    for que, bien, detalle in casos:
        fallas += not bien
        print(f'   {"bien" if bien else "MAL "}  {que}  ({detalle})')
    contexto.close()
    sitio.cerrar()
lab.cerrar()
print('\ntodo bien' if not fallas else f'\n{fallas} comprobaciones fallaron')
sys.exit(1 if fallas else 0)
