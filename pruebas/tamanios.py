"""Capturas del visor en varios tamaños: estado normal y con la foto satelital."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from lab import Lab, TAMANIOS

carpeta = sys.argv[1] if len(sys.argv) > 1 else 'tamanios'
tamanios = sys.argv[2].split(',') if len(sys.argv) > 2 else list(TAMANIOS)
lab = Lab(carpeta)
MEDIR = '''() => { const t = document.getElementById('tablero'), r = t.getBoundingClientRect();
  // los botones del mapa no pueden quedar encima del tablero ni de los créditos, ni salirse de la ventana
  const pisa = (a, b) => a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
  const botones = [...document.querySelectorAll('.maplibregl-ctrl-top-right button')].map(b => b.getBoundingClientRect());
  const creditos = document.querySelector('.maplibregl-ctrl-attrib').getBoundingClientRect();
  const mal = botones.some(b => pisa(b, r) || pisa(b, creditos) || b.top < 0 || b.left < 0 || b.right > innerWidth || b.bottom > innerHeight);
  return { forma: disposicion(), arranca: document.getElementById('ver-3d').checked ? '3D' : '2D', tablero: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)], desborda: t.scrollHeight > t.clientHeight + 1, margen: mapa.getPadding(),
    botones: botones.length + (mal ? ' TAPADOS' : ' libres') }; }'''
for tamanio in tamanios:
    p = lab.abrir(tamanio)
    print(tamanio, p.viewport_size, p.evaluate(MEDIR))
    lab.foto(p, f'{tamanio}-1-normal')
    p.evaluate('marcas.find(m => m.titulo === "Crecida de 2014").boton.click()')   # una marca con foto: el tablero crece
    p.evaluate('''() => { const c = document.getElementById("opacidad"); c.value = 0.6; c.dispatchEvent(new Event("input")); }''')
    p.wait_for_function('enMapa !== ""', timeout=30000)
    lab.esperar_mapa(p, 600)
    print('   con foto', p.evaluate(MEDIR))
    lab.foto(p, f'{tamanio}-2-foto')
    p.context.close()
lab.cerrar()
