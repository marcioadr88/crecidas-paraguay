"""El cartel de carga: qué dice y cuánto marca mientras llegan la simulación, el mapa, el relieve y la foto, qué hace si algo
falla y dónde queda en cada tamaño de pantalla. También el texto "Cargando la foto…" de las fotos de prensa.

Uso: ./correr.sh carga.py [carpeta]
"""
import re, sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from lab import Lab

URL = 'http://127.0.0.1:8765/'
lab = Lab(sys.argv[1] if len(sys.argv) > 1 else 'carga')
# El perfil "móvil" de Lighthouse: 4G lento y un procesador 4 veces más lento que el de esta computadora.
RED_4G_LENTA = {'offline': False, 'latency': 150, 'downloadThroughput': 1.6 * 1024 * 1024 / 8, 'uploadThroughput': 750 * 1024 / 8}
LISTO = 'typeof mapaListo !== "undefined" && mapaListo && mapa.loaded() && mapa.areTilesLoaded() && !mapa.isMoving() && uso.completo && !pedazos.some(p => p.bajando)'
CARTEL = '''() => { const c = document.getElementById('carga'); if (!c) return null; const e = getComputedStyle(c);
  return [e.visibility === 'visible' && +e.opacity > 0.5, document.getElementById('carga-texto').textContent,
          c.classList.contains('sin-medida') ? 'va y viene' : c.classList.contains('fallo') ? 'falla' : Math.round(100 * (parseFloat(c.style.getPropertyValue('--avance')) || 0))]; }'''


def abrir(tamanio, lenta=True, antes=None, espera_carga=True):
    ancho, alto, densidad, tactil = tamanio
    c = lab.navegador.new_context(viewport={'width': ancho, 'height': alto}, device_scale_factor=densidad, has_touch=tactil, is_mobile=tactil, locale='es-PY')
    c.add_init_script("localStorage.setItem('aviso-leido', '1')")
    p = c.new_page()
    p.on('pageerror', lambda e: lab.errores.append(f'excepción: {e}'))
    cdp = c.new_cdp_session(p)
    cdp.send('Network.enable'); cdp.send('Network.setCacheDisabled', {'cacheDisabled': True})
    if lenta:
        cdp.send('Network.emulateNetworkConditions', RED_4G_LENTA); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    if antes: antes(p)
    p.goto(URL, wait_until='commit')
    return p, cdp


def seguir(p, hasta, tope=60, fotos=None):
    """Anota el cartel cada 150 ms hasta que se cumpla `hasta` y el cartel se haya ido. Devuelve los cambios, con su segundo."""
    inicio, cambios, ultimo, sacadas = time.time(), [], None, set()
    while time.time() - inicio < tope:
        try:
            ahora = p.evaluate(CARTEL)
        except Exception:
            ahora = None   # la página todavía no tiene documento
        t = time.time() - inicio
        if ahora != ultimo:
            cambios.append((round(t, 1), ahora)); ultimo = ahora
        for nombre, segundo in (fotos or {}).items():
            if t >= segundo and nombre not in sacadas:
                sacadas.add(nombre); lab.foto(p, nombre)
        if ahora and not ahora[0] and p.evaluate(f'!!({hasta})'):
            break
        p.wait_for_timeout(150)
    return cambios


def contar(titulo, cambios):
    print(f'== {titulo}')
    # Las partes del mapa que llegan después de la carga inicial tienen su propia barra: se miran aparte.
    medidas = [[c[2] for _, c in cambios if c and c[0] and isinstance(c[2], int) and (c[1] == 'Cargando esta parte del mapa') == resto] for resto in (False, True)]
    textos = list(dict.fromkeys(c[1] for _, c in cambios if c and c[0]))
    for t, c in cambios:
        print(f'   {t:5.1f} s  {"a la vista" if c and c[0] else "oculto    "}  {c[1] if c else "(sin página)":34s} {c[2] if c else ""}')
    print('   textos:', textos, '· la barra nunca retrocede:', all(m == sorted(m) for m in medidas), '· termina oculto:', bool(cambios[-1][1]) and not cambios[-1][1][0])


TEL, ESCRITORIO = (390, 664, 3, True), (1440, 900, 1, False)

# 1. Carga inicial en teléfono (arranca en 2D) con 4G lento
p, cdp = abrir(TEL)
contar('teléfono, carga inicial con 4G lento', seguir(p, LISTO, fotos={'tel-1-simulacion': 3.0, 'tel-2-mapa': 7.5}))
# 2. Ahí mismo, pasar a 3D: baja el relieve
p.tap('.vista')
contar('teléfono, al pasar a 3D con 4G lento', seguir(p, LISTO, fotos={'tel-3-relieve': 2.0}))
# 3. Ahí mismo, una foto satelital
p.evaluate('marcas.find(m => m.titulo === "Crecida de 2014").boton.click()'); p.wait_for_timeout(300)
p.evaluate('''() => { const o = document.getElementById('opacidad'); o.value = 0.8; o.dispatchEvent(new Event('input', { bubbles: true })); }''')
contar('teléfono, foto satelital de 2014 con 4G lento', seguir(p, LISTO + ' && enMapa !== ""', fotos={'tel-4-foto': 1.2}))
p.context.close()

# 3b. Ir a otra ciudad del mapa, que todavía no se bajó
p, cdp = abrir(TEL)
seguir(p, LISTO)
p.evaluate("irALugar('villeta')")
contar('teléfono, ir de Asunción a Villeta con 4G lento', seguir(p, LISTO + " && pedazos.filter(p => aLaVista(p)).every(p => p.indices)", fotos={'tel-5-villeta': 1.5}))
p.context.close()

# 4. Carga inicial en computadora (arranca en 3D) con 4G lento
p, cdp = abrir(ESCRITORIO)
contar('computadora, carga inicial con 4G lento', seguir(p, LISTO, fotos={'esc-1-simulacion': 3.0, 'esc-2-relieve': 9.5}))
p.context.close()

# 5. Con la red de esta computadora
p, cdp = abrir(TEL, lenta=False)
contar('teléfono, carga inicial sin frenar la red', seguir(p, LISTO))
# acercar el mapa con buena conexión: las teselas nuevas llegan en menos de un segundo y el cartel no aparece
p.evaluate('void mapa.easeTo({ zoom: 13.4, duration: 600 })')
contar('teléfono, acercar el mapa sin frenar la red', seguir(p, LISTO))
# la simulación tiene que quedar igual que cuando la imagen se pedía directo: mismo largo y misma suma
p.evaluate('traerPedazos(pedazos)'); p.wait_for_function('pedazos.every(p => p.indices)', timeout=20000)
print('   simulación leída [píxeles, suma] de cada pedazo:', p.evaluate('''() => pedazos.map(({ indices }) => { let h = 2166136261; for (let i = 0; i < indices.length; i++) { h ^= indices[i]; h = Math.imul(h, 16777619); } return [indices.length, h >>> 0]; })'''))
p.context.close()

# 6. Antes de que corra el script: la biblioteca del mapa tarda. Se la retiene, se mira el cartel y se la suelta.
retenidas = []
p, cdp = abrir(TEL, lenta=False, antes=lambda p: p.route('**/maplibre-gl.js', lambda ruta: retenidas.append(ruta)))
p.wait_for_timeout(2000)
print('== con la biblioteca del mapa retenida 2 s:', p.evaluate(CARTEL), '· nivel en el tablero:', repr(p.evaluate('document.getElementById("nivel").textContent')),
      '· documento corrido:', p.evaluate('scrollY'), 'px · cartel a', p.evaluate('Math.round(document.getElementById("carga").getBoundingClientRect().top)'), 'px del borde de arriba')
lab.foto(p, 'tel-5-antes-del-script')
retenidas[0].continue_()
contar('teléfono, al soltar la biblioteca', seguir(p, LISTO))
p.context.close()

# 7. El mapa de base no responde
p, cdp = abrir(TEL, lenta=False, antes=lambda p: p.route('**/styles/liberty', lambda ruta: ruta.abort()))
p.wait_for_timeout(4000)
print('== el mapa de base no responde:', p.evaluate(CARTEL)); lab.foto(p, 'tel-6-sin-mapa-de-base')
p.context.close()

# 8. La simulación no llega
p, cdp = abrir(TEL, lenta=False, antes=lambda p: p.route('**/datos/simulacion-*.webp', lambda ruta: ruta.abort()))
p.wait_for_timeout(3000)
print('== la simulación no llega: cartel', p.evaluate(CARTEL), '· tablero:', p.evaluate('document.getElementById("contexto").textContent'))
p.context.close()

# 9. La biblioteca del mapa no llega
p, cdp = abrir(TEL, lenta=False, antes=lambda p: p.route('**/maplibre-gl.js', lambda ruta: ruta.abort()))
p.wait_for_timeout(3000)
print('== la biblioteca del mapa no llega: cartel', p.evaluate(CARTEL), '· tablero:', p.evaluate('document.getElementById("contexto").textContent'))
p.context.close()

# 10. Una tesela del relieve falla: el cartel no se queda esperándola
fallidas = []
def cortar_una(p):
    def una(ruta):
        if not fallidas:
            fallidas.append(ruta.request.url); ruta.abort()
        else:
            ruta.continue_()
    p.route(re.compile(r'tiles\.mapterhorn\.com'), una)
p, cdp = abrir(ESCRITORIO, lenta=False, antes=cortar_una)
cambios = seguir(p, LISTO, tope=30)
print('== teselas del relieve cortadas a propósito:', len(fallidas), '· el cartel termina', 'oculto' if cambios[-1][1] and not cambios[-1][1][0] else 'A LA VISTA', 'a los', cambios[-1][0], 's')
p.context.close()

# 11. Una foto de prensa que tarda: el marco dice que está cargando
retenidas = []
p, cdp = abrir(TEL, lenta=False)
p.wait_for_function(LISTO, timeout=60000)
con_foto = p.evaluate('fetch("datos/lugares.geojson").then(r => r.json()).then(g => g.features.map(f => f.properties).find(q => q.imagen))')
p.route(con_foto['imagen'], lambda ruta: retenidas.append(ruta))
p.evaluate('q => abrirLugar({ features: [{ properties: { ...q, nivel: Number(q.nivel) }, geometry: { coordinates: [-57.63, -25.28] } }] })', con_foto)
p.wait_for_timeout(900)
MARCO = '() => { const m = document.querySelector("#ficha .foto"); return m && [m.classList.contains("cargando"), getComputedStyle(m, "::before").content]; }'
print('== foto de prensa retenida:', p.evaluate(MARCO)); lab.foto(p, 'tel-7-foto-de-prensa-cargando')
retenidas[0].continue_()
p.wait_for_function('document.querySelector("#ficha .foto img")?.complete && document.querySelector("#ficha .foto img").naturalWidth > 0', timeout=30000)
print('   al llegar:', p.evaluate(MARCO)); lab.foto(p, 'tel-8-foto-de-prensa')
p.context.close()

# 12. Dónde queda el cartel en cada pantalla, con cada texto: sin pisar los botones del mapa ni el tablero y dentro de la ventana
GEOMETRIA = '''async textos => {
  const caja = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map(Math.round); };
  const pisa = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
  const salida = [];
  for (const texto of textos) {
    avisarCarga('prueba', texto, 0.5);
    await new Promise(r => setTimeout(r, 1400));
    const cartel = document.getElementById('carga'), c = caja(cartel);
    const otros = [...document.querySelectorAll('.maplibregl-ctrl-top-right .maplibregl-ctrl, #tablero')].map(caja);
    salida.push([texto, c, getComputedStyle(cartel).visibility, Math.round(cartel.offsetHeight),
      otros.some(o => pisa(c, o)) ? 'PISA' : 'libre', c[0] >= 0 && c[1] >= 0 && c[2] <= innerWidth && c[3] <= innerHeight ? 'adentro' : 'SE SALE']);
    terminarCarga('prueba');
    await new Promise(r => setTimeout(r, 400));
  }
  return salida;
}'''
TEXTOS = ['Cargando la simulación', 'Cargando el relieve', 'Cargando la foto']
print('== dónde queda el cartel [izquierda, arriba, derecha, abajo], en píxeles de la ventana')
for nombre, tam in (('teléfono 320×568', (320, 568, 2, True)), ('teléfono 360×560', (360, 560, 3, True)), ('teléfono 390×664', TEL), ('tableta 768×1024', (768, 1024, 2, True)),
                    ('teléfono acostado 844×390', (844, 390, 3, True)), ('portátil baja 1366×640', (1366, 640, 1, False)), ('computadora 1000×660', (1000, 660, 1, False)),
                    ('computadora 1440×900', ESCRITORIO)):
    p, cdp = abrir(tam, lenta=False)
    p.wait_for_function(LISTO, timeout=60000); p.wait_for_timeout(600)
    print(f'   {nombre:26s} {p.evaluate("disposicion()"):8s}', ' · '.join(f'{t.replace("Cargando ", "")}: {c} alto {alto} {v} {pisa} {adentro}' for t, c, v, alto, pisa, adentro in p.evaluate(GEOMETRIA, TEXTOS)))
    p.evaluate('avisarCarga("prueba", "Cargando el relieve", 0.6)'); p.wait_for_timeout(1400); lab.foto(p, 'lugar-' + nombre.split()[-1])
    p.context.close()

# Los avisos de la consola por lo que se cortó a propósito no son fallas de la página.
lab.errores = [e for e in lab.errores if not any(t in e for t in ('Failed to fetch', 'maplibregl is not defined'))]
lab.cerrar()
