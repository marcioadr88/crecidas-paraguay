"""Cuánto tarda y cuánto baja el visor en un teléfono con mala conexión, en la primera visita y en la siguiente.

Sirve cada carpeta como un alojamiento de verdad (sitio.py) y la abre a tamaño de teléfono a través de una red lenta
de mentira (red_lenta.py), con el procesador frenado ÷4. Con más de una carpeta, compara versiones de la página.
Uso: ./correr.sh medir_carga.py [--veces 3] [--red 4g,3g] [--3d | --tableta] [--republicar] [carpeta[:nombre] ...]
     --3d abre la misma ventana de teléfono sin toque, que así arranca en 3D: sirve para comparar 2D con 3D.
     --republicar le cambia la fecha a todos los archivos antes de la segunda visita, sin tocar su contenido. Es lo
       que hace GitHub Pages en cada publicación: así la segunda visita es la de quien vuelve al día siguiente.
     Sin carpetas mide ../visor. Para no torcer los tiempos, no correr otra cosa pesada a la vez.

Qué anota de cada visita, en segundos desde que se pide la página:
- pintura:  lo primero que se ve (el tablero vacío y el cartel de carga);
- tablero:  el tablero ya dice el nivel y deja mover la regla;
- agua:     el agua de la simulación ya está en el mapa;
- completo: llegó todo lo de Asunción: el mapa de base entero y la simulación.
- resto: llegó también lo que se baja después, si baja algo: las partes vecinas que ya se ven o están por verse.
Los bytes son los que pasaron por la red (con su cifrado), contados en el proxy, por servidor.
"""
import os, statistics, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from lab import Lab
from red_lenta import RedLenta, PERFILES
from sitio import Sitio

FRENO_CPU = 4
TELEFONO = dict(viewport={'width': 390, 'height': 664}, device_scale_factor=3, has_touch=True, is_mobile=True)      # arranca en 2D
TABLETA = dict(viewport={'width': 768, 'height': 1024}, device_scale_factor=2, has_touch=True, is_mobile=True)     # arranca en 3D
# La suma de control de la simulación, igual que en carga.py: tiene que dar lo mismo en todas las versiones.
PEDAZOS = "(typeof pedazos === 'undefined' ? [{ indices }] : pedazos)"   # las versiones de antes del 22-12-2026 tenían uno solo
SUMA = PEDAZOS + '.filter(p => p.indices).map(({ indices }) => { let h = 2166136261; for (let i = 0; i < indices.length; i++) { h ^= indices[i]; h = Math.imul(h, 16777619); } return h >>> 0; })'

# Corre dentro de la página desde antes que sus scripts y anota cuándo pasa cada cosa.
MARCAS = '''(() => {
  const m = window.__marcas = {};
  const anotar = k => { if (!(k in m)) m[k] = Math.round(performance.now()); };
  try {
    new PerformanceObserver(l => { for (const e of l.getEntries()) if (e.name === 'first-contentful-paint') m.pintura = Math.round(e.startTime); })
      .observe({ type: 'paint', buffered: true });
  } catch (e) {}
  const mirar = () => {
    try {
      if (document.querySelector('.marca')) anotar('tablero');
      if (typeof mapa !== 'undefined' && mapa) {
        const entero = mapa.loaded() && mapa.areTilesLoaded();
        const conAgua = mapaListo && !!PEDAZOS[0].indices;   // el de Asunción: los otros llegan después
        if (conAgua) anotar('agua');
        if (conAgua && entero && !mapa.isMoving()) anotar('completo');
        if (m.completo && (PEDAZOS.every(p => p.indices) || (typeof traerCercanos === 'function' && uso.completo && !PEDAZOS.some(p => p.bajando)))) anotar('resto');
      }
    } catch (e) {}
    if (!m.resto) requestAnimationFrame(mirar);
  };
  requestAnimationFrame(mirar);
})();'''.replace('PEDAZOS', PEDAZOS)
PASOS = ('pintura', 'tablero', 'agua', 'completo', 'resto')


def grupo(servidor):
    if servidor == '127.0.0.1': return 'visor'
    if 'unpkg' in servidor: return 'biblioteca'
    if 'fonts.g' in servidor: return 'letras'
    if 'openfreemap' in servidor: return 'mapa base'
    if 'mapterhorn' in servidor: return 'relieve'
    return f'otro ({servidor})'


def visitar(lab, red, contexto, url):
    red.reiniciar()
    pagina = contexto.new_page()
    pagina.on('pageerror', lambda e: lab.errores.append(f'excepción: {e}'))
    cdp = contexto.new_cdp_session(pagina)
    cdp.send('Emulation.setCPUThrottlingRate', {'rate': FRENO_CPU})
    pagina.goto(url, wait_until='commit', timeout=120000)
    pagina.wait_for_function('window.__marcas && __marcas.resto', timeout=400000, polling=250)
    pagina.wait_for_timeout(2500)   # lo que el mapa todavía pide cuando ya parece listo
    marcas = pagina.evaluate('__marcas')
    suma = pagina.evaluate(SUMA)
    por_grupo = {}
    for servidor, cuanto in red.bajado.items():
        por_grupo[grupo(servidor)] = por_grupo.get(grupo(servidor), 0) + cuanto
    conexiones = sum(red.conexiones.values())
    pagina.close()
    return marcas, por_grupo, conexiones, suma


def republicar(carpeta):
    for donde, _, archivos in os.walk(carpeta, followlinks=True):
        for archivo in archivos:
            os.utime(os.path.join(donde, archivo))


def mediana(valores):
    return statistics.median(valores) if valores else float('nan')


args = sys.argv[1:]
veces, redes, aparato, publicar_de_nuevo = 3, ['4g', '3g'], TELEFONO, False
carpetas = []
while args:
    a = args.pop(0)
    if a == '--veces': veces = int(args.pop(0))
    elif a == '--red': redes = args.pop(0).split(',')
    elif a == '--tableta': aparato = TABLETA
    elif a == '--republicar': publicar_de_nuevo = True
    elif a == '--3d': aparato = dict(TELEFONO, has_touch=False, is_mobile=False)
    else: carpetas.append(a)
carpetas = carpetas or [str(pathlib.Path(__file__).resolve().parent.parent / 'visor') + ':visor']
versiones = []
for c in carpetas:
    ruta, _, nombre = c.partition(':')
    versiones.append((nombre or pathlib.Path(ruta).name, Sitio(ruta, cache='preguntar')))

print(f'{aparato["viewport"]["width"]} × {aparato["viewport"]["height"]} a densidad {aparato["device_scale_factor"]}, {"con" if aparato["has_touch"] else "sin"} toque, procesador ÷{FRENO_CPU}, {veces} visitas por versión\n')
for clave in redes:
    red = RedLenta(clave)
    puerto = red.arrancar()
    nombre_red, ida_y_vuelta, bajada, subida = PERFILES[clave]
    lab = Lab('medir-carga', argumentos=[f'--proxy-server=socks5://127.0.0.1:{puerto}', '--proxy-bypass-list=<-loopback>'])
    print(f'== {nombre_red}: ida y vuelta de {ida_y_vuelta} ms, baja a {bajada / 8:.0f} kB/s, sube a {subida / 8:.0f} kB/s')
    filas = []
    for nombre, sitio in versiones:
        primeras, segundas = [], []
        for i in range(veces):
            contexto = lab.navegador.new_context(locale='es-PY', **aparato)
            contexto.add_init_script("localStorage.setItem('aviso-leido', '1')")
            contexto.add_init_script(MARCAS)
            primeras.append(visitar(lab, red, contexto, sitio.url))
            if publicar_de_nuevo:
                republicar(sitio.carpeta)
            segundas.append(visitar(lab, red, contexto, sitio.url))   # mismo navegador: con lo que guardó de la primera
            contexto.close()
        filas.append((nombre, primeras, segundas))
        for titulo, visitas in (('primera visita', primeras), ('segunda, tras publicar' if publicar_de_nuevo else 'segunda visita', segundas)):
            tiempos = {p: [v[0].get(p, float('nan')) / 1000 for v in visitas] for p in PASOS}
            total = [sum(v[1].values()) / 1024 for v in visitas]
            partes = ', '.join(f'{g} {b / 1024:.0f}' for g, b in sorted(visitas[0][1].items(), key=lambda x: -x[1]))
            print(f'   {nombre:16s} {titulo}: ' + ' · '.join(f'{p} {mediana(tiempos[p]):.1f}' for p in PASOS)
                  + f' s · completo en cada visita {[round(t, 1) for t in tiempos["completo"]]}')
            print(f'   {"":16s} baja {mediana(total):.0f} kB ({partes}) · {visitas[0][2]} conexiones · suma de control {visitas[0][3]}')
    print(f'\n   {nombre_red}, medianas en segundos'.ljust(34) + ''.join(p.rjust(10) for p in PASOS) + 'baja kB'.rjust(10) + '   | segunda visita: completo, baja kB')
    for nombre, primeras, segundas in filas:
        print('   ' + nombre.ljust(31) + ''.join(f'{mediana([v[0].get(p, float("nan")) / 1000 for v in primeras]):10.1f}' for p in PASOS)
              + f'{mediana([sum(v[1].values()) / 1024 for v in primeras]):10.0f}'
              + f'   | {mediana([v[0]["completo"] / 1000 for v in segundas]):6.1f} {mediana([sum(v[1].values()) / 1024 for v in segundas]):8.0f}')
    print()
    lab.cerrar()
