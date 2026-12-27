"""Ayuda (pedido 47): los lugares para donar, retirar comida, albergues y salud, y el formulario para sumar uno.

Necesita la página servida como en Cloudflare, con el Worker y la base de prueba, que queda en .wrangler/ y no es la de verdad:
    npx wrangler d1 migrations apply crecidas-ayuda --local
    npx wrangler dev --ip 127.0.0.1 --port 8787

    ./correr.sh ayuda.py api         el Worker: qué acepta, qué rechaza, y cuándo sale un lugar
    ./correr.sh ayuda.py telefono    390 × 664 con toque: entrar, filtrar, abrir una ficha, sumar un lugar, salir
    ./correr.sh ayuda.py compu       1440 × 900: lo mismo con teclado, y /ayuda directo
    ./correr.sh ayuda.py tamanios    los 20 tamaños: que el tablero entre y se vea mapa
Sin nada corre las cuatro. Con SITIO=http://127.0.0.1:8791/ delante usa otra dirección.
"""
import json, os, pathlib, random, re, sys, urllib.error, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).parent))

SITIO = os.environ.get('SITIO', 'http://127.0.0.1:8787/')
assert '127.0.0.1' in SITIO, 'esta prueba suma lugares: solo en la computadora'
partes = sys.argv[1:] or ['api', 'telefono', 'compu', 'tamanios']
fallas = []


def esperar(nombre, condicion, detalle=''):
    print(('bien ' if condicion else 'MAL  ') + nombre + ('' if condicion or detalle == '' else f': {detalle}'), flush=True)
    if not condicion:
        fallas.append(nombre)


def pedir(direccion, cuerpo=None, **encabezados):
    """Cada envío va con una dirección inventada, para que el límite por persona se pruebe solo donde toca."""
    encabezados = {'CF-Connecting-IP': f'10.{random.randrange(250)}.{random.randrange(250)}.{random.randrange(250)}', **{k.replace('_', '-'): v for k, v in encabezados.items()}}
    datos = cuerpo if cuerpo is None or isinstance(cuerpo, bytes) else json.dumps(cuerpo).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(SITIO + direccion, data=datos, headers=encabezados, method='GET' if datos is None else 'POST')) as r:
            texto = r.read()
            return r.status, json.loads(texto) if texto else None
    except urllib.error.HTTPError as e:
        texto = e.read()
        return e.code, json.loads(texto) if texto.startswith(b'{') else None


BUENO = {'tipos': ['donar', 'comida', 'donar'], 'nombre': 'Lugar de prueba', 'detalle': 'Ropa\n y agua', 'horario': '8 a 18', 'telefono': '0981 123 456', 'lon': -57.6, 'lat': -25.29}


def probar_api():
    estado, r = pedir('api/ayuda', BUENO)
    lugar = (r or {}).get('lugar', {})
    esperar('suma un lugar', estado == 201 and lugar.get('detalle') == 'Ropa y agua' and lugar.get('tipos') == ['donar', 'comida'], (estado, r))
    esperar('no devuelve ni guarda quién lo sumó', set(lugar) == {'id', 'tipos', 'nombre', 'detalle', 'horario', 'telefono', 'lon', 'lat', 'creado', 'visto'}, sorted(lugar))
    esperar('aparece en la lista', any(p['id'] == lugar['id'] for p in pedir('api/ayuda')[1]['lugares']))
    for nombre, cambio, error in (
        ('sin nombre', {'nombre': ' '}, 'forma'), ('nombre larguísimo', {'nombre': 'a' * 81}, 'forma'), ('tipo inventado', {'tipos': ['donar', 'x']}, 'forma'), ('sin tipo', {'tipos': []}, 'forma'), ('un tipo que no es lista', {'tipos': 'donar'}, 'forma'),
        ('un texto donde va un número', {'lat': '-25'}, 'lugar'), ('fuera de Paraguay', {'lon': -46.6, 'lat': -23.5}, 'lugar'),
        ('un enlace', {'detalle': 'mirá www.algo.net'}, 'plata'), ('una cuenta', {'detalle': 'Cuenta bancaria 123'}, 'plata'), ('un alias', {'nombre': 'Alias 0981123456'}, 'plata'),
        ('un teléfono con letras', {'telefono': 'llamame'}, 'telefono')):
        estado, r = pedir('api/ayuda', BUENO | cambio)
        esperar(f'rechaza {nombre}', (estado, (r or {}).get('error')) == (400, error), (estado, r))
    esperar('acepta "cuentan con agua" y "girones"', pedir('api/ayuda', BUENO | {'detalle': 'Cuentan con agua y ropa; barrio Girones'})[0] == 201)
    esperar('rechaza lo que no es JSON', pedir('api/ayuda', b'hola')[0] == 400)
    esperar('rechaza lo que pesa de más', pedir('api/ayuda', BUENO | {'detalle': 'a' * 9000})[0] == 400)
    esperar('rechaza otro sitio', pedir('api/ayuda', BUENO, Origin='https://otro.example')[0] == 403)
    esperar('otra dirección no existe', pedir('api/ayuda/nada', BUENO)[0] == 404)
    esperar('/uso sigue rechazando lo roto', pedir('uso', b'hola')[0] == 400)
    esperar('un número raro en el aviso', pedir('api/ayuda/aviso', {'id': '1 OR 1=1', 'sigue': False})[0] == 400)
    a_la_vista = lambda: any(p['id'] == lugar['id'] for p in pedir('api/ayuda')[1]['lugares'])
    avisar = lambda sigue: pedir('api/ayuda/aviso', {'id': lugar['id'], 'sigue': sigue})[0]
    avisos = [avisar(False), avisar(False), avisar(True), avisar(False), avisar(False)]
    esperar('dos "ya no está", un "sigue" y dos más: queda', avisos == [204] * 5 and a_la_vista(), avisos)
    esperar('al tercero seguido, sale', avisar(False) == 204 and not a_la_vista())
    esperar('después de salir, "sigue" no lo devuelve', avisar(True) == 404)
    seguidos = [pedir('api/ayuda/aviso', {'id': 999999, 'sigue': True}, CF_Connecting_IP='10.9.9.9')[0] for _ in range(14)]
    esperar('corta a quien manda muchos seguidos', 429 in seguidos, seguidos)


PRIMER_PIN = '''cual => { const r = document.getElementById('mapa').getBoundingClientRect(); return mapa.queryRenderedFeatures({ layers: ['ayuda'] }).filter(f => !cual || ayudas[f.properties.i].nombre.includes(cual)).map(f => { const q = mapa.project(f.geometry.coordinates); return [q.x + r.left, q.y + r.top - 18]; }).find(([x, y]) => document.elementFromPoint(x, y)?.matches('.maplibregl-canvas')); }'''
A_LA_VISTA = '''() => ({ prensa: mapa.queryRenderedFeatures({ layers: ['lugares'] }).length, ayuda: mapa.queryRenderedFeatures({ layers: ['ayuda'] }).length, camino: location.pathname })'''


def cargados(p):
    p.wait_for_function('ayudas.length > 0', timeout=15000)
    p.wait_for_timeout(700)


def sumar(p, lab, tocar, nombre):
    tocar('#sumar-lugar')
    p.wait_for_function('!mapa.isMoving() && mapa.getZoom() >= 14.9', timeout=15000)
    p.wait_for_timeout(500)
    # la punta del pin tiene que estar en el centro del mapa a la vista
    punta = p.evaluate('''() => { const r = document.getElementById('pin-fijo').getBoundingClientRect(), m = document.getElementById('mapa').getBoundingClientRect(), c = mapa.project(mapa.getCenter()); return [r.left + r.width / 2 - m.left - c.x, r.bottom - m.top - c.y, document.elementFromPoint(r.left + r.width / 2, r.bottom - 4)?.className]; }''')
    esperar('la punta del pin marca el centro', abs(punta[0]) < 1.5 and abs(punta[1]) < 1.5 and 'maplibregl-canvas' in str(punta[2]), punta)
    esperar('al marcar no se ven otros pines', p.evaluate(A_LA_VISTA)['ayuda'] == 0)
    lab.foto(p, f'{nombre}-marcar')
    centro = p.evaluate('mapa.getCenter().toArray()')
    tocar('#es-aca')
    p.wait_for_selector('#sumar[open]')
    p.fill('#sumar [name="nombre"]', f'Olla de {nombre} <b>x</b>')
    tocar('#mandar-lugar')
    esperar('sin elegir qué hay, lo pide', 'al menos una' in p.inner_text('#error-sumar') and p.evaluate("document.getElementById('sumar').open"))
    p.click('#elegir-tipo label:has([value="comida"])')
    p.click('#elegir-tipo label:has([value="donar"])')
    p.fill('#sumar [name="detalle"]', 'Pasá la cuenta bancaria 1')
    p.fill('#sumar [name="telefono"]', '0981 000 111')
    lab.foto(p, f'{nombre}-formulario')
    ya = list(lab.errores)
    tocar('#mandar-lugar')
    p.wait_for_function("document.getElementById('error-sumar').textContent.includes('cuentas')")
    lab.errores[:] = ya   # el rechazo, que es lo que se busca, sale en la consola
    esperar('avisa que no van cuentas', 'cuentas' in p.inner_text('#error-sumar'), p.inner_text('#error-sumar'))
    p.fill('#sumar [name="detalle"]', 'Almuerzo para 50 personas')
    tocar('#mandar-lugar')
    p.wait_for_selector('.lugar-ayuda')
    ficha = p.inner_text('.lugar-ayuda')
    esperar('aparece en el momento, como texto', '<b>x</b>' in ficha and 'Nadie lo comprobó' in ficha and 'ya está en el mapa' in ficha, ficha)
    esperar('dice las dos cosas que elegí', 'Da comida o víveres' in ficha and 'Recibe donaciones' in ficha, ficha)
    dibujos = p.evaluate('''() => { const antes = filtro, r = ['', 'donar', 'comida', 'salud'].map(f => { filtro = f; reflejarAyuda(); return vigentes().filter(a => !f || a.tipos.includes(f)).includes(ayudas[0]) ? tipoDelPin(ayudas[0]) : null; }); filtro = antes; reflejarAyuda(); return r; }''')
    esperar('sale en los dos filtros, con el dibujo de cada uno', dibujos == ['comida', 'donar', 'comida', None], dibujos)
    # el "+" va en los que son más de una cosa y en ninguno más, y todas las imágenes existen
    mal = p.evaluate("mapa.querySourceFeatures('ayuda').filter(f => f.properties.dibujo.endsWith('-varias') !== (ayudas[f.properties.i].tipos.length > 1) || !mapa.hasImage(f.properties.dibujo)).length")
    con_mas = p.evaluate("vigentes().filter(a => a.tipos.length > 1).length")
    esperar('el "+" va solo en los que son más de una cosa', mal == 0 and con_mas >= 4, (mal, con_mas))
    puesto = p.evaluate('[ayudas[0].lon, ayudas[0].lat]')
    esperar('quedó donde estaba el pin', max(abs(a - b) for a, b in zip(puesto, centro)) < 2e-6, (puesto, centro))
    p.wait_for_timeout(700)
    lab.foto(p, f'{nombre}-sumado')


def probar_ficha(p):
    enlaces = p.evaluate("[...document.querySelectorAll('.lugar-ayuda a')].map(a => [a.dataset.uso || '', a.href, a.textContent, a.offsetHeight])")
    mapas = [e for e in enlaces if e[0] == 'ayuda-como-llegar']
    esperar('botón al mapa', mapas and all(re.fullmatch(r'https://www\.google\.com/maps/search/\?api=1&query=-?[\d.]+,-?[\d.]+', e[1]) and e[3] >= 44 for e in mapas), mapas)
    return enlaces


def probar_telefono(lab):
    p = lab.abrir('tel')
    antes = p.evaluate(A_LA_VISTA)
    esperar('al entrar, solo pines de prensa', antes['prensa'] > 0 and antes['ayuda'] == 0, antes)
    lab.foto(p, 'telefono-inicio')
    alto = p.evaluate("document.getElementById('ver-ayuda').offsetHeight")
    esperar('el botón mide 44 px o más', alto >= 44, alto)
    p.tap('#ver-ayuda'); cargados(p)
    ahora = p.evaluate(A_LA_VISTA)
    esperar('en Ayuda, solo pines de ayuda, y la dirección es /ayuda', ahora['prensa'] == 0 and ahora['ayuda'] > 0 and ahora['camino'] == '/ayuda', ahora)
    lab.foto(p, 'telefono-ayuda')
    # Los números de WhatsApp, de todos los contactos, sin mostrarlos
    malos = p.evaluate("ayudas.flatMap(a => a.contactos || []).filter(c => /^(\\+?595|0)?\\s*9/.test(c.telefono.trim()) && !/^5959\\d{8}$/.test(numeroDeWhatsapp(c.telefono) || '')).length")
    casos = p.evaluate("['0981 123 456', '+595 981 123456', '0981-123-456', '595981123456', '021 627 3000', '+54 9 11 5555 5555'].map(numeroDeWhatsapp)")
    esperar('números de WhatsApp', casos == ['595981123456'] * 4 + [None, None] and malos == 0, (casos, malos))
    p.evaluate("(() => { const i = ayudas.findIndex(a => a.portal && a.tipos.includes('donar')); mostrarFicha(globo([fichaDeAyuda(ayudas[i])]), [ayudas[i].lon, ayudas[i].lat]); })()")
    p.wait_for_selector('#ficha[open]'); p.wait_for_timeout(300)
    enlaces = probar_ficha(p)
    esperar('botones de WhatsApp y de llamar', [e[0] for e in enlaces].count('ayuda-whatsapp') == 2 and [e[0] for e in enlaces].count('ayuda-llamar') == 2 and all(re.fullmatch(r'https://wa\.me/5959\d{8}', e[1]) for e in enlaces if e[0] == 'ayuda-whatsapp'))
    lab.foto(p, 'telefono-ficha')
    p.evaluate("document.getElementById('ficha').close()")
    p.tap('#filtros .tipo:nth-child(2)'); p.wait_for_timeout(500)
    tipos = p.evaluate("[...new Set(mapa.queryRenderedFeatures({ layers: ['ayuda'] }).map(f => f.properties.tipo))]")
    esperar('el filtro deja un solo tipo', tipos == ['donar'], tipos)
    x, y = p.evaluate(PRIMER_PIN, '')
    p.touchscreen.tap(x, y); p.wait_for_timeout(900)
    esperar('tocar un pin abre su ficha', p.evaluate("document.getElementById('ficha').open"))
    p.evaluate("document.getElementById('ficha').close()")
    p.tap('#ver-lista'); p.wait_for_selector('#lista[open]'); p.wait_for_timeout(300)
    lab.foto(p, 'telefono-lista')
    esperar('la lista respeta el filtro', p.evaluate("document.querySelectorAll('#lista-cuerpo h3').length") == 1)
    p.tap('.lista-ayuda button'); p.wait_for_selector('#ficha[open]')
    probar_ficha(p)
    p.evaluate("document.getElementById('ficha').close()")
    sumar(p, lab, p.tap, 'telefono')
    # ¿sigue?
    p.evaluate("(() => { document.getElementById('ficha').close(); mostrarFicha(globo([fichaDeAyuda(ayudas[0])]), null); })()")
    p.tap('.sigue button:last-child'); p.wait_for_function("document.querySelector('.sigue').textContent.startsWith('Gracias')")
    p.evaluate("(() => { document.getElementById('ficha').close(); mostrarFicha(globo([fichaDeAyuda(ayudas[0])]), null); })()")
    esperar('cada navegador contesta una vez', p.evaluate("document.querySelectorAll('.sigue button').length") == 0)
    p.evaluate("document.getElementById('ficha').close()")
    p.tap('#volver-al-rio'); p.evaluate("irALugar('')"); lab.esperar_mapa(p, 600)   # el mapa quedó donde se sumó el lugar, que puede no tener prensa cerca
    despues = p.evaluate(A_LA_VISTA)
    esperar('al volver, otra vez los de prensa', despues['ayuda'] == 0 and despues['prensa'] > 0 and despues['camino'] == '/', despues)
    p.tap('#asa'); p.wait_for_timeout(500)
    esperar('con el tablero achicado, el botón está sobre el mapa', p.is_visible('#ayuda-mapa'))
    lab.foto(p, 'telefono-achicado')
    p.tap('#ayuda-mapa'); p.wait_for_timeout(500)
    esperar('y abre Ayuda', p.evaluate('enAyuda') and p.is_visible('#ayuda'))
    anotadas = set(p.evaluate('[...uso.partes]'))
    faltan = {'ayuda-abierta', 'ayuda', 'ayuda-mapa', 'ayuda-donar', 'ayuda-lista', 'ayuda-lugar', 'ayuda-sumar', 'ayuda-formulario', 'ayuda-sumado', 'ayuda-no-esta'} - anotadas
    esperar('se anota lo que se usó', not faltan, faltan)
    envio = {'v': 1, 'primera': 1, 'peso': 2, 'modo': '2d', 'disposicion': 'hoja', 'partes': sorted(anotadas), 'marcas': [], 'agua': 1, 'completo': 2, 'segundos': 3}
    esperar('el contador lo acepta', pedir('uso', envio)[0] == 204, sorted(anotadas))
    p.context.close()


def probar_compu(lab, laboratorio):
    base = laboratorio.URL
    laboratorio.URL = base + 'ayuda'
    p = lab.abrir('escritorio'); cargados(p)
    ahora = p.evaluate(A_LA_VISTA)
    esperar('/ayuda abre directo', ahora['prensa'] == 0 and ahora['ayuda'] > 0 and ahora['camino'] == '/ayuda', ahora)
    lab.foto(p, 'compu-ayuda')
    p.focus('#ver-lista'); p.keyboard.press('Enter'); p.wait_for_selector('#lista[open]')
    p.locator('.lista-ayuda button', has_text='Seminario').first.click(); p.wait_for_selector('.maplibregl-popup .lugar-ayuda')
    lab.esperar_mapa(p, 500)
    probar_ficha(p)
    lab.foto(p, 'compu-ficha')
    sumar(p, lab, p.click, 'compu')
    esperar('después de sumar vuelve a 3D', p.is_checked('#ver-3d'))
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    if p.evaluate('enAyuda'):
        p.keyboard.press('Escape'); p.wait_for_timeout(300)
    esperar('Escape sale', not p.evaluate('enAyuda') and p.evaluate('location.pathname') == '/')
    p.context.close()
    # Sin la base, lo de los organismos se ve igual; sin nada, lo dice
    for nombre, cortar, dice in (('sin la base', ['**/api/ayuda'], 'sumó la gente'), ('sin conexión', ['**/api/ayuda', '**/datos/ayuda.json'], 'No se pudieron cargar')):
        def corte(q):
            for c in cortar:
                q.route(c, lambda r: r.abort())
        ya = list(lab.errores)
        p = lab.abrir('tel', antes=corte); p.wait_for_timeout(800)
        texto = p.inner_text('#ayuda-texto')
        esperar(f'{nombre}: lo dice', dice in texto, texto)
        lab.errores[:] = ya   # los pedidos cortados salen en la consola
        p.context.close()
    laboratorio.URL = base + 'concepcion/ayuda'
    p = lab.abrir('tel'); cargados(p)
    # Por dónde están y no por el nombre: no todos dicen "Concepción".
    suyos = p.evaluate("vigentes().filter(a => !a.gente).map(a => [a.nombre, a.lat, a.lon])")
    esperar('en Concepción, solo los suyos', len(suyos) >= 3 and all(-23.48 < la < -23.33 and -57.53 < lo < -57.37 for _, la, lo in suyos) and p.evaluate('location.pathname') == '/concepcion/ayuda', suyos)
    p.context.close()
    laboratorio.URL = base


def probar_tamanios(lab, laboratorio):
    base = laboratorio.URL
    laboratorio.URL = base + 'ayuda'
    for nombre in laboratorio.TAMANIOS:
        p = lab.abrir(nombre, espera=False)
        p.wait_for_function('typeof mapaListo !== "undefined" && mapaListo && ayudas.length > 0', timeout=60000); p.wait_for_timeout(400)
        m = p.evaluate('''() => { const t = document.getElementById('tablero'), r = t.getBoundingClientRect(), forma = disposicion();
          const dentro = [...t.querySelectorAll('#ayuda button, #ayuda h2')].filter(b => b.offsetWidth).every(b => { const q = b.getBoundingClientRect(); return q.left >= r.left - 1 && q.right <= r.right + 1; });
          return { forma, alto: Math.round(r.height), mapa: Math.round(forma === 'hoja' ? r.top : innerWidth - r.right), dentro, sale: r.bottom > innerHeight + 1, ancho: document.documentElement.scrollWidth > innerWidth }; }''')
        esperar(f'{nombre}: {m}', m['dentro'] and not m['sale'] and not m['ancho'] and m['mapa'] >= 200, m)
        lab.foto(p, f'tamanio-{nombre}')
        p.context.close()
    laboratorio.URL = base


if 'api' in partes:
    probar_api()
if partes != ['api']:
    import lab as laboratorio
    laboratorio.URL = SITIO
    lab = laboratorio.Lab('ayuda')
    if 'telefono' in partes:
        probar_telefono(lab)
    if 'compu' in partes:
        probar_compu(lab, laboratorio)
    if 'tamanios' in partes:
        probar_tamanios(lab, laboratorio)
    lab.cerrar()
    if lab.errores:
        fallas.append('errores de JavaScript')
print('TODO BIEN' if not fallas else f'{len(fallas)} FALLAS: {fallas}')
sys.exit(bool(fallas))
