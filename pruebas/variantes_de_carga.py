# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Arma las variantes de la página que se midieron para decidir cómo acelerar la carga (pedido 24, anexos/carga.md).

Son prototipos: salen del visor de hoy con reemplazos de texto y se escriben en la carpeta que se le pase. No tocan
el proyecto. Si `visor/index.html` cambió, algún reemplazo deja de calzar y el script lo dice.
BORRAR este archivo cuando se decidan las opciones 3 y 4. En el pedido 25 se hizo la 2 (la simulación en WebP) y las
otras dos quedaron para cuando haya tráfico.

Uso: uv run variantes_de_carga.py <carpeta de salida>
     Después: ./correr.sh medir_carga.py <carpeta>/actual:actual <carpeta>/paralelo:paralelo <carpeta>/todo:todo

- actual:    el visor como está.
- paralelo:  la biblioteca del mapa y los datos bajan a la vez, y el agua entra apenas está el estilo del mapa.
- todo:      además, la biblioteca del mapa, sus estilos y las letras servidos desde la carpeta de la página.

En las mediciones del 16-12-2026 la simulación del visor era PNG y había variantes con WebP ("webp" y
"paralelo-webp") y una "escalonada". Desde el pedido 25 el visor ya trae el WebP: aquellas variantes son ahora "actual"
y "paralelo". En las variantes en paralelo la simulación se pide cuando ya llegó capas.json, que es quien dice su nombre.
"""
import pathlib, re, shutil, sys, urllib.request

VISOR = pathlib.Path(__file__).resolve().parent.parent / 'visor'
SITIO = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else sys.exit(__doc__)
BIBLIOTECA = 'https://unpkg.com/maplibre-gl@5.24.2/dist/maplibre-gl.js'
LETRAS = 'https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600&family=Barlow+Condensed:wght@600&display=swap'
NAVEGADOR = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'
base = (VISOR / 'index.html').read_text()


def traer(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': NAVEGADOR}), timeout=60) as r:
        return r.read()


def cambiar(s, viejo, nuevo, veces=1):
    assert s.count(viejo) == veces, (s.count(viejo), viejo[:90])
    return s.replace(viejo, nuevo)


def paralelo(s):
    # La biblioteca deja de frenar a la página: se pide de entrada y se usa cuando llega.
    s = cambiar(s, f'<link href="{BIBLIOTECA[:-2]}css" rel="stylesheet">\n',
                f'<link href="{BIBLIOTECA[:-2]}css" rel="stylesheet">\n<link rel="preload" as="script" href="{BIBLIOTECA}">\n')
    s = cambiar(s, f'<script src="{BIBLIOTECA}"></script>\n', '')
    s = cambiar(s, re.search(r'const HASTA_EL_SCRIPT = .*?;\n', s)[0],
'''const PESO_DE_LA_BIBLIOTECA = 0.2, PESO_DE_LA_SIMULACION = 0.45, PESO_DEL_RELIEVE = 0.6;
// La carga inicial son tres cosas que bajan a la vez. Cuánto va cada una, de 0 a 1 (la simulación, null si no se puede medir).
const inicial = { biblioteca: 0, simulacion: 0, mapa: 0, relieve: false, mapaCompleto: false };

function avisarCargaInicial() {
  if (inicial.simulacion === 1 && inicial.mapaCompleto) { terminarCarga('inicio'); return; }
  const texto = inicial.simulacion !== 1 ? 'Cargando la simulación' : inicial.relieve ? 'Cargando el relieve' : 'Cargando el mapa';
  const avance = inicial.simulacion === null ? null
    : PESO_DE_LA_BIBLIOTECA * inicial.biblioteca + PESO_DE_LA_SIMULACION * inicial.simulacion + (1 - PESO_DE_LA_BIBLIOTECA - PESO_DE_LA_SIMULACION) * inicial.mapa;
  avisarCarga('inicio', texto, avance);
}

// La biblioteca del mapa se pide sin frenar a la página: el tablero arranca sin esperarla.
function pedirBiblioteca() {
  return new Promise((llego, fallo) => {
    const guion = document.createElement('script');
    guion.src = '@@BIBLIOTECA@@';
    guion.addEventListener('load', () => { inicial.biblioteca = 1; avisarCargaInicial(); llego(); });
    guion.addEventListener('error', () => fallo(new Error('no llegó la biblioteca del mapa')));
    document.head.append(guion);
  });
}
'''.replace('@@BIBLIOTECA@@', BIBLIOTECA))
    # La simulación: bajarla, preparar el lienzo y leerla son tres pasos sueltos.
    vieja = re.search(r'async function cargarSimulacion\(\) \{.*?\n\}\n', s, re.S)[0]
    assert 'pixeles = new Uint32Array(salida.data.buffer);' in vieja
    s = cambiar(s, vieja, '''// Es lo más pesado de la página: se baja por partes para poder mostrar cuánto va.
function bajarSimulacion() {
  return bajar(`datos/${capas.simulacion}`, GUARDADA, parte => { inicial.simulacion = parte === null ? null : 0.97 * parte; avisarCargaInicial(); });
}

// El lienzo donde se pinta el agua. Arranca vacío: el mapa lo puede usar antes de que llegue la simulación.
function prepararLienzo() {
  const [ancho, alto] = capas.tamanio;
  lienzo = Object.assign(document.createElement('canvas'), { width: ancho, height: alto });
  pincel = lienzo.getContext('2d');
  salida = pincel.createImageData(ancho, alto);
  pixeles = new Uint32Array(salida.data.buffer);
}

async function leerSimulacion(archivo) {
  const imagen = new Image();
  imagen.src = URL.createObjectURL(archivo);
  await imagen.decode();
  const [ancho, alto] = capas.tamanio;
  const lector = Object.assign(document.createElement('canvas'), { width: ancho, height: alto }).getContext('2d', { willReadFrequently: true });
  lector.drawImage(imagen, 0, 0);
  const datos = lector.getImageData(0, 0, ancho, alto).data;
  URL.revokeObjectURL(imagen.src);   // recién acá, con los píxeles ya leídos
  // Por píxel: lectura que lo moja (rojo) y la más baja a menos de una cuadra (verde), juntas en un número.
  const leidos = new Uint16Array(ancho * alto);
  for (let i = 0; i < leidos.length; i++) leidos[i] = datos[4 * i] << 8 | datos[4 * i + 1];
  indices = leidos;
}
''')
    s = cambiar(s, '''      const delMapa = conRelieve ? (1 - PESO_DEL_RELIEVE) * parte(t => !esRelieve(t)) + PESO_DEL_RELIEVE * parte(esRelieve) : parte(() => true);
      avisarCarga('inicio', faltaRelieve ? 'Cargando el relieve' : 'Cargando el mapa', HASTA_LA_SIMULACION + (1 - HASTA_LA_SIMULACION) * delMapa);
''', '''      inicial.mapa = conRelieve ? (1 - PESO_DEL_RELIEVE) * parte(t => !esRelieve(t)) + PESO_DEL_RELIEVE * parte(esRelieve) : parte(() => true);
      inicial.relieve = faltaRelieve;
      avisarCargaInicial();
''')
    s = cambiar(s, '''    completo = true;
    pedidas.clear();
    llegadas.clear();
    terminarCarga('inicio');
    terminarCarga('mapa');
''', '''    completo = true;
    pedidas.clear();
    llegadas.clear();
    inicial.mapa = 1;
    inicial.mapaCompleto = true;
    avisarCargaInicial();
    terminarCarga('mapa');
''')
    # El agua entra al mapa apenas está su estilo, sin esperar a que llegue el mapa de base entero.
    s = cambiar(s, "  mapa.on('load', () => {\n", "  mapa.once('style.load', () => {\n")
    viejo = re.search(r"async function iniciar\(\) \{.*?\n\}\n", s, re.S)[0]
    assert 'await cargarSimulacion();' in viejo and 'capasComoLlegaron = await respuesta.text();' in viejo
    s = cambiar(s, viejo, '''async function iniciar() {
  avisarCargaInicial();
  // La biblioteca del mapa se pide de entrada. La simulación, apenas llega capas.json, que dice cómo se llama su archivo.
  const biblioteca = pedirBiblioteca();
  biblioteca.catch(() => {});   // si falla se atiende abajo, al esperarla
  const respuesta = await fetch('datos/capas.json', SIN_DATO_VIEJO);
  if (!respuesta.ok) throw new Error(`capas.json: ${respuesta.status}`);
  capasComoLlegaron = await respuesta.text();
  capas = JSON.parse(capasComoLlegaron);
  const archivo = bajarSimulacion();
  archivo.catch(() => {});
  nivel = Number(location.hash.slice(1)) || capas.ultimo_dato.nivel;
  prepararRegla();
  prepararHoja();
  prepararAsa();
  // El tablero ya puede decir el nivel y dejar mover la regla: lo pesado llega después.
  elegir(nivel);
  dibujarEscala();
  document.fonts.ready.then(dibujarEscala);   // el rótulo de la escala se mide con la letra ya cargada
  prepararLienzo();
  // La simulación se pinta cuando llega, esté o no el mapa. El mapa se crea cuando llega su biblioteca, esté o no la simulación.
  const simulacion = archivo.then(leerSimulacion).then(() => { pintarSimulacion(); inicial.simulacion = 1; avisarCargaInicial(); });
  simulacion.catch(() => {});
  await biblioteca;
  prepararMapa();
  await simulacion;
}
''')
    assert 'HASTA_' not in s and 'cargarSimulacion' not in s
    return s


def propio(s, letras):
    # Biblioteca, estilos y letras desde la misma carpeta de la página; y la conexión al mapa de base, abierta de entrada.
    s = cambiar(s, '''<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600&family=Barlow+Condensed:wght@600&display=swap" rel="stylesheet">
''', '<link rel="preconnect" href="https://tiles.openfreemap.org" crossorigin>\n<style>\n' + letras + '</style>\n')
    s = cambiar(s, BIBLIOTECA[:-2] + 'css', 'lib/maplibre-gl.css')
    return s.replace(BIBLIOTECA, 'lib/maplibre-gl.js')


shutil.rmtree(SITIO, ignore_errors=True)
datos = SITIO / '_datos'
shutil.copytree(VISOR / 'datos', datos)

# Las letras: del estilo de Google Fonts se toman los juegos latinos, con sus archivos.
bloques, archivos = [], {}
for juego, bloque in re.findall(r'/\* ([a-z-]+) \*/\s*(@font-face \{.*?\})', traer(LETRAS).decode(), re.S):
    if juego not in ('latin', 'latin-ext'):
        continue
    familia = re.search(r"font-family: '([^']+)'", bloque)[1].lower().replace(' ', '-')
    url = re.search(r'url\((https://fonts\.gstatic\.com/[^)]+\.woff2)\)', bloque)[1]
    nombre = f"{familia}-{re.search(r'font-weight: (\d+)', bloque)[1]}-{juego}.woff2"
    archivos[nombre] = url
    bloques.append(bloque.replace(url, f'letras/{nombre}'))

# Cada variante: su página y con qué datos va.
variantes = {
    'actual': (base, '_datos'),
    'paralelo': (paralelo(base), '_datos'),
    'todo': (propio(paralelo(base), '\n'.join(bloques) + '\n'), '_datos'),
}
for nombre, (pagina, con_datos) in variantes.items():
    carpeta = SITIO / nombre
    carpeta.mkdir(parents=True)
    (carpeta / 'index.html').write_text(pagina)
    (carpeta / 'datos').symlink_to(f'../{con_datos}')
(SITIO / '_lib').mkdir()
for archivo in ('maplibre-gl.js', 'maplibre-gl.css'):
    (SITIO / '_lib' / archivo).write_bytes(traer(BIBLIOTECA.rsplit('/', 1)[0] + '/' + archivo))
(SITIO / '_letras').mkdir()
for nombre, url in archivos.items():
    (SITIO / '_letras' / nombre).write_bytes(traer(url))
(SITIO / 'todo' / 'lib').symlink_to('../_lib')
(SITIO / 'todo' / 'letras').symlink_to('../_letras')
print('variantes en', SITIO)
print('para medirlas: ./correr.sh medir_carga.py ' + ' '.join(f'{SITIO / n}:{n}' for n in variantes))
