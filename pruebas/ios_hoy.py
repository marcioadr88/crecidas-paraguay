"""El cuadro "Hoy" y las marcas de esta crecida, con el dedo, en Safari de un simulador de iOS.

También dice la suma de control de la simulación tal como la leyó Safari: si se toca cómo se baja o se lee la simulación, tiene que dar lo mismo que antes.
Uso: ios_hoy.py <UDID> <nombre> [dirección]
"""
import sys, time, atexit
from ios import Safari
udid, nombre = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'iphone'
url = sys.argv[3] if len(sys.argv) > 3 else 'http://127.0.0.1:8765/'
s = Safari(udid, 'ios'); atexit.register(s.__exit__)
s.ir(url); time.sleep(1)
s.js('localStorage.setItem("aviso-leido", "1"); location.reload()'); time.sleep(2)
s.esperar_mapa(2)
ESTADO = '''return { nivel, marca: marcaElegida && marcaElegida.titulo, foto: fotoActiva && fotoActiva.id, enlace: location.hash,
  dice: document.getElementById('contexto').textContent, pines: document.getElementById('de-que-crecida').textContent,
  alto: Math.round(document.querySelector('.tablero').getBoundingClientRect().height) }'''
MARCAS = '''return [...document.querySelectorAll('.marca')].slice(0, 3).map(b => { const r = b.getBoundingClientRect();
  return { texto: b.textContent.replace(/\\s+/g, ' ').trim(), ancho: Math.round(r.width), alto: Math.round(r.height),
    cortado: [...b.querySelectorAll('span, b, i, em')].some(e => e.scrollWidth > e.clientWidth + 1), apretada: b.getAttribute('aria-pressed') }; })'''
SUMA = 'return pedazos.filter(p => p.indices).map(({ indices }) => { let h = 2166136261; for (let i = 0; i < indices.length; i++) { h ^= indices[i]; h = Math.imul(h, 16777619); } return [indices.length, h >>> 0]; });'


def tocar_marca(titulo):
    """Trae la marca al medio de su fila, por script, y la toca con el dedo."""
    s.js('''const b = marcas.find(m => m.titulo === arguments[0]).boton; b.scrollIntoView({ inline: 'center', block: 'nearest' }); b.id = 'm-prueba';
            for (const otro of document.querySelectorAll('.marca')) if (otro !== b) otro.removeAttribute('id');''', titulo)
    time.sleep(0.8)
    como = s.tocar('#m-prueba'); time.sleep(1.5)
    return como


print('ventana', s.js('return [innerWidth, innerHeight, disposicion(), document.getElementById("ver-3d").checked ? "3D" : "2D"]'))
print('simulación leída [píxeles, suma]:', s.js(SUMA))
print('primeras marcas:')
for m in s.js(MARCAS):
    print('   ', m)
print('al entrar            ', s.js(ESTADO)); s.foto(f'{nombre}-hoy-0-inicio')
titulos = s.js('return marcas.map(m => m.titulo)')
print('marcas:', titulos)
print('toque en "Última foto satelital":', tocar_marca('Última foto satelital'), s.js(ESTADO)); s.foto(f'{nombre}-hoy-1-ultima-foto')
print('toque en "Crecida de 2014":', tocar_marca('Crecida de 2014'), s.js(ESTADO)); s.foto(f'{nombre}-hoy-2-2014')
print('toque en la marca del dato:', tocar_marca(titulos[0]), s.js(ESTADO)); s.foto(f'{nombre}-hoy-3-hoy')
print('caché: pedidos de datos con no-cache →', s.js('return [SIN_DATO_VIEJO.cache, typeof ponerAlDia]'))
