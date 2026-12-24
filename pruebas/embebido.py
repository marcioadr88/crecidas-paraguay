"""El visor adentro de otra app, como lo abre X (Twitter): que los botones estén en su lugar y que cada toque caiga donde se tocó.
Arma la app de prueba de embebido/, la instala en un simulador de iPhone 16 y toca la pantalla con XCUITest.
Uso: uv run embebido.py <UDID> [dirección]. Necesita Xcode y la página servida."""
import json, os, pathlib, subprocess, sys, tempfile

AQUI = pathlib.Path(__file__).parent
SALIDA = AQUI / 'capturas' / 'embebido'
ARMADO = pathlib.Path(tempfile.gettempdir()) / 'crecidas-embebido'   # se reusa: la segunda vez tarda menos
udid, direccion = sys.argv[1], (sys.argv[2:] or ['http://127.0.0.1:8765/'])[0]
# Una app puede presentarse como Safari sin serlo.
COMO_SAFARI = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/27.0 Mobile/15E148 Safari/604.1'
CASOS = {'tapado': ('tapado', ''), 'tapado-arriba': ('tapado-arriba', ''), 'cambia': ('cambia', ''), 'recortado': ('recortado', ''), 'como-safari': ('tapado', COMO_SAFARI)}

SALIDA.mkdir(parents=True, exist_ok=True)
xcodebuild = ['xcodebuild', '-project', str(AQUI / 'embebido/Embebido.xcodeproj'), '-scheme', 'Pruebas', '-destination', f'id={udid}', '-derivedDataPath', str(ARMADO)]
armado = subprocess.run([*xcodebuild, 'build-for-testing'], capture_output=True, text=True)
if armado.returncode:
    sys.exit('No se pudo armar la app de prueba:\n' + '\n'.join(r for r in armado.stdout.splitlines() if 'error:' in r))

guion = []
for caso, (modo, navegador) in CASOS.items():
    guion += [f'abre {modo} {direccion} {navegador}'.strip(), 'espera 5', f'estado {caso}-1', f'foto {caso}-1', 'toca boton', 'espera 0.8', f'estado {caso}-2',
              'toca ciudad', 'espera 0.8', f'estado {caso}-3', 'toca boton', 'espera 0.8', f'estado {caso}-4', f'foto {caso}-4']
entorno = {**os.environ, 'TEST_RUNNER_GUION': '|'.join(guion), 'TEST_RUNNER_SALIDA': str(SALIDA)}
corrida = subprocess.run([*xcodebuild, 'test-without-building'], capture_output=True, text=True, env=entorno)
if corrida.returncode:
    sys.exit('La app de prueba falló:\n' + '\n'.join(r for r in corrida.stdout.splitlines() if ': error:' in r))

fallas = 0
for caso in CASOS:
    e = [json.loads((SALIDA / f'{caso}-{i}.json').read_text()) for i in range(1, 5)]
    clics = [x['toques'][-1][1] - x['toques'][-2][1] if len(x['toques']) == 2 else None for x in e[1:]]
    pruebas = {
        'arranca con el aviso inicial': e[0]['dialogo'] == 'bienvenida',
        'la página está donde cree': all(abs(x['scrollY'] - x['corrida']) < 1 for x in e),
        'el tablero llega justo hasta abajo': all(x['tablero'] == x['innerHeight'] for x in e),
        '"Entendido" cierra el aviso': e[1]['dialogo'] is None,
        'el botón de la ciudad abre la lista': e[2]['dialogo'] == 'ciudades',
        '"Cerrar" la cierra': e[3]['dialogo'] is None and e[2]['dialogo'] == 'ciudades',
        'cada clic cae donde se apoyó el dedo': all(c is not None and abs(c) <= 1 for c in clics),
        'sigue en la misma página': all(x['direccion'].split('#')[0] == e[0]['direccion'].split('#')[0] for x in e),
    }
    mal = [k for k, v in pruebas.items() if not v]
    fallas += len(mal)
    print(f"{caso:14} sobra {e[0]['sobra']:6} cree {e[0]['scrollY']:4} está {e[0]['corrida']:6} clics corridos {clics}  " + ('bien' if not mal else 'MAL: ' + '; '.join(mal)))
sys.exit(1 if fallas else 0)
