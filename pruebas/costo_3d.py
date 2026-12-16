"""Cuánto cuesta el mapa en 3D contra 2D a tamaño de teléfono: lo que baja, cuánto tarda, memoria de video y fluidez.

El visor arranca en 2D si el aparato es un teléfono (toque y pantalla chica) y en 3D si no. Acá se abre la misma
ventana de teléfono dos veces, una con toque y otra sin, para tener los dos arranques con la misma página.
Uso: ./correr.sh costo_3d.py [dirección] [repeticiones]

De acá valen la memoria de video y la fluidez. Lo que baja y cuánto tarda salen cortos: el freno de red de Chrome
que usa este guion no alcanza ni cuenta las teselas que el mapa pide desde su hilo de trabajo. Para eso está
medir_carga.py, que pasa todo por una red lenta de mentira (red_lenta.py).
"""
import statistics, sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from lab import Lab

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765/'
VECES = int(sys.argv[2]) if len(sys.argv) > 2 else 3
VENTANA = {'width': 390, 'height': 664}
DENSIDAD = 3
# El perfil "móvil" de Lighthouse: 4G lento y un procesador 4 veces más lento que el de esta computadora.
RED_4G_LENTA = {'offline': False, 'latency': 150, 'downloadThroughput': 1.6 * 1024 * 1024 / 8, 'uploadThroughput': 750 * 1024 / 8}
FRENO_CPU = 4

# Cuenta los bytes de las texturas y de los lienzos intermedios que el mapa tiene vivos en la placa de video.
GANCHO = r'''(() => {
  const vivos = new Map(), atado = new WeakMap();
  const BYTES = { 6408: 4, 6407: 3, 6409: 1, 6406: 1, 6410: 2, 32856: 4, 32849: 3, 33321: 1, 33323: 2, 34842: 8, 34836: 16, 33189: 2, 33190: 3, 35056: 4, 36168: 1, 34041: 4, 6402: 2 };
  const de = gl => atado.get(gl) || atado.set(gl, {}).get(gl);
  for (const Clase of [window.WebGLRenderingContext, window.WebGL2RenderingContext]) {
    if (!Clase) continue;
    const p = Clase.prototype;
    const envolver = (nombre, antes) => { const original = p[nombre]; if (!original) return; p[nombre] = function (...a) { try { antes(this, a); } catch (e) {} return original.apply(this, a); }; };
    envolver('bindTexture', (gl, [destino, textura]) => { de(gl)['t' + destino] = textura; });
    envolver('bindRenderbuffer', (gl, [, rb]) => { de(gl).rb = rb; });
    envolver('texImage2D', (gl, a) => {
      const textura = de(gl)['t' + a[0]]; if (!textura || a[1] !== 0) return;
      let ancho, alto;
      if (a.length >= 9) { ancho = a[3]; alto = a[4]; } else { const f = a[5]; ancho = f.videoWidth || f.naturalWidth || f.width; alto = f.videoHeight || f.naturalHeight || f.height; }
      vivos.set(textura, { bytes: ancho * alto * (BYTES[a[2]] || 4), lado: Math.max(ancho, alto) });
    });
    envolver('texStorage2D', (gl, [destino, niveles, formato, ancho, alto]) => { const textura = de(gl)['t' + destino]; if (textura) vivos.set(textura, { bytes: ancho * alto * (BYTES[formato] || 4) * (niveles > 1 ? 4 / 3 : 1), lado: Math.max(ancho, alto) }); });
    envolver('generateMipmap', (gl, [destino]) => { const v = vivos.get(de(gl)['t' + destino]); if (v && !v.mip) { v.mip = true; v.bytes *= 4 / 3; } });
    envolver('renderbufferStorage', (gl, [, formato, ancho, alto]) => { const rb = de(gl).rb; if (rb) vivos.set(rb, { bytes: ancho * alto * (BYTES[formato] || 4), lado: Math.max(ancho, alto) }); });
    envolver('deleteTexture', (gl, [textura]) => vivos.delete(textura));
    envolver('deleteRenderbuffer', (gl, [rb]) => vivos.delete(rb));
  }
  window.__video = () => { let total = 0, grandes = 0; for (const v of vivos.values()) { total += v.bytes; if (v.lado >= 1024) grandes++; } return { objetos: vivos.size, de_1024_o_mas: grandes, mb: +(total / 1048576).toFixed(1) }; };
})();'''

LISTO = 'typeof mapaListo !== "undefined" && mapaListo && mapa.loaded() && mapa.areTilesLoaded() && !mapa.isMoving()'

# Mide el tiempo entre cuadros mientras pasa algo: mover la regla del nivel o mover el mapa.
CUADROS = '''async (que) => {
  const cuadros = []; let ultimo = performance.now(), sigue = true;
  const tic = t => { cuadros.push(t - ultimo); ultimo = t; if (sigue) requestAnimationFrame(tic); };
  await new Promise(r => requestAnimationFrame(t => { ultimo = t; requestAnimationFrame(tic); r(); }));
  if (que === 'regla') {
    // Un paso de 5 cm por cuadro, de 2 a 9 m y vuelta: como arrastrar la regla sin parar.
    const regla = document.getElementById('regla');
    const niveles = []; for (let n = 2; n <= 9.001; n += 0.05) niveles.push(+n.toFixed(2));
    for (const n of [...niveles, ...niveles.reverse()]) {
      regla.value = n; regla.dispatchEvent(new Event('input', { bubbles: true }));
      await new Promise(r => requestAnimationFrame(r));
    }
  } else {
    // Un paseo: acercarse al Bañado Sur y volver.
    const ida = mapa.getCenter(), z = mapa.getZoom();
    await new Promise(r => { mapa.once('moveend', r); mapa.easeTo({ center: [-57.652, -25.318], zoom: z + 1.8, duration: 2500, easing: t => t }); });
    await new Promise(r => { mapa.once('moveend', r); mapa.easeTo({ center: ida, zoom: z, duration: 2500, easing: t => t }); });
  }
  sigue = false;
  cuadros.shift();
  const orden = [...cuadros].sort((a, b) => a - b), total = cuadros.reduce((a, b) => a + b, 0);
  return { cuadros: cuadros.length, por_segundo: +(1000 * cuadros.length / total).toFixed(1), mediana_ms: +orden[Math.floor(orden.length / 2)].toFixed(1),
    p95_ms: +orden[Math.floor(orden.length * 0.95)].toFixed(1), peor_ms: +orden[orden.length - 1].toFixed(1), lentos: cuadros.filter(c => c > 50).length };
}'''


def grupo(url):
    if 'mapterhorn' in url: return 'relieve'
    if 'openfreemap' in url: return 'mapa base'
    if 'unpkg' in url: return 'biblioteca'
    if 'fonts.g' in url: return 'letras'
    if '/datos/fotos/' in url: return 'foto satelital'
    if '127.0.0.1' in url: return 'visor'
    return 'otro'


def abrir(lab, tactil, red=None, freno=1):
    contexto = lab.navegador.new_context(viewport=VENTANA, device_scale_factor=DENSIDAD, has_touch=tactil, is_mobile=tactil, locale='es-PY')
    contexto.add_init_script("localStorage.setItem('aviso-leido', '1')")
    contexto.add_init_script(GANCHO)
    p = contexto.new_page()
    p.on('pageerror', lambda e: lab.errores.append(f'excepción: {e}'))
    cdp = contexto.new_cdp_session(p)
    cdp.send('Network.enable'); cdp.send('Network.setCacheDisabled', {'cacheDisabled': True})
    if red: cdp.send('Network.emulateNetworkConditions', red)
    if freno > 1: cdp.send('Emulation.setCPUThrottlingRate', {'rate': freno})
    pedidos, bajado = {}, {}
    cdp.on('Network.requestWillBeSent', lambda e: pedidos.__setitem__(e['requestId'], e['request']['url']))
    cdp.on('Network.loadingFinished', lambda e: bajado.__setitem__(e['requestId'], e['encodedDataLength']))
    inicio = time.time()
    p.goto(URL, wait_until='commit')
    p.wait_for_function(LISTO, timeout=180000, polling=100)
    tardo = time.time() - inicio
    p.wait_for_timeout(1500)   # lo que el mapa pide de más cuando ya parece listo
    por_grupo = {}
    for pedido, url in pedidos.items():
        g = por_grupo.setdefault(grupo(url), [0, 0]); g[0] += 1; g[1] += bajado.get(pedido, 0)
    return p, cdp, tardo, por_grupo


def resumen(por_grupo):
    total = sum(b for _, b in por_grupo.values()); pedidos = sum(n for n, _ in por_grupo.values())
    partes = ', '.join(f'{g} {n} ped. {b / 1024:.0f} kB' for g, (n, b) in sorted(por_grupo.items(), key=lambda x: -x[1][1]))
    return total, pedidos, partes


lab = Lab('costo-3d')
print(f'{URL} · ventana {VENTANA["width"]} × {VENTANA["height"]} a densidad {DENSIDAD} · {VECES} repeticiones\n')
for nombre, tactil in (('3D (arranque sin toque)', False), ('2D (arranque de teléfono)', True)):
    print(f'== {nombre}')
    # 1. Lo que baja, con la red de esta computadora y sin nada guardado.
    totales = []
    for i in range(VECES):
        p, cdp, tardo, por_grupo = abrir(lab, tactil)
        total, pedidos, partes = resumen(por_grupo); totales.append(total)
        if i == 0:
            print('   arrancó en', p.evaluate('document.getElementById("ver-3d").checked ? "3D" : "2D"'), '· inclinación', p.evaluate('mapa.getPitch()'), '· relieve', p.evaluate('!!mapa.getTerrain()'))
            print(f'   baja: {pedidos} pedidos, {total / 1048576:.2f} MB  ({partes})')
            cdp.send('HeapProfiler.collectGarbage')
            print('   memoria de video (texturas y lienzos intermedios):', p.evaluate('__video()'), '· memoria de JavaScript:', round(cdp.send('Runtime.getHeapUsage')['usedSize'] / 1048576), 'MB')
        p.context.close()
    print(f'   baja, en {VECES} corridas: {[round(t / 1048576, 2) for t in totales]} MB')
    # 2. Cuánto tarda el mapa en quedar completo con 4G lento y procesador frenado.
    tiempos = []
    for i in range(VECES):
        p, cdp, tardo, _ = abrir(lab, tactil, RED_4G_LENTA, FRENO_CPU); tiempos.append(tardo); p.context.close()
    print(f'   mapa completo con 4G lento y procesador ÷{FRENO_CPU}: {[round(t, 1) for t in tiempos]} s (mediana {statistics.median(tiempos):.1f} s)')
    # 3. Fluidez con el procesador frenado (la placa de video no se puede frenar).
    for freno in (1, FRENO_CPU):
        p, cdp, _, _ = abrir(lab, tactil, None, freno)
        for que in ('regla', 'mapa'):
            p.wait_for_function(LISTO, timeout=60000); p.wait_for_timeout(500)
            print(f'   procesador ÷{freno}, moviendo {que:5s}:', p.evaluate(CUADROS, que))
        print(f'   procesador ÷{freno}, memoria de video después de moverse:', p.evaluate('__video()'))
        p.context.close()
    print()
lab.cerrar()
