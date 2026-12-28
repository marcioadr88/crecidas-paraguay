# Pruebas del visor

Guiones para comprobar el visor después de un cambio. No se publican: para publicar alcanza con `visor/index.html` y `visor/datos/`.

Antes de correrlos, el visor tiene que estar servido: `cd visor && python3 -m http.server 8765`.
Las capturas quedan en `pruebas/capturas/`, que se puede borrar.

## En Chromium (1 a 4 minutos cada uno)

| Comando | Qué hace |
|---|---|
| `./correr.sh tamanios.py` | Abre los 20 tamaños de `lab.py` (teléfonos, tabletas y computadoras), normal y con foto satelital. Dice qué disposición tomó el tablero, cuánto mide, si desborda y si los botones del mapa quedan libres o tapados |
| `./correr.sh tamanios.py prueba tel,ipad` | Lo mismo, solo en los tamaños nombrados |
| `./correr.sh gestos.py` | Aviso inicial, asa, 2D/3D, hoja de explicación, foto de prensa en hoja (teléfono) y en globo (escritorio) |
| `./correr.sh subida.py` | El gráfico "Cómo subió el río" (pedido 30) en cinco tamaños: la marca al lado de "Hoy", la reproducción hasta el último dato, el arrastre y las flechas (el mapa y la regla quedan en el nivel de ese día), que la regla pause, el asa durante la reproducción, "‹ Marcas" y Escape. Con un solo día de subida, que no aparezca la marca. Dice cuánto mide el tablero con el gráfico abierto |
| `./correr.sh novedades.py` | El enlace "Novedades" (pedido 33) en siete tamaños: los tres enlaces del aviso juntos y sin pisarse, el punto rojo para quien ya entró (se apaga al abrir la hoja y no vuelve al recargar), sin punto la primera vez y con punto si vio una fecha más vieja. Dice cuánto mide el aviso y cuánto hay que deslizar la hoja |
| `./correr.sh acerca.py` | El enlace "Acerca de" (pedido 27) en siete tamaños: que quede junto a "Cómo se calcula" sin que se pisen, que abra su hoja con los cinco enlaces, que el toque se anote y que "Cerrar" la cierre. Dice cuánto hay que deslizar la hoja en cada tamaño |
| `./correr.sh ciudades.py [dirección]` | La lista de ciudades, que se abre desde el nombre en el título (pedido 35), en ocho tamaños: que el título entre en una línea, sin tocar el 2D/3D ni tapar el asa del tablero; que la lista abra, se anote y cierre. Va a las cinco ciudades vecinas, que están en el mismo mapa: que la cámara llegue, sin cargar otra página, y que el título entre en una línea. Con `wrangler dev`, además, que `/limpio`, `/mariano-roque-alonso`, `/san-bernardino`, `/san-antonio` y `/villeta` abran ahí. Si hay otras ciudades, entra a cada una, mira que su contador llegue a `/uso` y vuelve |
| `./correr.sh zonas.py [dirección]` | Que la simulación de cada zona se baje solo cuando el mapa se acerca a ella (pedido 40), contando los pedidos: en Asunción, al arrastrar el mapa, al entrar por la dirección de una ciudad y con una zona caída. Con `wrangler dev`: `./correr.sh zonas.py http://127.0.0.1:8787/` |
| `./correr.sh ayuda.py [api\|telefono\|compu\|tamanios]` | "Ayuda" (pedido 47): que sus pines y los de prensa no se vean juntos, `/ayuda` directo, los filtros, la lista, los botones a WhatsApp y a Google Maps, sumar un lugar con el pin y que aparezca, qué rechaza el Worker, cuándo sale un lugar, y qué se ve sin la base o sin conexión. Con `wrangler dev` y la base de prueba: ver el principio del guion |
| `node panel.mjs` | Qué anota el Worker para el panel de Cloudflare, y que las consultas de `seguimiento/panel.md` nombren cosas que existen. No necesita nada corriendo |
| `./correr.sh acercar.py` | Acercar y alejar con los botones, con dos dedos y con la rueda, en teléfono, tableta, teléfono acostado y escritorio. También la brújula y que en 2D el mapa siga plano |
| `./correr.sh regresion.py` | Todas las marcas, las 7 fotos satelitales, las alertas, el teclado, los enlaces con nivel, una bajada lenta y una fallida, y que las fotos de prensa carguen desde sus sitios |
| `./correr.sh carga.py` | El cartel de carga: qué dice y cuánto marca con una conexión lenta (carga inicial, pasar a 3D, foto satelital), qué hace si no llega la simulación, el mapa de base, la biblioteca del mapa o una tesela, el texto "Cargando la foto…" de las fotos de prensa y dónde queda el cartel en ocho tamaños de pantalla |
| `./correr.sh costo_3d.py` | Cuánto cuesta el 3D en una ventana de teléfono: qué baja, cuánta memoria de video ocupa, cuánto tarda con una conexión lenta y cuántos cuadros por segundo da la regla. Es una medición, no una prueba: sirve para decidir en qué pantallas el mapa arranca en 2D. El resultado del 16-12-2026 está en `costo_3d_resultado.txt` |
| `./correr.sh hoy.py` | El cuadro "Hoy": qué dice el mismo día, al día siguiente y días después; cuánto cambió el río; dos marcas con el mismo nivel; la foto satelital del mismo día; el río por encima del récord. Fija el reloj del navegador y cambia `capas.json` al vuelo: da lo mismo cualquier día y con cualquier dato |
| `./correr.sh cache.py` | Que la caché del navegador no deje a nadie con el dato de ayer ni haga bajar de nuevo lo que no cambió. Sirve una copia del visor como cuatro alojamientos distintos, cambia los datos entre dos visitas y mira qué muestra la segunda y qué pidió. También una publicación que les cambia la fecha a todos los archivos, otra con una simulación nueva y la pestaña que quedó abierta. No necesita el puerto 8765 |
| `./correr.sh uso.py` | El contador de uso (pedido 26): que en http no mande nada; qué anota la página en teléfono y en computadora (la regla, las marcas, la foto satelital, el 2D/3D, los botones y los gestos del mapa, el asa, la hoja, un punto de prensa y su nota, el enlace con nivel); que mande una vez al quedar atrás la pestaña y después solo lo nuevo, y que el Worker de `servidor/uso.js` lo acepte. Necesita `npx wrangler dev --ip 127.0.0.1 --port 8787` corriendo desde la carpeta del proyecto, no el puerto 8765 |
| `./correr.sh medir_carga.py` | Cuánto tarda y cuánto baja en un teléfono con 4G lento y con 3G lento, en la primera visita y en la segunda. Con varias carpetas compara versiones de la página. Con `--republicar`, la segunda visita es la del día siguiente en un alojamiento que le cambia la fecha a todos los archivos, como GitHub Pages. Es una medición: tarda 4 minutos por versión y no hay que correr otra cosa a la vez. No necesita el puerto 8765. Los resultados del 16-12-2026 están en `medir_carga_resultado.txt` |
| `uv run variantes_de_carga.py <carpeta>` | Arma en esa carpeta los prototipos de carga que se midieron para `anexos/carga.md`. Salen de `visor/index.html` con reemplazos de texto: si la página cambió, avisa cuál dejó de calzar. Se borra cuando el usuario decida y lo elegido esté hecho en el visor |
| `./correr.sh capturas_readme.py` | Las cinco capturas del README, en PNG. Después: `cwebp -q 82 capturas/readme/<nombre>.png -o ../visor/<nombre>.webp` |

- `correr.sh` usa `uv` y Playwright 1.66, sin instalar nada en el sistema.
- `lab.py` usa el Chromium completo que Playwright ya bajó en esta máquina (`~/Library/Caches/ms-playwright/chromium-1255`). El "headless shell" deja en blanco una franja del mapa en ventanas altas: no usarlo.
- `tel-apaisado` y `tel-apaisado-chico` informan `desborda: True`: ahí el tablero se desliza por dentro, es lo esperado.
- Los dos dedos de `acercar.py` van por el protocolo de depuración de Chromium (`Input.dispatchTouchEvent`): para la página son toques de verdad.
- `regresion.py` corta a propósito la bajada de una foto satelital. El aviso que eso deja en la consola lo cuenta aparte y no lo informa como error.
- **El teléfono arranca en 2D y el resto en 3D.** La página lo decide con `pointer: coarse` y el tamaño de la pantalla (`screen`). En estos guiones, "con toque" equivale a pantalla táctil y `screen` mide lo mismo que la ventana: una ventana de teléfono con toque arranca en 2D y la misma ventana sin toque, en 3D. `costo_3d.py` usa eso para comparar los dos modos.
- `carga.py` y `costo_3d.py` frenan la red y el procesador con el perfil "móvil" de Lighthouse (4G lento: 1,6 Mbps y 150 ms; procesador 4 veces más lento). La placa de video no se puede frenar.
- **Ese freno de red no alcanza a las teselas del mapa de base.** MapLibre las pide desde un hilo de trabajo, y el freno de Chrome se aplica solo a lo que pide la página. Tampoco las cuenta. Para medir tiempos y megabytes de verdad está `medir_carga.py`.
- **`red_lenta.py`** es una red de teléfono de mentira: un proxy por el que pasa todo lo que pide el navegador. Demora cada ida y vuelta, reparte el ancho de banda entre todas las conexiones, cobra lo que cuesta abrir cada conexión y cuenta los bytes por servidor. No imita paquetes perdidos.
- **`sitio.py`** sirve una carpeta como un alojamiento de verdad: comprime los textos, pone ETag, contesta 304 y manda la política de caché que se le pida. `python3 -m http.server` no hace nada de eso.
- **Las marcas se eligen por su nombre,** no por su nivel: `marcas.find(m => m.titulo === "Crecida de 2014").boton.click()`. Desde el 16-12-2026 "Hoy" y la crecida de 2014 tienen el mismo nivel (7,30 m), y `elegir(7.30)` deja elegida "Hoy".
- `lab.abrir(..., antes=funcion)` corre `funcion(pagina)` antes de cargar la dirección: sirve para fijar el reloj o interceptar un pedido. `Lab(..., argumentos=[...])` le pasa argumentos al navegador, por ejemplo un proxy.

## En Safari de iOS, con el simulador de Xcode

1. Arrancar un simulador: `xcrun simctl list devices`, `xcrun simctl boot <UDID>`.
2. En otra terminal: `/usr/bin/safaridriver -p 4723`.
3. `uv run ios_recorrido.py <UDID> <nombre>`; después `ios_asa.py <UDID>`, `ios_foto.py <UDID> <nombre>`, `ios_botones.py <UDID> <nombre>` (acercar y alejar con los botones), `ios_carga.py <UDID> <nombre>` (el arranque en 2D y el cartel de carga), `ios_hoy.py <UDID> <nombre>` (el cuadro "Hoy", las marcas de esta crecida y la suma de control de la simulación), `ios_ayuda.py <UDID> <nombre>` ("Ayuda"; con `wrangler dev`), `ios_subida.py <UDID> <nombre>` ("Cómo subió el río": abrir, reproducir, arrastrar con el dedo y volver) e `ios_cache.py <UDID>` (la caché con datos que cambian; no necesita el puerto 8765).

Lo que hay que saber del manejador de Safari (`ios.py` ya lo resuelve):

- **El dedo no se levanta solo.** Después de cada gesto hay que pedir `DELETE /session/<id>/actions`; sin eso el toque queda como "mantener apretado".
- **Al soltar, la posición llega mal** (`clientY` = menos el corrimiento del documento). Por eso el asa del tablero toma la posición de los movimientos.
- **Resta el corrimiento del documento a las coordenadas** y no deja tocar más abajo que `alto de la ventana − corrimiento` (140 px con el tablero abajo). Lo que queda ahí se prueba con un clic por script o agrandando antes el tablero (eligiendo una marca con foto, como hace `ios_foto.py`).
- **Deslizar algo que se desliza solo** (la fila de marcas) lo deja colgado. Eso se prueba en Android.
- **No gira la pantalla:** lo acostado se prueba en Chromium.
- **Apoya un solo dedo.** Dos punteros a la vez le llegan a la página como uno: el gesto de dos dedos se prueba en Chromium.
- Si una corrida termina mal, Safari queda tomado: `ios.py` lo reinicia al empezar.
- **Si el mapa no termina de cargar en 90 s,** `ios.py` corta, saca una captura y dice en qué quedó la página. Pasó una vez el 16-12-2026 y no se repitió en 24 recargas seguidas.
- **Safari no pregunta "¿cambió?" con `cache: 'no-cache'`:** baja el archivo entero. `ios_cache.py` mira qué le pidió Safari al servidor en la segunda visita; `sitio.py` anota además con qué cabeceras llegó cada pedido (`preguntas`).
- **Cerrar `safaridriver -p 4723` al terminar.** El 16-12-2026, después de las pasadas del simulador, el servidor MCP de Safari de escritorio no pudo abrir sesión ("session timed out"), tampoco con ese `safaridriver` ya cerrado. No se encontró la causa: había otro `safaridriver --mcp` de una sesión anterior, que no se tocó.
- La barra de direcciones se ve naranja porque Safari está siendo manejado.

## Adentro de otra app del iPhone, como X

`uv run embebido.py <UDID> [dirección]`, con un simulador de iPhone 16 prendido. Tarda un minuto y medio. No usa `safaridriver`.

- Arma e instala la app de `embebido/`, que abre la página como el navegador de X, con el posteo tapando la parte de abajo, y toca la pantalla con XCUITest: "Entendido", el botón de la ciudad y "Cerrar".
- Lo hace de cinco maneras, según cómo le avisa la app a la página qué parte queda tapada (`MODO`, en `App.swift`), más una que se presenta como Safari.
- **"clics corridos" tiene que dar 0:** es la diferencia entre dónde se apoyó el dedo y dónde la página recibió el clic. Hasta el 22-12-2026 daba −140.
- `xcrun simctl create prueba com.apple.CoreSimulator.SimDeviceType.iPhone-16` crea el simulador, si no está. Las medidas de la app son las de ese modelo.

## En Chrome de Android, con el emulador

1. Arrancarlo con la placa de video de la Mac (con gráficos por software no llega a cargar):
   `~/Library/Android/sdk/emulator/emulator -avd Pixel_9_Pro -no-window -no-audio -gpu host -port 5556`
2. `export ANDROID_SERIAL=emulator-5556` y, con `adb`: `reverse tcp:8765 tcp:8765`, abrir Chrome en `http://127.0.0.1:8765/` y `forward tcp:9333 localabstract:chrome_devtools_remote`.
3. `./correr.sh android_recorrido.py`: los toques van por `adb shell input` (son toques de verdad) y el estado se lee por el puerto de depuración.

- **En el emulador el mapa sale en blanco,** también con la versión de la página anterior al rediseño: el lienzo se dibuja pero el emulador no lo muestra. Sirve para probar el tablero y los toques, no para ver el mapa.
- Si hay otro emulador abierto, no tocarlo: todo va con `ANDROID_SERIAL`.
- Si Chrome muestra su bienvenida, el guion no puede entrar. Se saltea con `adb shell 'echo "chrome --disable-fre --no-first-run" > /data/local/tmp/chrome-command-line'`, `adb shell am set-debug-app --persistent com.android.chrome` y volviendo a abrir Chrome.
