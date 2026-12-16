# Opciones para que el visor cargue más rápido en teléfono

Pedido 24, 16-12-2026: "si hay forma de optimizar la carga para teléfonos y también en conexiones móviles […] sin perder calidad, presentame opciones y decidimos". Y después: "usamos caching, también, no?" y "ojo con el caching con datos nuevos que van a entrar todos los días".

Pedido 25, el mismo día: "implementemos solo la de webp por el momento, en otra sesión si tenemos suficiente tráfico vamos a implementar otra optimización" y "lo quiero publicar en cloudflare workers".

**Estado:** están hechas la opción 1, porque sin ella "Hoy" podía mostrar el dato de ayer, y la 2. La 3 y la 4 son prototipos y quedan para cuando haya tráfico. Se publica en Cloudflare Workers: ver "El alojamiento".

## Las opciones

Tiempo de la primera visita hasta que llegó todo (el mapa entero y el agua), en un teléfono de mentira. Entre paréntesis, cuánto menos que con la simulación en PNG.

| Opción | 4G lento | 3G lento | Megabytes | Qué se arriesga | Trabajo |
|---|---|---|---|---|---|
| Con la simulación en PNG | 11,7 s | 39,7 s | 1,57 MB | | |
| 1. Caché con datos siempre al día | No cambia la primera visita. Quien vuelve tarda 1,8 s y baja de 1 a 34 kB | | | Nada | **Hecha** |
| 2. Simulación en WebP sin pérdida | 10,4 s (−1,3) | 34,9 s (−4,8) | 1,34 MB | Nada: los mismos números, píxel por píxel | **Hecha.** Medida de nuevo en la página final: 10,4 s y 1,34 MB |
| 3. Arranque en paralelo | 9,2 s (−2,5) | 35,4 s (−4,3) | 1,57 MB | Toca el arranque: hay que repetir todas las pruebas | Medio día |
| 2 y 3 juntas | 8,2 s (−3,5) | 30,6 s (−9,1) | 1,34 MB | | |
| 4. Además, biblioteca del mapa y letras en la carpeta de la página | 7,7 s (−4,0) | 29,4 s (−10,3) | 1,31 MB | Depende de dónde se publique: en GitHub Pages, quien vuelve baja 378 kB cada día | 2 horas |

**Se hizo la 2** (pedido 25). La recomendación había sido hacer la 2 y la 3, que no cambian lo que se ve ni la precisión, y la 4 solo fuera de GitHub Pages. La 3 y la 4 quedan para cuando haya tráfico. En Cloudflare Workers, donde se publica, la 4 no tiene el problema de GitHub Pages: ver "El alojamiento".

Lo que más cambia para quien entra con mala señal es cuándo puede leer el nivel del río:

| | 4G lento, con el PNG | Hoy, con la 2 | Con la 2 y la 3 | Con las tres | 3G lento, con el PNG | Con la 2 y la 3 | Con las tres |
|---|---|---|---|---|---|---|---|
| Se ve algo en la pantalla | 1,6 s | 1,6 s | 1,6 s | 0,9 s | 3,7 s | 3,7 s | 2,5 s |
| El tablero dice el nivel | 3,2 s | 3,2 s | 1,9 s | 1,4 s | 11,1 s | 4,8 s | 5,1 s |
| El agua está en el mapa | 11,3 s | 10,0 s | 7,0 s | 6,1 s | 39,1 s | 25,8 s | 24,3 s |
| Llegó todo | 11,7 s | 10,4 s | 8,2 s | 7,7 s | 39,7 s | 30,6 s | 29,4 s |

Y quien vuelve al día siguiente, con 4G lento:

| | Alojamiento que reconoce lo que no cambió | Alojamiento que le cambia la fecha a todo (GitHub Pages) |
|---|---|---|
| Con el PNG | 1,8 s · 1 kB | 1,8 s · 34 kB |
| Hoy, con la 2 | No se midió | 1,9 s · 35 kB |
| Con la 2 y la 3 | No se midió | 1,5 s · 35 kB |
| Con las tres | 2,2 s · 2 kB | 3,1 s · 378 kB |
| La página de la mañana del 16-12, antes de terminar la opción 1 | 2,2 s · 1 kB en Chromium. En Safari, la simulación entera cada vez | 6,2 s · 794 kB |

## Cómo se midió

- **Con `pruebas/medir_carga.py`,** en Chromium, a tamaño de teléfono (390 × 664, densidad 3, con toque: arranca en 2D) y con el procesador frenado 4 veces.
- **Con una red lenta de mentira** (`pruebas/red_lenta.py`): un proxy por el que pasa todo lo que pide el navegador. Demora cada ida y vuelta, reparte el ancho de banda entre todas las conexiones y cobra lo que cuesta abrir cada conexión.
  - **4G lento:** 150 ms de ida y vuelta, 1,6 Mbps de bajada. Es el perfil "móvil" de [Lighthouse](https://github.com/GoogleChrome/lighthouse/blob/main/docs/throttling.md).
  - **3G lento:** 400 ms y 0,4 Mbps. Es el "Slow 3G" de las herramientas de Chrome.
- **La página se sirvió como en un alojamiento de verdad** (`pruebas/sitio.py`): textos comprimidos con gzip, ETag y respuesta 304.
- **Tres visitas por versión, y se informa la mediana.** Entre visitas iguales la diferencia fue de 0,5 s o menos, salvo una primera visita, de 72, que tardó 4 s de más. Entre dos corridas de la misma página, 0,2 s o menos.
- **Los megabytes** son los que pasaron por la red, cifrado incluido, contados en el proxy. Un kB son 1024 bytes.
- **"Quien vuelve al día siguiente"** es una segunda visita en el mismo navegador. Para imitar a GitHub Pages, antes de esa visita se les cambió la fecha a todos los archivos sin tocar su contenido (`--republicar`).
- **La columna "Hoy, con la 2" es de la página final** (pedido 25). Las otras cifras de 4G lento son de la página con el PNG, ya con la huella en el nombre. Las de 3G lento son de la mañana, antes de la huella. Con 4G lento ese cambio movió la primera visita 0,2 s o menos; con 3G lento no se midió de nuevo.
- La salida completa está en [pruebas/medir_carga_resultado.txt](../pruebas/medir_carga_resultado.txt). Los prototipos se arman con `pruebas/variantes_de_carga.py`.

**Por qué no sirven las cifras de megabytes del pedido 22** (2,00 MB en 3D y 1,41 MB en 2D). El freno de red de Chrome que se usó ese día no alcanza ni cuenta lo que MapLibre pide desde su hilo de trabajo, que son las teselas del mapa de base. Medido de nuevo: **2,35 MB en 3D y 1,57 MB en 2D,** y 15,8 s contra 11,5 s hasta el mapa completo. Con la simulación en WebP (pedido 25): 2,12 MB y 1,34 MB, y 14,9 s contra 10,4 s. La conclusión es la misma: en teléfono conviene arrancar en 2D.

## Qué baja un teléfono la primera vez

1,34 MB en 2D, con 9 conexiones (con el PNG eran 1,57 MB):

| Qué | kB | De dónde |
|---|---|---|
| La simulación | 529 (con el PNG, 760) | La carpeta de la página |
| El mapa de base: estilo, íconos, letras y teselas | 435 | OpenFreeMap |
| La biblioteca del mapa | 288 | unpkg |
| Las letras del tablero | 86 | Google Fonts |
| La página, las marcas y los lugares | 35 | La carpeta de la página |

En 3D se suman 626 kB de relieve y unos 170 kB más de mapa de base.

## Opción 1: caché con datos siempre al día. Hecha

El navegador guarda lo que baja: por eso la segunda visita tarda 1,8 s. El riesgo era el dato viejo. Con un alojamiento que mande guardar los archivos, la segunda visita mostraba el nivel de ayer sin preguntarle nada al servidor: lo mostró `pruebas/cache.py` con tres de cuatro alojamientos de mentira, y en Safari `pruebas/ios_cache.py`.

**Qué se cambió:**

1. **Por el nivel, las marcas y los lugares se pregunta siempre al servidor.** Son `capas.json` y `lugares.geojson`, 9 kB entre los dos.
2. **La simulación lleva en el nombre una huella de su contenido** (`simulacion-cd9b0549ea.webp`; antes de la opción 2, `.png`), y el nombre lo dice `capas.json`. Si la simulación cambia, cambia el nombre. El navegador la baja una vez y después usa su copia sin preguntar.
3. **Las fotos satelitales no se tocaron:** llevan la fecha en el nombre y no cambian.
4. **Una pestaña que quedó abierta** vuelve a preguntar al volver a ella, como mucho cada cinco minutos. Si hay datos nuevos o cambió el día, se carga sola de nuevo.

**Por qué la huella.** El primer intento fue preguntar siempre también por la simulación. Dos cosas lo hacían caro:

- **Safari no sabe preguntar "¿cambió?" de esa forma.** Manda el pedido sin decir qué copia tiene y baja el archivo entero cada vez. Se vio el 16-12-2026 en el simulador, con iOS 27.0, con una página de prueba: los pedidos llegan con `Cache-Control: max-age=0` y sin `If-None-Match`. Chromium sí pregunta y recibe un "no cambió". Con el primer intento, un iPhone bajaba 760 kB en cada visita.
- **GitHub Pages le pone fecha nueva a todos los archivos en cada publicación,** hayan cambiado o no, y con la fecha arma la etiqueta que usa para contestar "no cambió". [INFERENCIA] Sale de las cabeceras de dos sitios alojados ahí (`pages.github.com` y `maplibre.org`): todos sus archivos tienen la misma fecha y la etiqueta es esa fecha más el tamaño. No se probó publicando. Con eso, después de cada publicación diaria todo se baja de nuevo.

**Qué cuesta ahora cada visita siguiente:** una ida y vuelta por `capas.json` y otra por `lugares.geojson`. En Chromium, cero bytes si no cambiaron; en Safari, 9 kB.

**Qué pasa el día que cambian los datos:** se bajan el nivel y los lugares. La simulación se baja de nuevo solo si cambió, y cambia solo cuando se suma un informe con lugar y nivel a `datos/puntos_control.csv` o una foto satelital. Sumar una foto de prensa no la cambia.

**Qué no depende de la página:** cuánto guarda el navegador el archivo `index.html`. Lo fija el alojamiento. Importa solo cuando cambia la página, no los datos.

## Opción 2: la simulación en WebP sin pérdida. Hecha

- **Qué es:** guardar la simulación como WebP "lossless" en lugar de PNG. Pesa 529 kB en lugar de 760 kB: 30 % menos.
- **No pierde nada.** Al leerlo salen los mismos 2.167.200 píxeles, uno por uno. Se comprobó en Python, en Chromium y en Safari de iOS (simulador), con la misma suma de control.
- **Se probaron otras formas de guardarla y ninguna ganó:** un PNG con la diferencia entre los dos canales (844 kB), dos WebP grises (519 kB, pero dos archivos) y los datos crudos con brotli (868 kB).
- **Qué se hizo (pedido 25):** `visor/armar.py` guarda la simulación como WebP sin pérdida y la lee de vuelta: si algún valor no quedó igual, se detiene. La página no cambió: el nombre del archivo lo lee de `capas.json`. La huella sale de los píxeles, así que el nombre siguió siendo `cd9b0549ea`.
- **Comprobado:** la suma de control de lo que lee la página es la misma que con el PNG, en Chromium (`pruebas/carga.py`) y en Safari de iOS en el simulador (`pruebas/ios_hoy.py`).

## Opción 3: arranque en paralelo

Hoy las cosas llegan en fila: primero la biblioteca del mapa, después las marcas, después la simulación y recién entonces se pide el mapa de base. Mientras baja una, la conexión no hace otra cosa.

- **Qué cambia:**
  1. La biblioteca deja de frenar a la página: el tablero dice el nivel sin esperarla.
  2. La simulación y el mapa de base bajan a la vez.
  3. El agua entra al mapa apenas está su estilo, sin esperar a que llegue el mapa de base entero.
- **Qué gana:** con 3G lento el nivel se lee a los 4,8 s en vez de 11,1 s.
- **Qué se arriesga:** toca el orden de arranque y el cartel de carga, que hoy supone la fila. El prototipo se comportó igual que la página en teléfono y en computadora (mismas marcas, mismos lugares, misma simulación, foto satelital y cartel), pero se revisó solo en Chromium. Antes de publicarlo hay que repetir todas las pruebas, también en el simulador de iOS.
- **Se probó una variante "escalonada"** (pedir la simulación cuando ya llegó la biblioteca). Da casi lo mismo: 9,4 s contra 9,3 s en la medición de la mañana.

## Opción 4: la biblioteca del mapa y las letras, en la carpeta de la página

- **Qué es:** copiar a `visor/` los dos archivos de MapLibre (276 kB comprimidos) y las ocho letras Barlow (unos 100 kB; un teléfono baja cuatro), y abrir de entrada la conexión con el servidor del mapa de base.
- **Qué gana en la primera visita:** tres servidores menos a los que conectarse (unpkg y los dos de Google Fonts). Se ve algo en pantalla a los 0,9 s en vez de 1,6 s con 4G lento.
- **Además,** la página deja de depender de que esos tres servidores anden, y Google deja de recibir un pedido por cada visita.
- **Qué pierde en GitHub Pages:** hoy la biblioteca y las letras quedan guardadas un año, porque así lo mandan unpkg y Google. En la carpeta de la página pasan a depender del alojamiento. En GitHub Pages se bajarían de nuevo después de cada publicación: 378 kB y 3,1 s para quien vuelve, contra 35 kB y 1,5 s.
- **Qué cambia para publicar:** hay que subir la carpeta `visor/` entera, no solo `index.html` y `datos/`.
- **Licencias:** MapLibre GL JS es [BSD de 3 cláusulas](https://github.com/maplibre/maplibre-gl-js/blob/v5.24.2/LICENSE.txt) y Barlow es [SIL Open Font License 1.1](https://github.com/jpt/barlow/blob/main/OFL.txt). Las dos permiten copiarlas; hay que dejar sus avisos y sumarlas a "Fuentes".

## El alojamiento

Lo que contesta cada uno, visto el 16-12-2026 en sitios alojados ahí o en su documentación. **Ninguno se probó publicando el visor.**

| Alojamiento | Cuánto manda guardar | Cómo sabe que un archivo no cambió | Deja elegir las cabeceras |
|---|---|---|---|
| GitHub Pages | 10 minutos | Por la fecha de la publicación, que cambia en todos los archivos cada vez [INFERENCIA] | No |
| Netlify | Nada: pregunta siempre | Por una etiqueta que parece una huella del contenido [INFERENCIA] | Sí, con un archivo `_headers` ([documentación](https://docs.netlify.com/manage/routing/headers/)) |
| Cloudflare Pages | Nada: pregunta siempre ([documentación](https://developers.cloudflare.com/pages/configuration/serving-pages/)) | Por una etiqueta; la documentación no dice cómo la arma | Sí, con un archivo `_headers` ([documentación](https://developers.cloudflare.com/pages/configuration/headers/)) |
| **Cloudflare Workers, el elegido** (pedido 25) | Nada: pregunta siempre, `public, max-age=0, must-revalidate` ([documentación](https://developers.cloudflare.com/workers/static-assets/headers/)) | Por una etiqueta que es "una huella del archivo", según la documentación. `wrangler` 4.173.1 la arma con el contenido del archivo al publicar | Sí, con un archivo `_headers` (misma documentación) |

- **Medido en el sitio publicado** (16-12-2026, 18:08, en <https://crecidasparaguay.app> y en la dirección de `workers.dev`): todo llega con `public, max-age=0, must-revalidate`. `capas.json` y `lugares.geojson` van comprimidos (br) y con etiqueta débil (`W/`), que alcanza para contestar "no cambió"; la simulación y las fotos, con etiqueta fuerte. **`index.html` llega sin etiqueta:** cada visita lo baja entero, 28 kB comprimido. Cloudflare dice que algunas de sus funciones que retocan el HTML (Email Obfuscation, Rocket Loader) sacan la etiqueta ([documentación](https://developers.cloudflare.com/cache/reference/etag-headers/)). Que sea eso acá es [INFERENCIA]: también pasa en la dirección de `workers.dev`.
- **Con la opción 1 hecha, la página anda bien en los tres.** La diferencia es qué se baja de nuevo después de cada publicación: en GitHub Pages, todo lo que no lleve huella en el nombre.
- **La opción 4 conviene solo donde se puedan elegir las cabeceras** (para mandar guardar la biblioteca y las letras un año) o donde un archivo que no cambió se reconozca como igual.
- **Los tres comprimen los textos:** GitHub Pages y Netlify se vieron contestando comprimido; de Cloudflare Pages lo dice su documentación.
- **En Cloudflare Workers la opción 4 no tiene el problema de GitHub Pages.** La etiqueta sale del contenido: un archivo que no cambió no se baja de nuevo después de publicar. [INFERENCIA] Sale de la documentación y del código de `wrangler`, no de haber publicado.
- **En Cloudflare Workers los pedidos a los archivos son gratis y sin límite** ([precios](https://developers.cloudflare.com/workers/platform/pricing/)), visto el 16-12-2026.
- **Lo que suma la medición de uso** (pedido 26): el script de Web Analytics, que Cloudflare agrega a la página publicada (10 kB comprimido, bajado el 16-12-2026 de `static.cloudflareinsights.com`), y un pedido de unos 300 bytes a `/uso` cuando la pestaña queda atrás, en una de cada dos visitas. No se midió con la página publicada. [INFERENCIA] Casi no cambia cuánto tarda en verse el agua: es menos del 1 % de lo que baja un teléfono, la página no lo espera, y el envío sale cuando ya se la está dejando.
- **Se probó en la computadora con `wrangler dev`,** que sirve la carpeta como lo haría Cloudflare, sin publicar nada. Contestó lo esperado: textos comprimidos con gzip, la etiqueta, "no cambió" (304) al preguntar con ella, y 404 para los scripts y las capturas, que no se publican. La segunda visita no volvió a pedir la simulación. Una diferencia con la documentación: en `wrangler dev` la etiqueta cambió con solo cambiarle la fecha a un archivo. [INFERENCIA] Al publicar no debería pasar, porque `wrangler` arma la etiqueta con el contenido; falta comprobarlo con la dirección publicada.
- Tiene que ser un alojamiento sin fines comerciales, por la licencia del terreno.

## Lo que no conviene

- **Un "service worker"** para guardar la página entera. Es lo que más fácil deja datos viejos, y la caché del navegador ya hace que la segunda visita baje 1 kB.
- **Achicar la simulación** (menos píxeles o pasos de más de 5 cm). Pierde detalle: no cumple "sin perder calidad".
- **Mostrar primero una simulación borrosa** y después la buena. Por unos segundos el agua se vería en otro lugar.
- **Un mapa de base más liviano.** Los íconos y las letras del mapa pesan unos 250 kB. Se ahorrarían con un estilo propio sin íconos, pero cambia cómo se ve el mapa y hay que mantenerlo.
- **Dibujar el mapa con menos densidad.** No cambia lo que baja; solo lo haría menos nítido.

## Lo que no se midió

- **Un teléfono de verdad.** Los tiempos son de Chromium en una computadora, con el procesador frenado. En Safari se comprobó qué se pide y qué no, no cuánto tarda.
- **Paquetes perdidos y HTTP/3.** La red de mentira no los imita.
- **El 3D con las opciones 3 y 4.** Se midieron la página de la mañana (15,8 s y 2,35 MB con 4G lento) y la final, con la 2 (14,9 s y 2,12 MB).
- **La visita del día siguiente con los servidores de afuera.** [INFERENCIA] El navegador vuelve a pedir el estilo del mapa y la hoja de letras, que sus servidores mandan guardar un día: unos 10 kB.
- **Un alojamiento con brotli.** [INFERENCIA] Ahí la biblioteca pesaría 225 kB en lugar de 276 kB: se calculó comprimiendo el archivo, no sirviéndolo.
- **Firefox.** No se probó nada ahí.

## Al publicar: qué mirar del alojamiento

Con la dirección ya publicada, 1 minuto:

```
curl -sI -H 'Accept-Encoding: gzip, br' https://<dirección>/datos/capas.json
```

- `content-encoding: gzip` o `br`: comprime los textos. Si falta, `index.html` pesa 75 kB en lugar de 25 kB.
- `etag` o `last-modified`: puede contestar "no cambió". Si faltan los dos, cada visita baja de nuevo todo lo que no lleve huella.
- `cache-control`: cuánto manda guardar. Para los datos ya no importa. Para `index.html`, que no pase de una hora.

## Cómo repetirlo

```
uv run pruebas/variantes_de_carga.py /tmp/variantes
cd pruebas && ./correr.sh medir_carga.py --republicar /tmp/variantes/actual:actual /tmp/variantes/paralelo:paralelo /tmp/variantes/todo:todo
```

Tarda unos 4 minutos por versión con las dos redes. No correr otra cosa pesada a la vez.
