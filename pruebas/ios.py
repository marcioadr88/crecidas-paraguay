"""Maneja Safari de un simulador de iOS con WebDriver (safaridriver) y saca capturas del aparato entero."""
import base64, json, pathlib, subprocess, time, urllib.request

SERVIDOR = 'http://127.0.0.1:4723'
SALIDA = pathlib.Path(__file__).parent / 'capturas'


def pedir(metodo, ruta, cuerpo=None, espera=120):
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    pedido = urllib.request.Request(SERVIDOR + ruta, data=datos, method=metodo, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(pedido, timeout=espera) as r:
            return json.loads(r.read() or b'{}').get('value')
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'{metodo} {ruta}: {e.code} {e.read().decode()[:600]}') from None


class Safari:
    def __init__(self, udid, carpeta):
        self.udid = udid
        self.carpeta = SALIDA / carpeta
        self.carpeta.mkdir(parents=True, exist_ok=True)
        # Safari del simulador queda tomado por la sesión anterior si esa terminó mal: se lo reinicia siempre.
        v = None
        for intento in range(3):
            subprocess.run(['xcrun', 'simctl', 'terminate', udid, 'com.apple.mobilesafari'], capture_output=True)
            time.sleep(3)
            try:
                v = pedir('POST', '/session', {'capabilities': {'alwaysMatch': {
                    'browserName': 'safari', 'platformName': 'iOS', 'safari:useSimulator': True, 'safari:deviceUDID': udid}}}, espera=60)
                break
            except Exception as e:
                ultimo = e
        if v is None:
            raise ultimo
        self.id = v['sessionId']
        self.capacidades = v['capabilities']

    def ir(self, url):
        pedir('POST', f'/session/{self.id}/url', {'url': url})

    def js(self, codigo, *args):
        return pedir('POST', f'/session/{self.id}/execute/sync', {'script': codigo, 'args': list(args)})

    def esperar(self, condicion, segundos=60):
        fin = time.time() + segundos
        while time.time() < fin:
            if self.js(f'return !!({condicion})'):
                return True
            time.sleep(0.5)
        raise TimeoutError(condicion)

    def esperar_mapa(self, extra=1.5):
        try:
            self.esperar('typeof mapaListo !== "undefined" && mapaListo && mapa.loaded() && mapa.areTilesLoaded() && !mapa.isMoving()', 90)
        except TimeoutError:
            # Para saber en qué quedó: si el script llegó a correr, qué dice el cartel de carga y qué recursos llegaron.
            estado = self.js('''return { script: typeof mapaListo, listo: typeof mapaListo === 'boolean' && mapaListo, biblioteca: typeof maplibregl, documento: document.readyState,
                cartel: document.getElementById('carga')?.textContent, tablero: document.getElementById('contexto')?.textContent,
                mapa: typeof mapaListo === 'boolean' && !!mapa && [mapa.loaded(), mapa.areTilesLoaded(), mapa.isMoving()],
                recursos: performance.getEntriesByType('resource').map(r => r.name.split('/').pop().slice(0, 24)) };''')
            self.foto('no-termino-de-cargar')
            raise TimeoutError('el mapa no terminó de cargar en 90 s: ' + json.dumps(estado, ensure_ascii=False)) from None
        time.sleep(extra)

    def _gesto(self, acciones):
        """En el simulador el dedo no se levanta hasta pedir que se suelten las acciones.
        El manejador resta el corrimiento del documento a las coordenadas: se lo suma antes."""
        corrido = self.js('return Math.round(scrollY)')
        for a in acciones:
            if a['type'] == 'pointerMove':
                a['y'] += corrido
        pedir('POST', f'/session/{self.id}/actions', {'actions': [{'type': 'pointer', 'id': 'dedo', 'parameters': {'pointerType': 'touch'}, 'actions': acciones}]})
        pedir('DELETE', f'/session/{self.id}/actions')

    def tocar(self, selector):
        c = self.js('const e = document.querySelector(arguments[0]); if (!e || !e.getClientRects().length) return null; const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2];', selector)
        if not c:
            raise RuntimeError(f'{selector}: no está a la vista')
        # El manejador no deja tocar más abajo que (alto de la ventana - corrimiento): ahí va un clic por script.
        if c[1] + self.js('return scrollY') > self.js('return innerHeight') - 2:
            self.js('document.querySelector(arguments[0]).click()', selector)
            return 'script'
        self.tocar_en(*c)
        return 'dedo'

    def tocar_en(self, x, y):
        self._gesto([{'type': 'pointerMove', 'duration': 0, 'x': int(x), 'y': int(y)}, {'type': 'pointerDown', 'button': 0},
                     {'type': 'pause', 'duration': 60}, {'type': 'pointerUp', 'button': 0}])

    def arrastrar(self, x1, y1, x2, y2, ms=400):
        self._gesto([{'type': 'pointerMove', 'duration': 0, 'x': int(x1), 'y': int(y1)}, {'type': 'pointerDown', 'button': 0},
                     {'type': 'pointerMove', 'duration': ms, 'x': int(x2), 'y': int(y2)}, {'type': 'pointerUp', 'button': 0}])

    def girar(self, orientacion):
        pedir('POST', f'/session/{self.id}/orientation', {'orientation': orientacion})

    def foto(self, nombre):
        """El aparato entero, con las barras de Safari."""
        ruta = self.carpeta / f'{nombre}.png'
        subprocess.run(['xcrun', 'simctl', 'io', self.udid, 'screenshot', '--type=png', str(ruta)], check=True, capture_output=True)
        return ruta

    def foto_pagina(self, nombre):
        ruta = self.carpeta / f'{nombre}.png'
        ruta.write_bytes(base64.b64decode(pedir('GET', f'/session/{self.id}/screenshot')))
        return ruta

    def cerrar(self):
        pedir('DELETE', f'/session/{self.id}')

    def __enter__(self):
        return self

    def __exit__(self, *_):
        try:
            self.cerrar()
        except Exception:
            pass
