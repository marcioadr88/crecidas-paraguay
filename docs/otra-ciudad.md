# Cómo se hizo, y cómo hacerlo para otra ciudad

Esta guía es para quien sabe correr Python y editar archivos, y quiere repetir el simulador de Asunción para otra ciudad del río Paraguay o del Paraná (Concepción, Pilar, Encarnación, Alberdi, y del lado argentino o brasileño si hay datos). No es un tutorial de cero: da por sabido lo que ya está en el [README](../README.md): qué hace el visor, el veredicto y las cinco pruebas. Acá se junta todo lo que hace falta para construir una ciudad nueva, paso por paso.

Todos los caminos de este documento son relativos a la raíz del repositorio.

## 1. Lo que necesitás antes de arrancar

Para cada ciudad nueva hace falta reunir esto. Al lado, de dónde lo sacó Asunción.

| Qué | Para qué | De dónde lo sacó Asunción |
|---|---|---|
| Un tile de FABDEM que cubra la ciudad | El terreno de 30 m sobre el que se arma el modelo | `S30W060-S20W050_FABDEM_V1-2.zip`, tile `S26W058` ([data.bris.ac.uk](https://data.bris.ac.uk)). Los tiles de FABDEM son de 1° x 1° (`SxxWyyy`); hay que identificar cuál cubre tu bbox |
| Un hidrómetro con lecturas diarias publicadas, y su cota cero en msnm | La "regla" de la que sale el nivel del río, y la fórmula `cota del agua = cero + lectura` | DMH, hidrómetro del Puerto de Asunción ([vermas_convencional.php?code=2000086218](https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php?code=2000086218)); cero en 54,04 msnm; una medición de CEMIT-UNA de 2024 dio 54,1073 |
| Fotos satelitales en fechas con nivel conocido, para corregir el modelo | Ajustar el modelo con agua realmente vista, no solo con el terreno | Sentinel-2, Landsat 4/5/8, vía Microsoft Planetary Computer (`validacion/agua_satelite.py`) |
| Cobertura del suelo | Saber dónde el satélite puede ver el borde del agua (no entre casas ni bajo árboles) | ESA WorldCover 2021, 10 m |
| Informes de prensa con lugar, fecha y si había agua o no | Corregir el modelo en lugares puntuales y servir de prueba | 38 lugares de 13 medios y organismos paraguayos, buscados a mano y con `seguimiento/` |
| Cartografía local, si existe (calles, defensas) | Agregar obras que el terreno global no capta, como una costanera o un dique | El shapefile "Mapa en capas" de la Municipalidad de Asunción (calles con el nombre de la costanera, para marcarla con su cresta) |
| Umbrales de alerta oficiales | Mostrar "sin alerta / alerta amarilla / alerta roja" | Portal Municipal de Emergencia de Asunción |
| Crecidas históricas con nivel y, si se puede, foto satelital | Las marcas de la regla | Prensa y boletines de la DMH, para 1983, 1992, 2014, 2016, 2019 |

Si a tu ciudad le falta alguno de estos —sobre todo un hidrómetro con serie diaria y fotos satelitales en fechas conocidas— el modelo no se puede validar ni corregir con el mismo método. Publicarlo sin eso sería mostrar como cálculo confiable algo que nadie comprobó.

## 2. El proceso, paso por paso

Cada paso es un script de Python con sus dependencias declaradas en el propio archivo (bloque `# /// script ... ///`): se corre con `uv run <script>`, sin instalar nada antes. Los que bajan datos de internet lo dicen en su docstring.

Este es el orden para Asunción (de "Cómo repetir todo" en el README):

```
mkdir -p datos/municipalidad
curl -o datos/municipalidad/MAPA-EN-CAPAS.zip <zip de la cartografía municipal>
uv run validacion/bajar_dem.py
uv run validacion/bajar_cobertura.py
uv run validacion/agua_satelite.py
uv run validacion/fotos_prensa.py
uv run validacion/medir.py
uv run visor/bajar_fotos.py
uv run visor/armar.py
```

Paso por paso:

1. **`validacion/bajar_dem.py`** — Sin argumentos. Baja el tile de Copernicus GLO-30 (`glo30_S26W058.tif`) y el tile de FABDEM (`S26W058_FABDEM_V1-2.tif`) a `datos/`, usando las URL fijas `GLO` y `FAB_ZIP` del propio script. FABDEM viene en un zip de 2,1 GB; se extrae solo el tile con pedidos por rango (biblioteca `remotezip`). Se corre una sola vez. Para saber si funcionó: que los dos `.tif` existan en `datos/` con un tamaño razonable (el script imprime su peso).

2. **`validacion/bajar_cobertura.py`** — Sin argumentos. Baja ESA WorldCover 2021 (10 m) desde Planetary Computer y lo reproyecta a la grilla común, escribiendo `datos/cobertura_worldcover_2021.tif`. Se corre una sola vez. Imprime el porcentaje de cada clase de cobertura (árboles, pasto, edificado, etc.); conviene mirar que el porcentaje de "edificado" y "agua" tenga sentido para tu ciudad.

3. **`validacion/agua_satelite.py`** — Sin argumentos; lee la lista fija `FECHAS` del propio script. Para cada fecha de esa lista descarga de Planetary Computer la escena de Landsat, Sentinel-2 o Sentinel-1 que toca la grilla, calcula el índice de agua (NDWI/MNDWI para ópticos, retrodispersión VH para radar) y escribe en `datos/agua/`: la máscara de agua (`<fecha>_<sensor>.tif`), una vista rápida en PNG, y si el sensor tiene 10 m nativos, también una versión fina. De paso trae del hidrómetro (constante `DMH`, una URL con `page={}`) la lectura de cada fecha (`datos/niveles.csv`) y las últimas lecturas diarias (`datos/niveles_diarios.csv`, `datos/niveles_consulta.txt`). Se puede volver a correr: saltea lo que ya está escrito. Tarda lo que tarden las descargas; no hay cifra de tiempo documentada. Para saber si funcionó: el script imprime, por fecha, qué porcentaje de la grilla quedó con dato válido y con agua; conviene revisar a ojo los PNG de `datos/agua/vista/`.

4. **`validacion/fotos_prensa.py`** — Sin argumentos; lee todos los CSV de `datos/fotos_prensa/*.csv`. Junta las filas, saca las marcadas como descartadas (diccionario `DESCARTADAS` dentro del script), completa el nivel del río del día con la lectura de la DMH cuando la nota no lo trae, comprueba con `curl` que cada imagen siga respondiendo en el sitio del medio, y escribe `datos/fotos_prensa.csv`. Se corre al sumar o sacar una foto de prensa. Imprime cuántas fotos entraron de cuántas encontradas, y cuáles quedaron afuera y por qué.

5. **`validacion/medir.py`** — Sin argumentos. Es el paso más largo: lee la cartografía municipal (calles y barrios, desde el zip bajado a mano), arma las variantes del modelo, corre las cinco pruebas de validación contra los lugares informados y el agua vista por satélite, mide el desfase de altura (`validacion/sesgo.py` lo hace aparte, para explorar; `medir.py` ya trae `DESFASE_MOJON` fijo), ajusta el modelo con las fotos y los lugares, y escribe todos los `datos/validacion*.csv`, las figuras en `validacion/figuras/`, y el archivo clave `datos/modelo_lectura.tif` (la lectura del hidrómetro con la que el modelo ajustado moja cada píxel). Se corre después de tocar `agua_satelite.py` o `fotos_prensa.py`, o al tocar `datos/puntos_control.csv`. Para saber si funcionó: el script imprime, al final, la tabla de aciertos por variante de modelo y si pasa el criterio (90 % a una cuadra); hay que mirar esa salida, no alcanza con que no tire error.

6. **`visor/bajar_fotos.py`** — Sin argumentos; lee la lista `FOTOS` de `visor/fotos.py`. Baja de Planetary Computer la imagen en color de cada foto satelital que el visor va a mostrar, en UTM y en el píxel nativo del satélite, a `datos/fotos/<fecha>_<sensor>.tif`. Se corre al cambiar `FOTOS`. Se puede repetir: saltea lo que ya está.

7. **`visor/armar.py`** — Sin argumentos. Es el último paso, siempre. Lee todo lo anterior y escribe `visor/datos/` entero (lo borra primero y lo rehace): la imagen de la simulación en WebP con huella en el nombre, las fotos satelitales en color comprimidas, `lugares.geojson` y `capas.json`. Tarda unos 12 segundos con los datos de Asunción (dato del README; puede variar con el tamaño de tu bbox). Para saber si funcionó: tiene que terminar imprimiendo algo como "7 fotos, 4.6 MB en visor/datos" (la cifra exacta depende de cuántas fotos tenga tu ciudad).

Auxiliares que no están en la cadena principal pero conviene conocer:

- **`validacion/grilla.py`**: no se corre solo; define la grilla común (bbox, tamaño de píxel, cero del hidrómetro) que usan todos los demás.
- **`validacion/buscar_escenas.py`**: lista con pocas nubes las fechas candidatas a sumar a `FECHAS`, con su nivel. Útil para elegir qué fechas meter en el paso 3.
- **`validacion/sesgo.py`**: mide cuánto se adelanta o se atrasa el modelo sin corregir contra las fotos, por si hay que decidir un desfase de altura como el de Asunción. No escribe archivos: solo imprime.
- **`validacion/hoja_de_fotos.py`**: arma una hoja de contacto en JPG con las fotos de un CSV de `datos/fotos_prensa/`, para mirarlas antes de aceptarlas. Se invoca así: `uv run validacion/hoja_de_fotos.py datos/fotos_prensa/2026.csv /tmp/hoja.jpg`.

## 3. Qué es específico de Asunción y hay que cambiar

Esta tabla reúne las constantes y archivos de datos que asumen Asunción. "Dónde" usa nombres de constante, no números de línea, porque el código puede cambiar de largo.

| Archivo | Constante o dato | Qué es | Valor de Asunción | Qué poner para la ciudad nueva |
|---|---|---|---|---|
| `validacion/grilla.py` | `BBOX` | Recorte geográfico de trabajo (oeste, sur, este, norte, EPSG:4326) | `(-57.72, -25.40, -57.50, -25.18)` | El rectángulo que cubre tu ciudad |
| `validacion/grilla.py` | `CERO_HIDROMETRO` | Cota (msnm) del cero de tu hidrómetro | `54.04` | El cero del hidrómetro de tu ciudad |
| `validacion/grilla.py` | `CRESTA_COSTANERA` | Lectura del hidrómetro que taparía la defensa costera, si hay una | cota 64 msnm (la Costanera) | La cota de tu defensa, o sacar esta lógica si no hay ninguna |
| `validacion/grilla.py` | `FABDEM`, `GLO30` | Nombres de los archivos del tile de terreno | `S26W058_FABDEM_V1-2.tif`, `glo30_S26W058.tif` | Los nombres de tu tile |
| `validacion/bajar_dem.py` | `GLO`, `FAB_ZIP`, `FAB_TILE` | URLs y nombre de archivo del terreno a bajar | el tile `S26W058` | Buscar qué zip de `data.bris.ac.uk` cubre tu tile y su nombre de archivo GLO-30 en el bucket de Copernicus |
| `validacion/agua_satelite.py` | `DMH` | URL con lecturas del hidrómetro, con `{}` para el número de página | hidrómetro del Puerto de Asunción | La URL de tu organismo hidrológico, si tiene un formato parecido. Si no, hay que reescribir `_pagina_dmh` y `nivel_dmh` para tu fuente |
| `validacion/agua_satelite.py` | `FECHAS` | Lista de (fecha, colección STAC, sensor) con escenas satelitales a procesar | 47 fechas, de 1983 a 2026 | Tus propias fechas, elegidas con `buscar_escenas.py` y el criterio de "una foto cada ~30 cm de río" |
| `validacion/agua_satelite.py` | `BAJANTE` | Imagen de referencia con el río en su nivel más bajo conocido | `2017-03-21_oli.tif`, río en 1,69 m | Tu propia fecha de bajante |
| `validacion/agua_satelite.py` | `CRS_10M` | Huso UTM de las escenas de 10 m. También lo usa `visor/bajar_fotos.py`, por medio de `malla_utm()` | `EPSG:32721` (UTM 21 S) | El huso UTM que corresponda a tu longitud |
| `validacion/medir.py` | `DESFASE_MOJON` | Corrección de altura entre las cotas locales y el DEM global | `0.79` m, de un mojón de Asunción | Medir el propio, con `sesgo.py`, o no aplicar desfase si no hay con qué medirlo |
| `validacion/medir.py` | `ZIP`, lógica de `es_costanera` | Ruta al shapefile municipal y cómo se identifica la defensa costera en sus calles | zip de la Municipalidad de Asunción, busca "COSTANERA" o "AVENIDA JOSE ASUNCION FLORES" en el nombre de la calle | Tu propia cartografía, si existe, y el criterio para marcar tu defensa (o quitar esta parte si no hay) |
| `validacion/medir.py` | `RADIOS_AJUSTE_M`, `MARGEN_AJUSTE_M`, `CRITERIO_PCT` | Parámetros del ajuste por lugares informados y el criterio de aprobación | radios 150/250/400 m, margen 0,05 m, criterio 90 % | Se pueden dejar iguales; son metodológicos, no geográficos. `CRITERIO_PCT` se fija antes de medir, no después |
| `validacion/medir.py` | `COBERTURAS`, `FOTOS_ACTUALES`, `DESDE` | Clases de WorldCover usadas y desde qué año cuentan las fotos para el ajuste de agua | "desde 2014" (desde que hay terreno comparable a hoy) | Ajustar `DESDE` si tu terreno cambió en otro año (nuevas obras, rellenos) |
| `visor/armar.py` | `REGLA` | Rango y paso de la regla del visor | 1,50 a 12 m, paso 0,05 m | Un rango que vaya desde el río sin inundación hasta bien por encima del récord local |
| `visor/armar.py` | `CRECIDA_ACTUAL` | Año que identifica la crecida en curso | `"2026"` | El año de tu crecida actual |
| `visor/armar.py` | `DMH` | URL de la fuente del nivel, citada en el visor | la misma de `agua_satelite.py` | Tu fuente |
| `visor/armar.py` | `REFERENCIAS` | Lista de pronósticos o proyecciones oficiales a marcar en la regla | pronóstico DMH (7,72 m) y proyección municipal (8,20 m) | Los pronósticos que publiquen tus organismos, cada uno con su fuente |
| `visor/armar.py` | `RECORD` | Nivel, fecha y fuente del récord histórico | 9,01 m, 29-05-1983, DMH | El récord de tu ciudad |
| `visor/armar.py` | `ALERTAS` | Umbrales y fuente de las alertas | amarilla 4,50 m, roja 5,50 m, Portal Municipal de Emergencia | Los umbrales oficiales de tu ciudad |
| `visor/armar.py` | `MEDIOS` | Mapa de dominio de medio → nombre, para mostrar la fuente de cada informe | 13 medios y organismos paraguayos | Los medios que efectivamente cites |
| `visor/fotos.py` | `FOTOS` | Lista de (fecha, sensor, nombre de crecida, nota, de dónde sale el pico citado) para las marcas de la regla con foto | 7 fotos, de 1983 a 2026 | Tus crecidas históricas con foto disponible |
| `datos/puntos_control.csv` | — | Lugares con nombre, nivel y estado (mojado/seco), usados para validar y para ajustar | 38 filas, `PC01` a `PC38` | Tus propios lugares, con el mismo formato de columnas (`id,lugar,lat,lon,fecha,nivel_m,estado,incertidumbre_m,cita,fuente_url`) |
| `datos/fotos_prensa/*.csv` | — | Fotos de prensa ubicadas, uno o más CSV por grupo de crecidas | `2026.csv`, `2019-2014.csv`, `2016-1983.csv` | Tus propios CSV, mismo formato de columnas (ver `validacion/fotos_prensa.py`, `COLUMNAS`) |
| `datos/informes_inicio_2026.csv` | — | Frases sueltas sobre cuándo empezó a inundar, sin entrar como punto de control | 5 filas | Opcional; mismo formato si se usa |
| `visor/index.html` | Título, `<meta description>`, `<h1>`, el `aria-label` de la regla, el rótulo del eje | Textos visibles que nombran "Asunción" y "Puerto de Asunción" | — | Reemplazar cada aparición de "Asunción" y del nombre del hidrómetro |
| `visor/index.html` | `VISTA`, `CERCA`, `ZONAS` y el `maxBounds` del mapa (en `prepararMapa()`) | Cámara inicial, los atajos a barrios y hasta dónde se puede mover el mapa | centrada en Asunción, con Bañado Norte, Chacarita, Sajonia, Bañado Sur | Las coordenadas de tu ciudad y tus barrios |
| `visor/index.html` | Frases fijas de la hoja "Cómo se calcula" | Lo que supone sobre la Costanera (cota 64, 9,96 m), dónde nunca se probó ("Fuera de Asunción…") y a quién seguir en una emergencia (SEN y el portal de la Municipalidad) | — | Lo que corresponda a tu ciudad: sus defensas, sus límites y sus organismos |
| `visor/index.html` | `prepararHoja()` | Texto y enlaces de "Cómo se calcula", con la lista de fuentes | DMH, Municipalidad de Asunción, FABDEM, los medios citados | Tus propias fuentes. Toda fuente nueva va ahí y a "Datos usados" del README |
| `visor/index.html` | La hoja "Acerca de" (`#acerca`) | Quién lo hizo, dónde está el código y cómo colaborar | @warxio_ y este repositorio, con sus dos formularios | Tu usuario, tu repositorio y tus formularios. El párrafo "Privacidad" vale solo si publicás con el contador de uso |
| `visor/fotos.py` | `SENSOR` | Qué satélites existen y su resolución | Sentinel-2, Landsat 4/5/8 | Puede quedar igual: son constantes de los satélites, no de la ciudad |

[INFERENCIA] No se encontró, en el código revisado, ningún lugar donde el nombre "Asunción" o el hidrómetro del Puerto estén aislados en una sola constante compartida entre Python y el HTML: cada archivo los repite por su cuenta. Por eso la lista de arriba tiene varias filas sueltas en vez de una sola.

## 4. Cómo comprobar el modelo antes de publicar

El criterio se fija antes de medir, no después: acertar a una cuadra o menos (100 m) en al menos 9 de cada 10 lugares de control, usando el dejar-uno-afuera (ajustar con todos los lugares menos uno, y mirar si acierta justo en ese). Esto es literal de `validacion/medir.py` (`CRITERIO_PCT = 90.0`, función `probar_dejando_afuera`), no se puede bajar el umbral para que pase.

Las cinco pruebas que corre el mismo proceso (ver README, sección "Validación", para el detalle de cada una en Asunción):

1. **Lugares con nombre** (`datos/puntos_control.csv`), con y sin corregir, a una cuadra y en el punto exacto.
2. **Agua vista en fotos de satélite**: qué porcentaje del agua que la foto muestra queda mojado por el modelo.
3. **Radar contra foto óptica**, si hay Sentinel-1 disponible: sirve sobre todo para campo abierto, no para corregir el modelo dentro de la ciudad.
4. **El modelo corregido (dejar-uno-afuera)**: la prueba que de verdad mide el modelo que usa el visor, sacando cada foto y cada lugar y viendo si el ajuste con los demás lo predice.
5. **Fotos de prensa ubicadas**: no entran en ninguna corrección, así que sirven de control aparte.

Qué archivos y figuras mirar: `datos/validacion.csv`, `datos/validacion_puntos.csv`, `datos/validacion_fotos.csv`, `datos/validacion_ajuste.csv`, `datos/validacion_fotos_prensa.csv`, `datos/validacion_radar.csv`, y las imágenes de `validacion/figuras/` (una por fecha con agua vista, comparada contra el modelo). `validacion/medir.py` imprime en la consola las mismas tablas que terminan en esos CSV, al correrlo.

**Si la ciudad nueva no llega al 90 %:** no se publica como simulador de certeza. Las salidas razonables, en orden de preferencia, son: (a) conseguir más lugares de control o más fotos para ajustar mejor el modelo; (b) si de verdad no hay con qué corregir, publicar solo lo que de verdad se puede mostrar sin pedir precisión —por ejemplo el agua vista por satélite en cada fecha conocida, sin simulación continua entre esas fechas. Para Asunción se eligió el simulador corregido porque sí había con qué corregirlo. Lo que no es una opción es bajar el criterio después de medir.

## 5. Publicar una segunda ciudad

Hoy el código sirve **una sola ciudad a la vez**. Las constantes de la sección 3 están repartidas en varios archivos de Python y en textos sueltos de `visor/index.html`; no existe un archivo de configuración único por ciudad. Dos caminos reales, ninguno implementado:

**(a) Una copia por ciudad.** Clonar la carpeta entera (o al menos `validacion/`, `visor/` y una copia separada de `datos/`), cambiar en la copia todas las constantes de la sección 3, y correr el proceso completo de la sección 2 para esa ciudad. Resultado: una página estática por ciudad, cada una con su propia `visor/datos/`, publicada como otro sitio (en Cloudflare Workers, con otro `name` en `wrangler.jsonc`). Es lo que se puede hacer hoy, sin tocar el diseño del código.

El contador de uso (`servidor/uso.js` y la sección "cuánto se usa" de `visor/index.html`) solo anda en Cloudflare Workers. En otro alojamiento no hace falta tocarlo: la página manda sus envíos a `/uso`, el alojamiento contesta que no existe y no se nota. En Cloudflare, cada copia guarda lo suyo si cambia el `dataset` en `wrangler.jsonc` y `TABLA` en `seguimiento/uso.py`.

**(b) [PROPUESTA, no existe] Un archivo de configuración por ciudad.** Sería un paso futuro de refactor: juntar todas las constantes de la tabla de la sección 3 en un solo archivo (por ejemplo `ciudades/asuncion.json` o similar) que lean tanto los scripts de Python como el HTML, y correr el mismo código para varias ciudades sin copiarlo. Esto no está armado; se menciona acá solo como posibilidad para quien quiera encarar ese trabajo, no como algo que se pueda usar hoy.

Mientras no exista (b), cada ciudad nueva implica mantener su propia copia del código, con el costo de que una mejora al modelo o al visor hay que repetirla a mano en cada copia.

## 6. Reglas que siguen valiendo para cualquier ciudad

- **Licencia del terreno.** FABDEM V1-2 es CC BY-NC-SA 4.0: sin fines comerciales, citando la fuente, y compartiendo lo que se derive de él con la misma licencia. Cualquier ciudad que use FABDEM hereda esta condición.
- **Las fotos de prensa se enlazan, nunca se copian.** Se muestran desde el sitio de cada medio, con su crédito y el enlace a la nota, nunca guardadas en el proyecto. Si un medio pide sacar una, se borra su fila y se repite el proceso desde `validacion/fotos_prensa.py`.
- **Las redes sociales son pistas, no fuentes.** Sirven para encontrar una nota, nunca se citan ni se enlazan directamente. Lo que no se puede confirmar en el sitio de un medio o un organismo no entra al mapa.
- **Los tres avisos de precisión se quedan.** El aviso inicial, la línea fija de pie de tablero, y la hoja "Cómo se calcula" con sus fuentes. No son decorativos: son la diferencia entre un simulador honesto y uno que miente por omisión.
- **Nunca decir "esta casa se inunda".** El borde de la simulación sale de interpolar entre píxeles de 30 m: nunca es una línea de precisión para una dirección puntual. Sirve para orientar por zonas, no para certificar nada a nivel de parcela.
