# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Cuánta gente usa el visor y qué partes: lo que guarda `servidor/uso.js` en Workers Analytics Engine (pedido 26).

    uv run seguimiento/uso.py              los últimos 7 días
    uv run seguimiento/uso.py --dias 30

Lo mismo, con gráficos y sin token, se puede ver en el panel de Cloudflare, junto con lo de "Ayuda": ver panel.md.

Necesita dos datos de la cuenta de Cloudflare, que no van en el repositorio:
- El número de cuenta. Lo averigua con `npx wrangler whoami`; con más de una cuenta, va en la variable CLOUDFLARE_ACCOUNT_ID.
- Un token que solo pueda leer, con el permiso "Account Analytics: Read". Se crea en
  https://dash.cloudflare.com/profile/api-tokens y se guarda una sola vez en el llavero de la Mac:
      security add-generic-password -a "$USER" -s crecidas-paraguay-analytics -w
  (lo pide sin mostrarlo). También puede ir en la variable TOKEN_DE_LECTURA_CF. No en CLOUDFLARE_API_TOKEN: wrangler lo
  usaría para publicar y fallaría.

Las visitas, de dónde llegan, con qué aparato y cuánto tarda en cargar la página están en el panel de Cloudflare, en
Web Analytics. Acá va lo que el panel no tiene: qué partes del visor se usan y cuánto tarda en verse el agua.

La página cuenta una de cada tantas visitas (`CADA_CUANTAS_VISITAS` en visor/index.html) y las cifras ya vienen
multiplicadas: son aproximadas, y más cuanto menos visitas hay detrás.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

TABLA = 'crecidas_uso'   # el `dataset` de wrangler.jsonc
LLAVERO = 'crecidas-paraguay-analytics'
# Cuántas visitas representa cada fila: Analytics Engine guarda una muestra si llegan muchas, y la página manda una de
# cada tantas visitas (double1). double2 es 1 en el primer envío de cada visita.
PESO = '_sample_interval * double1'

PARTES = {
    'regla': 'Movió la regla',
    'marca': 'Tocó una marca',
    'foto-satelital': 'Miró una foto satelital',
    'lugar': 'Abrió un punto de prensa',
    'nota-de-prensa': 'Fue a la nota de un medio',
    'mover-mapa': 'Movió el mapa',
    'zoom-con-gestos': 'Acercó o alejó sin los botones (dos dedos, rueda)',
    'acercar': 'Botón de acercar',
    'alejar': 'Botón de alejar',
    'brujula': 'Brújula',
    'mi-ubicacion': 'Botón "mi ubicación"',
    'paso-a-3d': 'Pasó a 3D',
    'paso-a-2d': 'Pasó a 2D',
    'asa': 'Achicó o agrandó el tablero',
    'como-se-calcula': 'Abrió "Cómo se calcula"',
    'zona': 'Fue a una zona desde la hoja',
    'ocultar-lugares': 'Ocultó los puntos de prensa',
    'mostrar-lugares': 'Volvió a mostrar los puntos de prensa',
    'enlace-con-nivel': 'Llegó por un enlace con nivel',
    'primera-vez': 'Era su primera vez en ese navegador',
    'abierta-de-fondo': 'Se abrió en una pestaña de fondo (sin tiempos de carga)',
    'enlace-x': 'Fue al perfil de X',
    'enlace-repo': 'Fue al repositorio',
    'acerca-de': 'Abrió "Acerca de"',
    'novedades': 'Abrió "Novedades"',
    'novedades-con-punto': 'Abrió "Novedades" con el punto rojo prendido',
    'subida': 'Abrió "Cómo subió"',
    'subida-reproducir': 'Reprodujo la subida',
    'subida-grafico': 'Recorrió el gráfico de la subida',
    'enlace-aviso': 'Fue a avisar de un lugar',
    'ayuda-abierta': 'Entró a "Ayuda", por donde sea',
    'ayuda': 'Abrió "Ayuda" con el botón',
    'ayuda-mapa': 'Abrió "Ayuda" desde el botón del mapa',
    'enlace-ayuda-directo': 'Llegó por crecidasparaguay.app/ayuda',
    'ayuda-todo': 'Ayuda: volvió a ver todo',
    'ayuda-donar': 'Ayuda: filtró dónde donar',
    'ayuda-comida': 'Ayuda: filtró dónde hay comida',
    'ayuda-albergue': 'Ayuda: filtró albergues',
    'ayuda-salud': 'Ayuda: filtró salud',
    'ayuda-otro': 'Ayuda: filtró otra ayuda',
    'ayuda-lista': 'Ayuda: abrió la lista',
    'ayuda-lugar': 'Ayuda: abrió un lugar',
    'ayuda-whatsapp': 'Ayuda: fue a WhatsApp',
    'ayuda-llamar': 'Ayuda: tocó un teléfono para llamar',
    'ayuda-como-llegar': 'Ayuda: abrió un lugar en Google Maps',
    'ayuda-sumar': 'Ayuda: empezó a sumar un lugar',
    'ayuda-formulario': 'Ayuda: marcó el punto y abrió el formulario',
    'ayuda-sumado': 'Ayuda: sumó un lugar',
    'ayuda-sigue': 'Ayuda: dijo que un lugar sigue',
    'ayuda-no-esta': 'Ayuda: dijo que un lugar ya no está',
    'ciudades': 'Abrió la lista de ciudades, desde el título',
    'ciudades-mapa': 'Abrió la lista de ciudades, desde el botón del mapa',
    'ciudad-concepcion': 'Miró la página de Concepción',
    'ciudad-alberdi': 'Miró la página de Alberdi',
    'ciudad-pilar': 'Miró la página de Pilar',
    'ciudad-mariano-roque-alonso': 'Fue a Mariano Roque Alonso en el mapa de Asunción',
    'ciudad-limpio': 'Fue a Limpio en el mapa de Asunción',
    'ciudad-san-antonio': 'Fue a San Antonio en el mapa de Asunción',
    'ciudad-villeta': 'Fue a Villeta en el mapa de Asunción',
    'enlace-ciudad': 'Fue a proponer otra ciudad',
    'enlace-pasos': 'Fue a los pasos para otra ciudad',
}
FORMAS = {'hoja': 'teléfono o tableta vertical', 'lateral': 'pantalla acostada o baja', 'tarjeta': 'computadora'}


def numero_de_cuenta():
    if os.environ.get('CLOUDFLARE_ACCOUNT_ID'):
        return os.environ['CLOUDFLARE_ACCOUNT_ID']
    dice = subprocess.run(['npx', 'wrangler', 'whoami'], capture_output=True, text=True).stdout
    cuentas = set(re.findall(r'\b[0-9a-f]{32}\b', dice))
    if len(cuentas) != 1:
        sys.exit('No se pudo saber el número de cuenta: ponelo en la variable CLOUDFLARE_ACCOUNT_ID (lo muestra `npx wrangler whoami`).')
    return cuentas.pop()


def token():
    if os.environ.get('TOKEN_DE_LECTURA_CF'):
        return os.environ['TOKEN_DE_LECTURA_CF']
    leido = subprocess.run(['security', 'find-generic-password', '-s', LLAVERO, '-w'], capture_output=True, text=True)
    if leido.returncode == 0 and leido.stdout.strip():
        return leido.stdout.strip()
    sys.exit(f'Falta el token de lectura: ver cómo guardarlo al principio de {__file__}.')


def consultor(cuenta, clave):
    def consultar(sql):
        pedido = urllib.request.Request(
            f'https://api.cloudflare.com/client/v4/accounts/{cuenta}/analytics_engine/sql',
            data=sql.encode(), headers={'Authorization': f'Bearer {clave}'}, method='POST')
        try:
            with urllib.request.urlopen(pedido, timeout=60) as r:
                return json.load(r)['data']
        except urllib.error.HTTPError as e:
            sys.exit(f'Cloudflare contestó {e.code}: {e.read().decode(errors="replace")[:500]}')
    return consultar


def numero(x, decimales=0):
    """Con punto de miles y coma decimal, como en la página."""
    return f'{float(x):,.{decimales}f}'.replace(',', ' ').replace('.', ',').replace(' ', '.')


def informe(consultar, dias):
    desde = f"timestamp > NOW() - INTERVAL '{dias}' DAY"
    por_dia = consultar(f"""
        SELECT toStartOfInterval(timestamp, INTERVAL '1' DAY, 'America/Asuncion') AS dia,
               sumIf({PESO}, double2 = 1) AS visitas, sumIf({PESO}, double2 = 1 AND double3 = 0 AND position('|abierta-de-fondo|' IN blob3) = 0) AS sin_agua
        FROM {TABLA} WHERE {desde} GROUP BY dia ORDER BY dia""")
    visitas = sum(float(f['visitas']) for f in por_dia)
    print(f'Visitas contadas en los últimos {dias} días: unas {numero(visitas)}')
    if not visitas:
        print('Todavía no hay datos. Llegan unos minutos después de cada visita.')
        return
    for f in por_dia:
        print(f"  {f['dia'][:10]}: {numero(f['visitas'])}, y {numero(f['sin_agua'])} se fueron antes de ver el agua")

    usos, por_forma = {}, {}
    for f in consultar(f'SELECT blob2 AS forma, blob3 AS partes, SUM({PESO}) AS veces FROM {TABLA} WHERE {desde} GROUP BY forma, partes'):
        for parte in filter(None, f['partes'].split('|')):
            usos[parte] = usos.get(parte, 0) + float(f['veces'])
    for f in consultar(f'SELECT blob2 AS forma, sumIf({PESO}, double2 = 1) AS visitas FROM {TABLA} WHERE {desde} GROUP BY forma'):
        por_forma[f['forma']] = float(f['visitas'])
    print('\nDesde dónde: ' + ', '.join(f'{FORMAS.get(k, k)} {round(100 * v / visitas)} %' for k, v in sorted(por_forma.items(), key=lambda kv: -kv[1])))

    print('\nQué hicieron, de cada 100 visitas:')
    for parte, veces in sorted(usos.items(), key=lambda kv: -kv[1]):
        print(f'  {round(100 * veces / visitas):>3}  {PARTES.get(parte, parte)}')

    marcas = {}
    for f in consultar(f'SELECT blob4 AS marcas, SUM({PESO}) AS veces FROM {TABLA} WHERE {desde} GROUP BY marcas'):
        for marca in filter(None, f['marcas'].split('|')):
            marcas[marca] = marcas.get(marca, 0) + float(f['veces'])
    if marcas:
        print('\nMarcas que tocaron, de cada 100 visitas:')
        for marca, veces in sorted(marcas.items(), key=lambda kv: -kv[1]):
            print(f'  {round(100 * veces / visitas):>3}  {marca}')

    print('\nCuánto tardó en verse el agua (la mitad de las visitas tardó menos; 9 de cada 10, menos que lo segundo):')
    for f in consultar(f"""
        SELECT blob1 AS modo, blob2 AS forma, sumIf({PESO}, double2 = 1) AS visitas,
               quantileExactWeighted(0.5)(double3, _sample_interval) AS agua,
               quantileExactWeighted(0.9)(double3, _sample_interval) AS agua_lenta,
               quantileExactWeighted(0.5)(double4, _sample_interval) AS completo,
               quantileExactWeighted(0.5)(double5, _sample_interval) AS segundos
        FROM {TABLA} WHERE {desde} AND double2 = 1 AND double3 > 0 GROUP BY modo, forma ORDER BY visitas DESC"""):
        print(f"  {FORMAS.get(f['forma'], f['forma'])}, en {f['modo'].upper()} ({numero(f['visitas'])} visitas): "
              f"{numero(f['agua'], 1)} s y {numero(f['agua_lenta'], 1)} s. El mapa entero, {numero(f['completo'], 1)} s. "
              f"Se quedaron {numero(float(f['segundos']) / 60, 1)} min antes de cambiar de pestaña.")


def main():
    argumentos = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    argumentos.add_argument('--dias', type=int, default=7)
    a = argumentos.parse_args()
    clave = token()   # primero: si falta, no hace falta averiguar la cuenta
    informe(consultor(numero_de_cuenta(), clave), a.dias)


if __name__ == '__main__':
    main()
