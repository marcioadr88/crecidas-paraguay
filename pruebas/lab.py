"""Ayudas para abrir el visor en Chromium sin ventana y sacar capturas."""
import pathlib
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8765/'
SALIDA = pathlib.Path(__file__).parent / 'capturas'

TAMANIOS = {
    # nombre: (ancho, alto, densidad, táctil)
    'tel-chico': (360, 560, 2, True),      # Android chico con la barra del navegador
    'tel-se': (375, 548, 2, True),         # iPhone SE con las barras de Safari
    'tel': (390, 664, 2, True),            # iPhone 14 con las barras de Safari
    'tel-alto': (390, 844, 2, True),       # el tamaño de las capturas del README
    'tel-grande': (412, 780, 2, True),     # Pixel con la barra de Chrome
    'tel-max': (430, 932, 2, True),
    'tel-apaisado': (844, 390, 2, True),
    'tel-apaisado-chico': (667, 375, 2, True),
    'tableta-chica': (600, 960, 1, True),
    'tableta-chica-apaisada': (960, 600, 1, True),
    'ipad': (768, 1024, 1, True),
    'ipad-air': (820, 1180, 1, True),
    'ipad-apaisado': (1024, 768, 1, True),
    'ipad-apaisado-safari': (1024, 690, 1, True),
    'ipad-pro': (1024, 1366, 1, True),
    'ipad-air-apaisado': (1180, 820, 1, True),
    'portatil': (1366, 640, 1, False),
    'portatil-720': (1280, 600, 1, False),
    'escritorio': (1440, 900, 1, False),
    'grande': (1920, 1080, 1, False),
}


class Lab:
    def __init__(self, carpeta='prueba', completo=True, argumentos=()):
        """`argumentos` se le pasan al navegador tal cual: por ejemplo, para que salga por un proxy."""
        self.carpeta = SALIDA / carpeta
        self.carpeta.mkdir(parents=True, exist_ok=True)
        self.pw = sync_playwright().start()
        # El Chromium que ya está bajado en esta máquina (compilación 1255).
        # Se usa el navegador completo en su modo sin ventana: el "headless shell" compone mal el lienzo
        # del mapa en ventanas altas (deja en blanco una franja arriba que el mapa sí dibujó).
        cache = pathlib.Path.home() / 'Library/Caches/ms-playwright'
        if completo:
            binario = cache / 'chromium-1255/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing'
            self.navegador = self.pw.chromium.launch(executable_path=str(binario), args=['--headless=new', *argumentos], headless=True)
        else:
            binario = cache / 'chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell'
            self.navegador = self.pw.chromium.launch(executable_path=str(binario), args=list(argumentos))
        self.errores = []

    def abrir(self, tamanio, ancla='', aviso=False, espera=True, antes=None, **extra):
        """`antes(pagina)` corre antes de cargar la dirección: sirve para fijar el reloj o interceptar un pedido."""
        ancho, alto, densidad, tactil = TAMANIOS[tamanio] if isinstance(tamanio, str) else tamanio
        contexto = self.navegador.new_context(
            viewport={'width': ancho, 'height': alto}, device_scale_factor=densidad,
            has_touch=tactil, is_mobile=tactil, locale='es-PY', **extra)
        if not aviso:
            contexto.add_init_script("localStorage.setItem('aviso-leido', '1')")
        pagina = contexto.new_page()
        nombre = tamanio if isinstance(tamanio, str) else f'{ancho}x{alto}'
        pagina.on('console', lambda m: m.type == 'error' and self.errores.append(f'[{nombre}] consola: {m.text}'))
        pagina.on('pageerror', lambda e: self.errores.append(f'[{nombre}] excepción: {e}'))
        if antes:
            antes(pagina)
        pagina.goto(URL + (f'#{ancla}' if ancla else ''))
        if espera:
            self.esperar_mapa(pagina)
        return pagina

    def esperar_mapa(self, pagina, extra_ms=900):
        pagina.wait_for_function('typeof mapaListo !== "undefined" && mapaListo && mapa.loaded() && mapa.areTilesLoaded() && !mapa.isMoving() && uso.completo && !pedazos.some(p => p.bajando)', timeout=60000)
        pagina.wait_for_timeout(extra_ms)

    def foto(self, pagina, nombre):
        ruta = self.carpeta / f'{nombre}.png'
        pagina.screenshot(path=str(ruta))
        return ruta

    def cerrar(self):
        self.navegador.close()
        self.pw.stop()
        if self.errores:
            print('ERRORES:')
            for e in dict.fromkeys(self.errores):
                print('  ', e)
        else:
            print('sin errores de JavaScript')
