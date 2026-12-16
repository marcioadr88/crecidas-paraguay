"""Sirve una carpeta como lo haría un alojamiento estático: comprime los textos, pone ETag y contesta 304.

`python3 -m http.server` no hace ninguna de las tres cosas, y de ellas depende cuánto baja un teléfono y qué
guarda su navegador entre una visita y la siguiente.

Con `cache` se elige qué le dice el servidor al navegador sobre guardar cada archivo:
- 'preguntar':    `Cache-Control: no-cache`. Lo guarda, pero pregunta siempre si cambió.
- 'diez-minutos': `Cache-Control: max-age=600`. Es lo que manda GitHub Pages (visto el 16-12-2026).
- 'un-dia':       `Cache-Control: max-age=86400`. El caso malo para una página cuyos datos cambian todos los días.
- 'nada':         sin `Cache-Control`. El navegador decide solo, según cuánto hace que se modificó el archivo.
Cada pedido queda anotado en `pedidos`: (ruta, código de respuesta). Y en `preguntas`, con qué cabeceras de caché llegó.

También trae lo que hace falta para probar una publicación nueva: `copiar_visor()` y `publicar_dato_nuevo()`.
"""
import datetime, email.utils, functools, gzip, http.server, json, os, pathlib, shutil, threading, time

COMPRIMIBLES = {'.html', '.json', '.geojson', '.js', '.css', '.svg', '.txt'}
POLITICAS = {'preguntar': 'no-cache', 'diez-minutos': 'max-age=600', 'un-dia': 'max-age=86400', 'nada': None}
LUGAR_DE_PRUEBA = 'Lugar de prueba'


def copiar_visor(visor, destino, hace_dias=5):
    """Deja en `destino` el visor tal como está publicado. Sus archivos figuran como modificados hace `hace_dias`:
    así el navegador, si lo dejan decidir, los guarda horas."""
    shutil.rmtree(destino, ignore_errors=True)
    destino.mkdir(parents=True)
    shutil.copy2(visor / 'index.html', destino / 'index.html')
    shutil.copytree(visor / 'datos', destino / 'datos')
    viejo = time.time() - hace_dias * 86400
    for archivo in destino.rglob('*'):
        os.utime(archivo, (viejo, viejo))


def publicar_dato_nuevo(destino, sube=0.15):
    """Lo que cambia la rutina diaria: el último dato del río y un lugar más en el mapa. La simulación queda igual.
    Devuelve el nivel nuevo."""
    ruta = destino / 'datos' / 'capas.json'
    capas = json.loads(ruta.read_text())
    antes = capas['ultimo_dato']
    dia = datetime.date.fromisoformat(antes['fecha']) + datetime.timedelta(days=1)
    capas['ultimo_dato'] = {**antes, 'fecha': dia.isoformat(), 'nivel': round(antes['nivel'] + sube, 2),
                            'consultado': f'{dia.isoformat()}T10:45', 'anterior': {'fecha': antes['fecha'], 'nivel': antes['nivel']}}
    ruta.write_text(json.dumps(capas, ensure_ascii=False))
    ruta = destino / 'datos' / 'lugares.geojson'
    lugares = json.loads(ruta.read_text())
    modelo = next(f for f in lugares['features'] if f['properties']['crecida'] == capas['crecida_actual'] and 'imagen' not in f['properties'])
    lugares['features'].append({**modelo, 'geometry': {'type': 'Point', 'coordinates': [-57.632, -25.288]},
                                'properties': {**modelo['properties'], 'lugar': LUGAR_DE_PRUEBA, 'nivel': antes['nivel']}})
    ruta.write_text(json.dumps(lugares, ensure_ascii=False))
    return capas['ultimo_dato']['nivel']


class Sitio:
    def __init__(self, carpeta, cache='preguntar', puerto=0):
        self.carpeta, self.politica = pathlib.Path(carpeta).resolve(), POLITICAS[cache]
        self.pedidos, self.preguntas, self.comprimidos = [], [], {}
        sitio = self

        class Atender(http.server.SimpleHTTPRequestHandler):
            protocol_version = 'HTTP/1.1'   # con conexiones que se reusan, como en un servidor de verdad

            def do_GET(self):
                sitio.contestar(self)

            def log_message(self, *args):
                pass

        self.servidor = http.server.ThreadingHTTPServer(('127.0.0.1', puerto), functools.partial(Atender, directory=str(self.carpeta)))
        self.servidor.daemon_threads = True
        self.puerto = self.servidor.server_address[1]
        self.url = f'http://127.0.0.1:{self.puerto}/'
        threading.Thread(target=self.servidor.serve_forever, daemon=True).start()

    def contestar(self, pedido):
        nombre = pedido.path.split('?')[0].split('#')[0]
        self.preguntas.append((nombre, {c: pedido.headers[c] for c in ('If-None-Match', 'If-Modified-Since', 'Cache-Control', 'Pragma') if c in pedido.headers}))
        ruta = pathlib.Path(pedido.translate_path(pedido.path))
        if ruta.is_dir():
            ruta /= 'index.html'
        if not ruta.is_file():
            self.pedidos.append((nombre, 404))
            pedido.send_error(404)
            return
        dato = ruta.stat()
        comprimir = ruta.suffix in COMPRIMIBLES and 'gzip' in pedido.headers.get('Accept-Encoding', '')
        marca = f'"{dato.st_mtime_ns:x}-{dato.st_size:x}{"-gz" if comprimir else ""}"'
        cabeceras = {'ETag': marca, 'Last-Modified': email.utils.formatdate(dato.st_mtime, usegmt=True), 'Vary': 'Accept-Encoding'}
        if self.politica:
            cabeceras['Cache-Control'] = self.politica
        if pedido.headers.get('If-None-Match') == marca:   # el navegador ya tiene esta versión: no se manda de nuevo
            self.pedidos.append((nombre, 304))
            pedido.send_response(304)
            for clave, valor in cabeceras.items():
                pedido.send_header(clave, valor)
            pedido.end_headers()
            return
        if comprimir:
            if self.comprimidos.get(ruta, ('',))[0] != marca:
                self.comprimidos[ruta] = (marca, gzip.compress(ruta.read_bytes(), 6))
            cuerpo = self.comprimidos[ruta][1]
            cabeceras['Content-Encoding'] = 'gzip'
        else:
            cuerpo = ruta.read_bytes()
        self.pedidos.append((nombre, 200))
        pedido.send_response(200)
        pedido.send_header('Content-Type', pedido.guess_type(str(ruta)))
        pedido.send_header('Content-Length', str(len(cuerpo)))
        for clave, valor in cabeceras.items():
            pedido.send_header(clave, valor)
        pedido.end_headers()
        pedido.wfile.write(cuerpo)

    def cerrar(self):
        self.servidor.shutdown()
        self.servidor.server_close()
