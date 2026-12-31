# Crecida del río Paraguay en Asunción y sus ciudades vecinas: simulador, qué tan preciso es y de dónde sale

Investigado y validado entre el 15 y el 16-12-2026. Cada dato lleva su fuente. Lo que no se pudo confirmar está en [No verificado](#no-verificado).

Este repositorio tiene el visor, el código de la validación, los datos livianos y los anexos. Los datos pesados (131 MB: el terreno, las fotos de satélite y la cartografía de la Municipalidad) no están: los bajan los pasos de [Cómo repetir todo](#cómo-repetir-todo).

- **El simulador:** <https://crecidasparaguay.app>.
- **Para avisar de un lugar con agua o proponer otra ciudad:** [CONTRIBUTING.md](CONTRIBUTING.md).
- **Para hacer el simulador de otra ciudad:** [docs/otra-ciudad.md](docs/otra-ciudad.md), paso a paso.
- **Licencia:** MIT para el código ([LICENSE](LICENSE)) y CC BY-NC-SA 4.0 para los datos ([LICENCIA-DE-LOS-DATOS.md](LICENCIA-DE-LOS-DATOS.md)).

## Cómo verlo en la computadora

Desde la carpeta del repositorio:

```
cd visor && python3 -m http.server 8765
```

Después entrar a <http://127.0.0.1:8765>.

## Veredicto

- **El visor es un simulador:** se elige un nivel del río entre 1,50 y 12 m y pinta hasta dónde llegaría el agua. Va desde un río bajo, sin inundación, hasta casi 3 m más que el récord. Funciona en teléfono.
- **Con 5,50 m ya hay inundación.** Es la alerta roja de la Municipalidad; la amarilla es 4,50 m ([Portal Municipal de Emergencia](https://emergencia.asuncion.gov.py/)). La prensa informó agua del río en la Chacarita con 4,53 a 4,75 m ([más abajo](#con-qué-nivel-empieza-la-inundación)).
- **Sin corregir, el modelo de 30 m acertó a una cuadra en 57 de 62 lugares conocidos (91,9 %).** El criterio fijado de antemano era 90 %. Hasta el 17-12-2026 eran 35 de 39 (89,7 %): llegó al 90 % porque los lugares sumados después caen donde el modelo ya mojaba, no porque el modelo mejorara.
- **Corregido con lo observado, acertó en 60 de 62 (96,8 %).** Cada lugar se probó sin usarlo en la corrección. En el punto exacto, 46 de 62. Falla en un punto de la avenida Stella Maris, por 149 m, y en el predio del Gran Hospital, un relleno que el mapa de alturas no tiene.
- **Se corrigió con 40 fotos de satélite** tomadas desde 2014 con el río entre 1,69 y 7,88 m. En suelo abierto, el modelo sin corregir dejaba seco 54 % de lo que las fotos muestran seco; corregido, 98 %.
- **Hay 49 fotos de prensa ubicadas en el mapa,** de cinco crecidas. No se usan para corregir. La simulación coincide con 46 a una cuadra o menos.
- **Mariano Roque Alonso, Limpio, San Bernardino, San Antonio y Villeta están en el mismo mapa, con otro modelo y muchos menos datos:** cómo se hizo y qué acierta, [al norte](#mariano-roque-alonso-y-limpio), [al este](#san-bernardino-y-la-ruta-que-viene-de-luque) y [al sur](#san-antonio-y-villeta). Las cifras de arriba son solo de Asunción.
- **Entre casas y bajo árboles el satélite no ve el suelo.** Ahí solo corrigen los informes de prensa, y lejos de ellos puede marcar agua de más.
- **Sirve para orientar por zonas.** No sirve para decir "esta casa se inunda". El visor lo avisa en tres lugares.
- **Se puede publicar sin fines comerciales.** El terreno (FABDEM) tiene licencia CC BY-NC-SA 4.0: hay que citarlo y compartir lo derivado con la misma licencia. El visor ya lo dice en "Fuentes".
- **El dato preciso existe y se puede pedir.** Es un modelo de 1 m de IH Cantabria para el BID. El MOPC ya entregó datos de ese tipo en 2022.

## La fórmula

`cota del agua (msnm) = 54,04 + lectura del hidrómetro`

El cero de la regla del Puerto de Asunción está en 54,04 msnm; una medición de 2024 dio 54,1073 ([CEMIT-UNA](https://cemit.una.py/verificaron-valor-de-la-cota-cero-del-rio-paraguay)).

| Hidrómetro | Cota local | Qué es |
|---|---|---|
| 7,30 m | 61,34 msnm | Nivel del 16-12-2026 ([DMH](https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php?code=2000086218)) |
| 7,72 m | 61,76 msnm | Pronóstico de la DMH para el 28-12-2026, ±0,20 m ([boletín del 14-12](https://www.meteorologia.gov.py/wp-content/uploads/2026/12/Boletin_hidrologico_14dic2026.pdf)) |
| 8,20 m | 62,24 msnm | Proyección de la Municipalidad para fin de diciembre ([Municipalidad, 14-12](https://www.asuncion.gov.py/dggrrd/rio-paraguay-sigue-en-ascenso-y-podria-alcanzar-los-820-metros-a-finales-de-diciembre-en-asuncion)) |
| 9,01 m | 63,05 msnm | Récord hasta esta crecida, 29-05-1983 ([DMH](https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php?code=2000086218)) |
| 9,39 m | 63,43 msnm | El más alto que publicó la DMH: dato del 31-12-2026. El récord de 1983 lo pasó el 26-12, con 9,09 m ([DMH](https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php?code=2000086218)). Puede seguir subiendo |
| 9,96 m | 64 msnm | Cota de la Costanera y de los rellenos de la Franja Costera ([anexo de estudios](anexos/estudios-inundacion.md)) |

## Visor

`visor/index.html` es una página estática, pensada primero para teléfono. Tiene un mapa y una regla continua: al moverla, el agua sube o baja en el mapa. Un interruptor del tablero pasa el mapa de 3D (con relieve y edificios) a 2D (plano, visto desde arriba). En teléfono arranca en 2D, que es más liviano; en tableta y computadora, en 3D. El mapa se acerca y se aleja con los botones + y −, con dos dedos o con la rueda del ratón.

**El tablero se acomoda a la pantalla:**

- **Teléfono y tableta en vertical:** abajo, a todo el ancho. Se achica con el asa de arriba, con un toque o arrastrándola, para ver más mapa: quedan el nivel, la regla y el aviso. En el iPhone el mapa llega hasta el borde de arriba, detrás de la hora; adentro de otra app, como X, empieza debajo.
- **Teléfono acostado, tableta chica acostada y ventanas bajas:** a la izquierda, de arriba abajo.
- **Computadora y tableta grande:** una tarjeta que flota abajo a la izquierda.

**Mientras carga,** un cartel arriba a la izquierda del mapa dice qué falta: la simulación, el mapa, el relieve (solo en 3D) o la foto satelital.

**Cómo subió el río.** Entre la regla y las marcas, un botón aparte, "Ver cómo subió el río", dice cuánto subió desde que empezó esta crecida y la muestra en chico. Primero era una marca más, y en el teléfono se confundía con las marcas.

- **Al tocarla,** el gráfico ocupa el lugar de las marcas:
  - el nivel de cada día desde el más bajo de los 60 días anteriores (el 17-11-2026, con 1,71 m);
  - una barra por día con cuántos centímetros cambió;
  - las franjas de alerta y la raya del récord de 1983.
- **El gráfico se reproduce solo:** el agua del mapa sube día por día hasta el último dato, en unos 12 segundos. En computadora, la fecha y el nivel van también en grande arriba del mapa. En el teléfono y la tableta no: el tablero ya los dice, y además esconde el título y la regla mientras el gráfico está abierto, para que se vea el mapa.
- **Deslizando el dedo por el gráfico** (o con las flechas del teclado), el mapa muestra el agua con el nivel de cada día.
- **"‹ Marcas"** (o la tecla Escape) vuelve a las marcas.
- **No dibuja nada hacia adelante:** la proyección municipal sigue siendo una marca.
- **Cuando el río empiece a bajar,** cuenta lo que subió hasta el pico y dice cuánto bajó desde entonces. Los días se cuentan con el calendario: si a la DMH le falta un día, queda el hueco.
- **El aviso de precisión de cada nivel** (por ejemplo, el de menos de 5,87 m) se sigue viendo con el gráfico abierto.
- **El agua de cada día es la simulación con el nivel de ese día,** no lo que se vio ese día.
- **Los niveles** son los diarios de la DMH, los mismos de "Hoy": `visor/armar.py` los pone en `capas.json` (`subida`).

!["Cómo subió el río" en un teléfono, quieto en el 5 de diciembre, con 4,94 m](visor/captura-subida.webp)

- **Tiene una barra** que se llena con lo que ya llegó. Para la foto satelital y para el primer instante, cuando todavía no se puede medir, la barra va y viene.
- **Al entrar está desde el principio.** Después aparece solo si una carga dura más de un segundo, para no parpadear cada vez que se mueve el mapa.
- **Si el mapa de base no carga,** lo dice y pide recargar la página.
- **Las fotos de prensa** dicen "Cargando la foto…" en su marco hasta que llegan.

![El simulador con el dato del 22-12-2026, 8,68 m](visor/captura.webp)

Con el río en 3 m, sin alerta:

![El simulador con el río en 3 m](visor/captura-normal.webp)

En un teléfono de 390 × 844, donde arranca en 2D:

![El simulador en tamaño de teléfono, con 8,68 m](visor/captura-telefono.webp)

Al tocar una marca que dice "foto satelital" aparece un control para ver la foto real encima de la simulación. Acá está al 60 %:

![La foto de Sentinel-2 del 18-12-2026 al 60 % sobre la simulación de 7,70 m](visor/captura-foto.webp)

Al tocar un punto rojo lleno se ve la foto de prensa de ese lugar:

![La cancha del Club Oriental inundada en 2014, sobre la simulación de 7,30 m](visor/captura-prensa.webp)

**Qué pinta:**

- **Azul:** agua según la simulación, con el borde liso.
- **Celeste:** margen de error de una cuadra alrededor del borde.
- **Puntos rojos llenos:** lugares con una foto de prensa que muestra el agua. La foto se abre al tocar el punto, con su crédito y el enlace a la nota.
- **Aros rojos:** lugares donde la prensa informó agua, con cita y el nombre del medio enlazado.
- **Cada crecida muestra solo lo suyo.** En la marca de 2014 se ven las fotos y los informes de 2014. Fuera de las marcas de otras crecidas, y en "Hoy", se ven los de esta, hasta el nivel elegido.
- **Franja de la regla:** amarilla desde 4,50 m y roja desde 5,50 m, las alertas de la Municipalidad de Asunción. Al lado del nivel dice "Sin alerta", "Alerta amarilla" o "Alerta roja"; en las ciudades vecinas agrega "en Asunción", porque no son de ahí.
- **Foto satelital:** al tocar una marca que dice "foto satelital" se sigue viendo la simulación y aparece un control que va de "Simulación" a "Foto satelital". Al moverlo, la imagen real de ese día se ve encima, más o menos transparente. Al mover la regla del nivel, la foto se va.
- **Línea de rayas:** el límite del área simulada.
- **Rayado gris, "sin simular":** tres rellenos más nuevos que el mapa de alturas (el predio del Gran Hospital, en Asunción; el puerto y los depósitos de Mariano Roque Alonso, y el de enfrente, en el Chaco) y la ruta Luque - San Bernardino donde cruza el valle del Salado, que va más alta que el campo.

**Por qué la foto y el azul no coinciden en todo.** El azul es un cálculo y la foto es lo que se vio. El modelo se ajusta para que toda el agua de la foto quede dentro del azul. El azul llega más lejos donde hay árboles o casas, que tapan el agua, o donde el modelo marca de más.

**El cuadro "Hoy"** es la primera marca y con ella arranca la página. Es el último nivel que publicó la DMH.

- **Dice "Hoy" solo si el dato es de hoy.** La página es estática y puede abrirse días después de la última actualización: ahí dice "Ayer" o "Dato del 16-12". El día se calcula con la hora de Paraguay.
- **A la derecha dice cuándo se actualizó:** "actualizado a las 14:06". Es la hora en que se consultó a la DMH, que publica un nivel por día y sin hora.
- **Abajo, cuánto cambió** desde el día anterior: "20 cm más que ayer".
- **Con "Hoy" se ven las fotos y los informes de prensa de esta crecida.**
- **El enlace de la página no lleva nivel mientras está elegido "Hoy".** Así, quien lo abra mañana ve el dato de mañana.

**"Última foto satelital"** es la segunda marca: la foto sin nubes más nueva de esta crecida, con su fecha. Hoy es la del 18-12-2026, con el río en 7,70 m, y la página aclara cuánto subió desde entonces. Si un día la foto es de la misma fecha que el dato, pasa a ser la foto de "Hoy" y esta marca no aparece.

**Dos marcas pueden tener el mismo nivel.** El 16-12-2026 el río llegó a 7,30 m, el nivel de la foto de 2014. Cada marca muestra lo suyo: "Hoy", la simulación y la prensa de esta crecida; "Crecida de 2014", su foto y su prensa. Con la regla en ese nivel queda elegida "Hoy".

**Los datos, siempre al día.** La página se actualiza todos los días y el navegador guarda copias de lo que baja. Para que nadie vea el dato de ayer, y sin bajar todo de nuevo en cada visita:

- **Por el nivel, las marcas y los lugares pregunta siempre al servidor,** diga lo que diga el alojamiento sobre cuánto guardarlos. Son dos archivos que pesan 9 kB entre los dos.
- **La simulación, que es lo pesado, va en cinco archivos, uno por zona, y cada uno lleva en el nombre una huella de su contenido** (`simulacion-cd9b0549ea.webp`). El nombre lo dice el archivo del nivel: si la simulación cambia, cambia el nombre. Por eso el navegador usa su copia sin preguntar y la baja una sola vez.
- **Las fotos satelitales llevan la fecha en el nombre** y no cambian: una foto nueva es un archivo nuevo.
- **Si la pestaña quedó abierta,** al volver a ella pregunta otra vez, como mucho cada cinco minutos. Si hay datos nuevos, o si cambió el día, se carga sola de nuevo.
- **Se comprobó en Chromium (`pruebas/cache.py`) y en Safari de iOS, en el simulador (`pruebas/ios_cache.py`).** Las dos cambian el nivel y agregan un lugar entre dos visitas, con alojamientos de mentira: uno manda guardar todo un día, otro diez minutos (lo que hace [GitHub Pages](https://pages.github.com/), visto el 16-12-2026), otro no dice nada y otro manda preguntar siempre. Antes de este cambio, con los tres primeros la segunda visita mostraba el nivel viejo. Ahora todos muestran el nuevo y ninguno vuelve a pedir la simulación.
- **Por qué la huella.** Hay dos casos en que la simulación se bajaba de nuevo sin haber cambiado, 0,78 MB cada vez:
  - Safari no sabe preguntar "¿cambió?" por un archivo que la página pide con la orden de preguntar siempre: lo baja entero. Se vio en el simulador, con iOS 27.0.
  - GitHub Pages le pone fecha nueva a todos los archivos en cada publicación, hayan cambiado o no. [INFERENCIA] Sale de las cabeceras de dos sitios alojados ahí; no se probó publicando.
- **Lo que la página no puede decidir:** cuánto guarda el navegador el archivo `index.html`. Eso lo fija el alojamiento, e importa solo cuando cambia la página, no los datos.

**Las marcas de la regla,** con los datos del 22-12-2026:

| Nivel | Marca | Foto de satélite |
|---|---|---|
| 8,68 m | Hoy, 22-12-2026 | — |
| 7,70 m | Última foto satelital | 18-12-2026, la más nueva con todas las ciudades del mapa sin nubes. El agua se ve gris claro: refleja el sol |
| 1,92 m | Antes de la crecida | 13-11-2026 |
| 7,30 m | Crecida de 2014 (pico: 7,38 m) | 19-07-2014 |
| 7,36 m | Crecida de 2019 (pico: 7,58 m) | 06-06-2019 |
| 7,50 m | Crecida de 2016 (pico: 7,88 m) | 14-01-2016 |
| 8,01 m | Crecida de 1992 (pico: 8,55 m) | 19-05-1992 |
| 8,20 m | Proyección municipal | — |
| 8,96 m | Crecida de 1983 (pico: 9,01 m, el récord hasta diciembre de 2026) | 04-06-1983 |

Los picos salen de la tabla de crecidas del [anexo de estudios](anexos/estudios-inundacion.md), sección 3.

**Los avisos que ya trae:**

- Un aviso al entrar, una vez por navegador: es una simulación aproximada, no es oficial, puede errar por una cuadra o más.
- Una línea fija al pie del tablero, que no se esconde ni con el tablero achicado: "Simulación aproximada, no oficial. No sirve para saber si una casa se inunda".
- La hoja "Cómo se calcula", que se abre desde esa línea: las cifras de acierto, lo que no tiene en cuenta y los enlaces a la SEN y a la Municipalidad.

**Las fuentes que cita,** en la misma hoja y con enlace: la DMH, el anuncio de la proyección municipal, las alertas del Portal Municipal de Emergencia, Sentinel-2 (Copernicus, ESA), Landsat 4, 5 y 8 (USGS y NASA), Microsoft Planetary Computer, quién dio el pico de cada crecida, FABDEM con su licencia, la Municipalidad, los 21 medios de los informes y las fotos, y el mapa base. Cada foto de satélite lleva además el nombre de su satélite al pie, y cada foto de prensa, su crédito.

**"Novedades",** el tercer enlace de esa línea, abre una hoja con lo que se fue sumando a la página, por día y de lo más nuevo a lo más viejo. Lleva solo lo relevante para quien la usa: el nivel de cada día no figura. Quien ya entró antes ve un punto rojo en el enlace hasta que abre la hoja, si desde su última vez se sumó una fecha. Quien entra por primera vez no lo ve.

**El nombre de la ciudad, en el título,** abre la lista de ciudades. En teléfono y tableta en vertical hay además un botón sobre el mapa, arriba a la izquierda, con el nombre y "Ver otras ciudades": queda a la vista también con el tablero achicado. La lista termina con un enlace al formulario para proponer otra. Hay dos clases:

- **En este mismo mapa: Asunción, Mariano Roque Alonso, Limpio, San Bernardino, San Antonio y Villeta.** Todo va con la regla de Asunción; en Villeta, que tiene la suya, el tablero dice además cuánto marcó ese día o cuánto marcaría. Elegir una mueve el mapa y cambia la dirección: `/`, `/mariano-roque-alonso`, `/limpio`, `/san-bernardino`, `/san-antonio` y `/villeta`. La simulación y las fotos de cada zona se bajan cuando el mapa se acerca a ella. Quien entra por uno de esos enlaces ve el mapa ya ubicado ahí. `/asuncion`, `/mra`, `/mariano`, `/roque-alonso` y `/sanber` llevan a la que corresponde (`visor/_redirects`).
- **Con su propia página, porque está lejos y tiene su propia regla** (`/concepcion/` y `/vallemi/`). Usan esta misma página, con sus datos: la lista y cómo se arma cada una están en `seguimiento/ciudades.py`. La de Vallemí incluye San Lázaro, Tres Cerros y Puerto Casado (`/vallemi/puerto-casado`), que comparten la regla.

**"Acerca de",** el otro enlace de esa línea, abre su propia hoja: dice quién es el autor, con enlace a su perfil de X, y enlaza a este repositorio; dice cómo colaborar, con los formularios para avisar de un lugar con agua y para proponer otra ciudad (son de Google y no piden cuenta) y con la [guía para otra ciudad](docs/otra-ciudad.md); y dice que la página cuenta las visitas y qué partes se tocan, sin cookies, y que Cloudflare conserva unos días registros técnicos de una parte de los pedidos, que pueden incluir la dirección IP ([según su documentación](https://developers.cloudflare.com/workers/observability/logs/workers-logs/), hasta 7 días).

**Lo que hay que saber al usarlo:**

- **El borde liso no es precisión.** Sale de interpolar entre los píxeles de 30 m del modelo.
- **Solo simula el río.** No tiene lluvia, raudales, arroyos, desagües ni filtraciones. Un lugar se moja solo si tiene camino al río por suelo más bajo que el agua.
- **La Costanera queda seca hasta su cresta, pero no encierra lo que tiene detrás.** La prensa informó agua detrás de la Costanera Norte con el río a 7,10 m (Club Oriental, 15-12-2026), lejos de la cresta. Por dónde entra el agua no se sabe.
- **No tiene las obras de la costa posteriores a 2010,** salvo la Costanera.
- **En Chaco'i y Lambaré** nunca se probó.
- **En las fotos el agua no se ve donde hay árboles o casas.** Las de 1983 y 1992 son anteriores a la Costanera. La de 1983 tiene píxeles de 60 m y color aproximado: ese satélite no tenía banda azul.
- **Las fotos de prensa son de cada medio.** El visor no las copia: las muestra desde el sitio del medio, con el crédito y el enlace a la nota. Si un medio pide sacarlas, se borra su fila en `datos/fotos_prensa/` y se corren de nuevo `validacion/fotos_prensa.py`, `validacion/medir.py` y `visor/armar.py`. Si el medio mueve o borra la imagen, el punto queda con el texto y el enlace.
- **El lugar de cada foto sale del pie de foto o del texto de la nota,** no de mirar la imagen. Puede estar corrido una o dos cuadras; cada fila guarda su incertidumbre.
- **Por debajo de 5,87 m no hay informes de prensa para corregir.** El visor lo avisa entre 4,50 y 5,87 m: entre las casas puede marcar agua de más.
- **Por encima del récord, que es el nivel más alto que publicó la DMH (9,39 m el 31-12-2026), nunca se registró.** Es solo el cálculo, sin nada con qué compararlo. La Costanera queda seca hasta su cresta, que el río taparía con 9,96 m.
- **Si la DMH publica un nivel más alto que el récord,** ese día pasa a ser el récord de la regla y del aviso de la página, sin tocar nada (`record_de()`, en `visor/armar.py`). El gráfico de la subida sigue comparando con el de 1983. El 24-12-2026 a las 21:00 la ANNP midió 9,02 m ([ABC Color](https://www.abc.com.py/nacionales/2026/12/24/record-historico-rio-paraguay-supera-la-marca-de-1983-y-asuncion-esta-bajo-agua/)); el dato de la DMH de ese día, que es el que usa la página, fue 8,94 m, y el del 25-12-2026, 9,01 m, igual al récord. Lo pasó el 26-12-2026, con 9,09 m.

**Por qué en teléfono arranca en 2D.** Se midió cuánto cuesta el 3D en una ventana de teléfono (390 × 664). Fue en Chromium, en una computadora, con la red frenada a 1,6 Mbps y 150 ms de demora y el procesador 4 veces más lento: los valores del perfil "Slow 4G" de [Lighthouse](https://github.com/GoogleChrome/lighthouse/blob/main/docs/throttling.md). La memoria de video y la fluidez salen de `pruebas/costo_3d.py` ([salida](pruebas/costo_3d_resultado.txt)); lo que baja y lo que tarda, de `pruebas/medir_carga.py` ([salida](pruebas/medir_carga_resultado.txt)).

| | 3D | 2D |
|---|---|---|
| Qué baja la primera vez | 2,12 MB | 1,34 MB |
| Memoria de video | 158 a 222 MB | 9 MB |
| Mapa completo, con la red y el procesador frenados | 14,9 s | 10,4 s |
| Cuadros por segundo al mover la regla, con el procesador frenado | 17 a 29 | 32 a 42 |

- **La diferencia es sobre todo el relieve:** 0,6 MB más de bajada y las texturas con las que el mapa se dibuja encima de él. Inclinado, el mapa también pide 0,17 MB más de mapa de base. En 2D el relieve ni se pide: se baja recién al pasar a 3D.
- **Las filas de bajada y de tiempo son de la página final,** con la simulación en WebP. Con el PNG eran 2,35 y 1,57 MB, y 15,8 y 11,5 s. Las de la tabla salen de una red lenta de mentira por la que pasa todo (`pruebas/red_lenta.py`). La primera medición, con el freno de red de Chrome, dio menos (2,00 y 1,41 MB; 13,9 y 10,0 s): ese freno no alcanza ni cuenta las teselas que el mapa pide desde su hilo de trabajo. La conclusión no cambió.
- **La memoria de video y la fluidez no se midieron de nuevo con el WebP.** [INFERENCIA] No cambian: la imagen que se lee tiene los mismos píxeles y el mismo tamaño.
- **Sin frenar el procesador,** los dos modos van a 60 cuadros por segundo.
- **No se midió en un teléfono de verdad.** Según esa guía de Lighthouse, frenar 4 veces una computadora rápida equivale más o menos a un teléfono de gama media; para uno de gama baja sugiere frenar 10 veces, que no se midió. La placa de video no se puede frenar. [INFERENCIA] En un teléfono de gama baja la diferencia es por lo menos la de la tabla.
- **Qué cuenta como teléfono:** pantalla táctil con menos de 600 px en su lado más corto. Las tabletas y las computadoras arrancan en 3D. El interruptor 2D/3D sigue en el tablero para todos.

**Cómo está hecho.** `visor/armar.py` guarda el modelo corregido como una imagen WebP sin pérdida de 1400 × 1548 píxeles (0,54 MB) en la que cada píxel dice con qué nivel del río se moja, en pasos de 5 cm. El archivo lleva en el nombre una huella de sus píxeles, para que el navegador lo baje una sola vez. El navegador compara esa imagen con el nivel elegido y repinta: tarda unos 4 ms en Chromium de escritorio. La imagen se baja por partes, para que el cartel de carga pueda decir cuánto va. Las siete fotos de satélite pesan entre 0,08 y 1,2 MB; cada una se baja recién cuando se mueve su control. MapLibre GL JS 5.24.2, mapa base de OpenFreeMap con edificios de OpenStreetMap, relieve de Mapterhorn. No pide cuenta ni clave. Los datos pesan 4,6 MB en total. Para que en el iPhone el mapa llegue hasta arriba, la página mide 140 px de más y arranca corrida esa medida: el porqué está comentado en el CSS de `body`.

**Probado el 16-12-2026, después del rediseño** (tablero nuevo, interruptor 2D/3D, mapa hasta el borde de arriba y botones de acercar y alejar). Los guiones están en [pruebas/](pruebas/LEEME.md).

- **Chromium sin ventana, en 20 tamaños** de 360 × 560 a 1920 × 1080: teléfonos, tabletas y computadoras, en vertical y acostados, con el tablero normal y con una foto satelital. En ninguno el tablero se sale de la pantalla ni quedan tapados los botones del mapa; en teléfono acostado el tablero se desliza por dentro.
- **Chromium a 1440 × 900:** las diez marcas, las siete fotos satelitales al 100 %, el control de la foto y la regla con teclado, la regla con arrastre, los niveles 1,50, 3, 4,50, 5,50, 9 y 12 m con su alerta, el interruptor 2D/3D con clic y con la barra espaciadora, los botones de acercar y alejar con clic y con teclado, la rueda del ratón, el globo con foto de prensa, la hoja de explicación y el enlace `#3.00`. Las 26 fotos de prensa cargaron desde sus sitios.
- **Chromium a 390 × 664 con toque:** el aviso inicial, el asa del tablero, el interruptor 2D/3D, los botones de acercar y alejar, el gesto de dos dedos (también a 768 × 1024 y a 844 × 390), la brújula, la hoja de explicación, la hoja con foto de prensa, una bajada lenta y una fallida de la foto satelital, y los enlaces `#7.30` y `#12`. Sin errores de JavaScript en ninguna de las tres pasadas.
- **Safari de iOS 27.0, en el simulador de Xcode** (iPhone 13 mini, iPhone 18 Pro y iPad Pro de 11 pulgadas, los tres en vertical), con toques automáticos: el aviso inicial, el asa, el interruptor 2D/3D y un pin con foto. En el iPhone 13 mini, además: el asa con arrastre, la regla, una marca con foto satelital y su control, y los botones de acercar y alejar. En los dos iPhone el mapa se ve detrás de la hora y vuelve a verse al cerrar cada ventana.
- **Chrome 158 en el emulador de Android 16** (pantalla de 426 × 844), con toques de verdad: el asa con toque y con arrastre, el interruptor 2D/3D, la fila de marcas deslizada, el control de la foto, la regla, la hoja de explicación (abrir, deslizar y cerrar) y un pin con foto. **En ese emulador el mapa sale en blanco,** también con la versión anterior de la página: ahí se probaron el tablero y los toques, no el mapa.
- **Safari 27.3 de escritorio,** con la ventana a 1440 y a 390 de ancho y las acciones disparadas por script: el interruptor 2D/3D, la marca de 2014 con la foto al 70 %, el asa, la hoja de explicación y los botones de acercar y alejar. Sin errores ni avisos en la consola.

**Después del último cambio** (botones de acercar y alejar en teléfono y franja de alerta debajo del botón de la regla) se repitieron enteras las tres pasadas de Chromium. En el iPhone 13 mini del simulador y en Safari de escritorio se probaron los botones de acercar y alejar y se miró la regla. Las pasadas del iPhone 18 Pro, del iPad y de Android son anteriores a ese cambio.

**Después de los dos cambios siguientes** (arranque en 2D en teléfono y cartel de carga) se repitió esto, sobre la página final:

- **Chromium, las tres pasadas enteras y los 20 tamaños.** Los ocho tamaños de teléfono arrancan en 2D y los doce de tableta y computadora, en 3D. Sin errores de JavaScript.
- **Chromium, el cartel de carga** (`pruebas/carga.py`), con la red y el procesador frenados: la carga inicial en teléfono y en computadora, el paso a 3D y una foto satelital. La barra nunca retrocede y el cartel siempre termina escondido. Además, con la biblioteca del mapa demorada, y cortando a propósito el mapa de base, la simulación, la biblioteca del mapa y una tesela del relieve. En ocho tamaños, de 320 × 568 a 1440 × 900, el cartel no pisa los botones del mapa ni el tablero.
- **Los datos de la simulación son los mismos.** Ahora la imagen se baja por partes: la suma de control de lo que lee la página da igual que con la versión anterior, en Chromium y en Safari de iOS.
- **Safari de iOS 27.0 en el simulador, iPhone 13 mini:** arranca en 2D y no pide relieve; con un toque en el interruptor pasa a 3D y lo baja; los botones de acercar y alejar andan en los dos modos; con el cartel a la vista, el mapa se sigue viendo detrás de la hora.
- **Una vez, en ese simulador, la página no terminó de cargar en 90 s.** No se repitió en 24 recargas seguidas y no se encontró la causa. [INFERENCIA] Pudo ser la red: en la corrida siguiente, a los 2 s todavía no había llegado la biblioteca del mapa, que suele llegar en menos de 1 s.
- **No se repitieron:** Safari de escritorio (ese día el manejador no pudo abrir sesión), el iPhone 18 Pro, el iPad y Android.

**Después del cuadro "Hoy"** (más "Última foto satelital" y los datos siempre al día) se repitió esto, sobre la página final:

- **Chromium, las tres pasadas enteras, los 20 tamaños y el cartel de carga.** Sin errores de JavaScript. Las diez marcas quedan elegidas al tocarlas y cargan las siete fotos satelitales. La suma de control de la simulación no cambió.
- **El cuadro "Hoy"** (`pruebas/hoy.py`, 33 comprobaciones, con el reloj del navegador fijado): dice "Hoy" hasta la medianoche de Paraguay, "Ayer" al día siguiente y la fecha después; cuánto cambió el río; dos marcas con el mismo nivel; la foto satelital del mismo día; el orden de las marcas, y que entra en un teléfono de 360 px de ancho sin cortar textos.
- **La caché con datos que cambian** (`pruebas/cache.py`, 20 comprobaciones): cuatro alojamientos de mentira con datos nuevos entre dos visitas; una publicación que les cambia la fecha a todos los archivos; otra que trae una simulación nueva, y una pestaña que quedó abierta.
- **Alto del tablero:** en teléfono (336 px) y en computadora (525 px), igual que antes. En tableta vertical creció de 375 a 431 px: las marcas ocupan una fila más.
- **Safari de iOS 27.0 en el simulador, iPhone 13 mini:** los siete guiones (`ios_recorrido`, `ios_asa`, `ios_foto`, `ios_botones`, `ios_carga`, y los nuevos `ios_hoy` e `ios_cache`, este dos veces: con y sin cambio de fecha de los archivos). El cuadro "Hoy" y las marcas responden al dedo, la simulación se lee igual que en Chromium (misma suma de control) y la segunda visita muestra el dato nuevo sin volver a pedir la simulación.
- **No se repitió:** Safari de escritorio (ese día no se dejó manejar: "session timed out"), el iPhone 18 Pro y el iPad del simulador, ni Android. La pestaña que quedó abierta se probó solo en Chromium.

**Después de pasar la simulación a WebP** (y de sumar "Quién lo hizo" al final de la hoja) se repitió esto:

- **Chromium, sobre la página final:** las tres pasadas enteras, los 20 tamaños, el cartel de carga, el cuadro "Hoy" y la caché. Sin errores de JavaScript. La suma de control de la simulación no cambió. Los tres tamaños donde el tablero no entra entero son los de siempre: teléfono acostado, donde se desliza por dentro.
- **Safari de iOS 27.0 en el simulador, iPhone 13 mini:** los siete guiones, con la simulación en WebP, antes de sumar "Quién lo hizo" y de retocar los tramos de la barra de carga. Safari lee la simulación igual que Chromium. `ios_asa` falló una vez: el arrastre hacia arriba no abrió el tablero y el guion se cortó. Repetido solo, pasó, igual que en la pasada anterior. No se encontró la causa.
- **Como la serviría Cloudflare Workers,** con `wrangler dev` en la computadora, sin publicar: tipos de archivo, compresión, etiqueta y "no cambió" (304). Los scripts y las capturas no se publican. En Chromium, a tamaño de teléfono y de computadora, la simulación se lee igual y la segunda visita no la vuelve a pedir. El ensayo de publicación (`wrangler deploy --dry-run`) deja afuera esos mismos archivos.
- **Tiempos y megabytes,** de nuevo con `pruebas/medir_carga.py`: son los de la tabla de arriba y los de "Cuánto tarda en cargar".
- **No se repitió:** Safari de escritorio (el manejador sigue sin abrir sesión), el iPhone 18 Pro y el iPad del simulador, ni Android.

**Después de sumar el contador de uso y el dominio** (pedido 26) se repitió esto, sobre la página final:

- **Chromium:** las tres pasadas enteras, los 20 tamaños, el cartel de carga, el cuadro "Hoy" y la caché. Sin errores de JavaScript. La suma de control de la simulación no cambió, y los tres tamaños donde el tablero no entra entero son los de siempre.
- **El contador** (`pruebas/uso.py`, 16 comprobaciones), con el Worker corriendo en la computadora (`wrangler dev`). En http no manda nada. En teléfono y en computadora anota lo que se tocó, lo manda una vez al quedar atrás la pestaña y después manda solo lo nuevo. Una pestaña abierta de fondo va sin tiempos de carga. El Worker acepta todos esos envíos y rechaza uno roto, uno de otro sitio, uno con datos que no corresponden y uno de 5 kB, también mandado en trozos.
- **No se probó:** el contador en Safari, nada de esto publicado en Cloudflare, ni el informe contra datos de verdad.

**Después de sumar "Acerca de"** (pedido 27), sobre la página final:

- **Chromium:** el guion nuevo `acerca.py` en siete tamaños (teléfonos de 360 a 390 de ancho, teléfono acostado, tableta chica y computadora) y las ocho pasadas de siempre, con el contador. Sin errores de JavaScript, y la simulación se lee igual.
- **El tablero mide lo mismo en 19 de los 20 tamaños.** En 600 × 960 el aviso pasó de una línea a dos: el tablero mide 17 px más (336 en vez de 319; con foto satelital, 409 en vez de 392).
- **La hoja entra entera desde 390 × 664.** En 360 × 560 y 375 × 548 hay que deslizarla 115 y 103 px; en el teléfono acostado, 177 px.
- **En el sitio publicado,** con la versión de antes del "Acerca de": carga entera en teléfono y en computadora (Chromium), sin errores y con la misma simulación. `/uso` rechaza un envío roto, uno de otro sitio y un pedido que no es envío. No se mandó ningún envío válido.
- **Publicado:** `acerca.py` pasa también contra <https://crecidasparaguay.app>, en los siete tamaños y sin errores, sin mandar envíos al contador ni a Web Analytics.
- **No se probó:** el "Acerca de" en Safari.

**Después de poner "Autor: @warxio_" en su propia línea** (pedido 28), sobre la página final:

- **Chromium:** `acerca.py` en los siete tamaños y las ocho pasadas de siempre, con el contador. Sin errores de JavaScript.
- **La hoja creció unos 32 px.** Ahora hay que deslizarla también en 390 × 664, 8 px; en 360 × 560 y 375 × 548, 147 y 136 px; en el teléfono acostado, 209 px. Desde 390 × 844 entra entera.
- **Publicado:** `acerca.py` pasa también contra <https://crecidasparaguay.app>, en los siete tamaños, con las mismas medidas y sin errores, sin mandar envíos al contador ni a Web Analytics.
- **No se probó:** en Safari.

**Después de sumar "Cómo subió el río"** (pedido 30), sobre la página final:

- **Chromium:**
  - el guion nuevo `subida.py` en cinco tamaños (360 × 560, 390 × 664, 844 × 390, 768 × 1024 y 1440 × 900): la marca al lado de "Hoy", la reproducción hasta el último dato, el arrastre, las flechas, la regla que pausa, el asa durante la reproducción, "‹ Marcas" y Escape;
  - con un solo día de subida no aparece la marca;
  - las ocho pasadas de siempre;
  - sin errores de JavaScript.
- **Con el gráfico abierto, el tablero mide** 325 px en 360 × 560 y en 390 × 664, 352 en 768 × 1024 y 529 en la computadora. La primera versión medía 448 y 447 en teléfono y tapaba casi todo el mapa. Cerrado, en 390 × 664 mide 382 px en vez de 336: el botón ocupa una fila. Sin el gráfico, lo mismo que antes. En el teléfono acostado ocupa la altura entera, como siempre, y se desliza.
- **Safari de iOS 27.0 en el simulador, iPhone 13 mini,** con el dedo:
  - con `ios_subida.py`: abrir, reproducir, arrastrar y volver, con el mapa detrás de la hora;
  - con `ios_hoy.py`, la suma de control de la simulación: da igual que antes.
- **Después, una revisión del código encontró cinco cosas, ya arregladas y con su prueba en `subida.py`:**
  - al pausar a mitad de camino, el mapa y la fecha grande podían decir días distintos;
  - el enlace quedaba con el nivel del gráfico, y una pestaña que se recargaba con datos nuevos abría en el dato viejo;
  - con el río bajando, el resumen y las barras iban a decir de menos o salirse de lugar;
  - un día sin dato de la DMH se contaba mal;
  - el aviso de precisión del nivel se escondía, y el contador anotaba "reprodujo" al pausar.
  
  Sobre eso se repitieron `subida.py` y las ocho pasadas de Chromium, sin errores. La pasada del simulador de iOS es de antes de estos arreglos.
- **Una corrida de `subida.py`,** con el simulador encendido, se cortó esperando el fin de la reproducción. La siguiente pasó. No se encontró la causa.
- **No se probó:** en un teléfono de verdad, en Safari de escritorio ni en Android.

**Después de sumar "Novedades"** (17-12-2026), sobre la página final:

- **Chromium:** el guion nuevo `novedades.py` en siete tamaños (de 360 × 560 a 1440 × 900): los tres enlaces del aviso en la misma línea y sin pisarse; el punto rojo para quien ya entró, que se apaga al abrir la hoja y no vuelve al recargar; sin punto la primera vez; con punto si vio una fecha más vieja.
- **El tablero mide lo mismo en 19 de los 20 tamaños.** En 360 × 560 el aviso pasa a tres líneas y el tablero mide 18 px más (420 en vez de 402).
- **También pasaron** `tamanios.py`, `acerca.py`, `regresion.py` y `hoy.py`, sin errores de JavaScript. No se probó en Safari.

**Después de sumar la foto del 16-12-2026 y el lugar de Sajonia** (17-12-2026), sobre los datos nuevos:

- **Chromium:** las ocho pasadas de siempre y `subida.py`, sin errores de JavaScript.
- **La simulación cambió, como se esperaba:** la suma de control de lo que lee la página pasó de 105563119 a 2084583280. Son los mismos 2.167.200 píxeles. Cambiaron los valores porque cambió la corrección del modelo.
- **No se repitió en Safari:** no se tocó cómo se baja ni cómo se lee la simulación.

**Después de sumar la lista de ciudades** (22-12-2026), sobre la página final:

- **Chromium:** el guion nuevo `ciudades.py` en ocho tamaños (de 360 × 560 a 1440 × 900): el título en una línea, sin tocar el 2D/3D ni tapar el asa del tablero; la lista abre, se anota para el contador y cierra.
- **También pasaron** `tamanios.py`, `gestos.py`, `acerca.py`, `novedades.py`, `regresion.py`, `acercar.py`, `carga.py`, `hoy.py`, `cache.py` y `uso.py`, sin errores de JavaScript. La suma de control de la simulación no cambió.
- **`subida.py` marca una falla que ya estaba:** en 360 × 560, con el gráfico abierto, el tablero mide 342 px, el 61 % de la pantalla, y el guion pide 60 % o menos. El sitio publicado mide lo mismo.
- **`/asuncion`,** con y sin barra final y con tilde, lleva a la página principal: comprobado en el sitio publicado. No se probó en Safari.

**Después de sumar Mariano Roque Alonso, Limpio, San Antonio y Villeta al mismo mapa** (22-12-2026), sobre la página final:

- **Chromium, `ciudades.py` en ocho tamaños:** elegir cada una lleva el mapa ahí sin cargar otra página, con un lugar conocido de su costa a la vista; el título entra en una línea; `/limpio`, `/mariano-roque-alonso`, `/san-antonio` y `/villeta` abren el mapa ya ubicado (con `wrangler dev`).
- **Cada zona se baja cuando hace falta (`zonas.py`):** un teléfono en Asunción baja solo lo de Asunción; al arrastrar el mapa, la zona vecina se pide antes de que se vea, y una sola vez; por el enlace de una ciudad se espera solo lo suyo; si una zona falla, el resto sigue andando y a los 10 segundos se vuelve a intentar.
- **Asunción no tarda más en cargar.** En un teléfono con 4G lento (`medir_carga.py`, dos visitas), el agua se ve a los 9,3 s y se bajan 1,31 MB; antes de sumar ciudades eran 9,4 s y 1,32 MB (una visita). Ir de Asunción a Villeta, con esa red, tarda unos 2 s.
- **Las sumas de control de la simulación** son cuatro, una por archivo: 2904704759, 2430165862, 4234146195 y 100988737 (2.167.200, 1.182.672, 313.404 y 1.293.111 píxeles). La de Asunción cambió porque los dos rellenos ya no se simulan y porque su última fila de píxeles quedaba siempre seca.
- **También pasaron** las demás pasadas de Chromium y las páginas de las otras ciudades, sin errores de JavaScript. `subida.py` sigue marcando la falla de 360 × 560 que ya estaba.
- **No se probó** en Safari ni en un teléfono.

**Después de sumar San Bernardino y la ruta que viene de Luque** (28-12-2026), sobre la página final:

- **Chromium:** `ciudades.py` en ocho tamaños, `zonas.py`, `tamanios.py`, `gestos.py`, `regresion.py`, `acerca.py`, `novedades.py`, `hoy.py`, `uso.py`, `carga.py`, `ayuda.py compu` y las páginas de las otras ciudades, sin errores de JavaScript. `acercar.py` y `cache.py` pasaron antes de los últimos retoques de encuadre y de textos.
- **La simulación de Asunción y la del sur son idénticas a las de antes.** La del norte y la del este cambian solo junto a la ruta y al valle.
- **En teléfonos se abre sobre la ruta y el norte del lago;** el pueblo queda debajo del tablero y se ve al achicarlo o mover el mapa.
- **No se probó** en Safari ni en un teléfono. No se volvió a medir cuánto tarda en cargar.

**Después de sumar el botón de la ciudad sobre el mapa** (22-12-2026), sobre la página final:

- **Chromium, `ciudades.py`:** en las cinco pantallas con el tablero abajo, el botón se ve entero con el tablero abierto y achicado, no toca los botones del mapa y abre la lista. En las otras tres no está, porque el título se ve siempre.
- **Asunción arranca encuadrada en la costa.** Antes, en teléfonos chicos (360 × 560 y 375 × 548) se veían calles y casi nada de río.
- **Una falla encontrada y arreglada:** si se elegía una ciudad antes de que el mapa terminara de cargar, el mapa quedaba a medio armar. `zonas.py` ahora lo prueba.
- **Safari de iOS 27 en el simulador** (iPhone 13 mini): el botón, con el tablero abierto y achicado, y con un toque; ir a Villeta. El mapa sigue llegando hasta arriba, detrás de la hora.
- **Carga:** 9,1 s hasta ver el agua y 1,26 MB, en un teléfono con 4G lento.
- **También pasaron** las demás pasadas de Chromium y la página de Concepción. `subida.py` sigue marcando la falla de 360 × 560 que ya estaba.
- **No se probó** en un teléfono real.

**Después de arreglar la página adentro de otras apps del iPhone** (22-12-2026), sobre la página final. En el navegador de X, los toques caían más arriba de donde se tocaba y "Entendido" y "Cerrar" no respondían:

- **La causa:** en el iPhone el documento arranca corrido 140 px, para que el mapa llegue detrás de la hora en Safari. Si una app tapa parte de la página con `obscuredContentInsets`, iOS no se entera de ese corrimiento. Ahora se corre solo en Safari y en la página agregada a la pantalla de inicio.
- **Una app de prueba que imita a X** (`embebido.py`, iPhone 16 con iOS 27.0 en el simulador), de cinco maneras: los botones en su lugar, "Entendido" y "Cerrar" cierran, y cada toque cae donde se apoya el dedo. Con la página anterior fallaban cuatro de las cinco.
- **La lista de ciudades** podía quedar más alta que lo visible, con "Cerrar" afuera. Ahora ninguna ventana pasa de lo que se ve.
- **Safari de iOS y la página agregada a la pantalla de inicio:** igual que antes, con el mapa detrás de la hora.
- **Chrome de Android, en el emulador:** el recorrido entero con toques. **Chromium:** el tablero, los botones y las ventanas miden lo mismo que antes en los 20 tamaños.
- **No se probó** en la app de X de verdad.

**Después de sumar "Ayuda"** (24-12-2026), sobre la página final:

- **El guion nuevo `ayuda.py`,** contra `wrangler dev` y una base de prueba: entrar por el botón y por `/ayuda`, los filtros, la lista, los botones, sumar un lugar, y qué acepta y qué rechaza el Worker. En los 20 tamaños el tablero entra y deja 200 px o más de mapa.
- **Safari de iOS 27 en el simulador** (iPhone 13 mini, `ios_ayuda.py`): lo mismo. Ahí apareció una falla, ya arreglada: al sumar un lugar el mapa no terminaba de acercarse.
- **También pasaron** las demás pasadas de Chromium y las páginas de Concepción y Vallemí. `subida.py` sigue marcando la falla de 360 × 560 que ya estaba.
- **El tablero mide 6 px más** en teléfono (388 en 390 × 664), por el botón nuevo.
- **No se probó** en un teléfono de verdad: ahí falta ver que WhatsApp y Google Maps abran sus apps. Tampoco con la base publicada, que todavía no existe.

**No se probó:** un teléfono ni una tableta de verdad, Firefox, las pantallas acostadas fuera de Chromium y el mapa en Android. El costo del 3D se midió en Chromium de computadora, no en un teléfono. El gesto de dos dedos se probó solo en Chromium: el simulador de iOS apoya un dedo a la vez. En ese simulador tampoco se pudo deslizar la fila de marcas con el dedo automático; sí en Android.

**Cuánto se usa** (pedido 26). Con dos herramientas de Cloudflare, gratis y sin cookies:

- **Cloudflare Web Analytics:** visitas, de dónde llegan, país, aparato, navegador y cuánto tarda en cargar la página (las "Core Web Vitals"). No necesita código: Cloudflare agrega su script a la página publicada cuando se activa en el panel. Comprobado en el sitio publicado: lo agrega cuando la página se pide como la pide un navegador (`Accept: text/html`), solo en <https://crecidasparaguay.app>; en la dirección de `workers.dev`, no. Se mira en el panel de Cloudflare, en Web Analytics. Según Cloudflare, ["no recolecta ni usa datos personales"](https://developers.cloudflare.com/web-analytics/about/) y no tiene eventos propios: [no cuenta toques](https://developers.cloudflare.com/web-analytics/faq/).
- **El contador de uso**, para lo que Web Analytics no cuenta: qué partes del visor se usan (la regla, las marcas, la foto satelital, los puntos de prensa, el 2D/3D, los botones del mapa, la hoja), qué marcas se tocan y cuánto tardó en verse el agua. Cuando la pestaña queda atrás o se cierra, la página manda todo en un solo pedido a `/uso`. Lo recibe un Worker de unas 80 líneas (`servidor/uso.js`), que lo comprueba y lo guarda en [Workers Analytics Engine](https://developers.cloudflare.com/analytics/analytics-engine/), donde queda tres meses. No guarda la dirección IP ni el navegador.
- **Se cuenta una de cada dos visitas,** y solo en el sitio publicado (en la computadora no manda nada). Cada envío es un pedido al Worker, y el plan gratis de Cloudflare da [100.000 por día para toda la cuenta](https://developers.cloudflare.com/workers/platform/limits/#daily-requests). Los archivos del sitio no pasan por el Worker: según Cloudflare, se sirven [gratis y sin límite](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/). [INFERENCIA] Si un día se pasa el límite, deja de andar solo el contador, hasta las 21:00 de Paraguay, cuando el límite vuelve a cero. La cifra está en `CADA_CUANTAS_VISITAS`, en `visor/index.html`.
- **El informe:** `uv run seguimiento/uso.py` (los últimos 7 días; `--dias 30` para más). Dice visitas por día, cuántas se fueron antes de ver el agua, qué hizo la gente de cada 100 visitas y cuánto tardó en verse el agua según el aparato. Necesita un token de solo lectura: cómo crearlo está al principio del script.

**Ayuda** (pedido 47), en <https://crecidasparaguay.app/ayuda> o con el botón verde: dónde donar, dónde retirar comida, albergues y salud. Sus pines y los de prensa no se ven nunca juntos. Cada ficha tiene un botón a WhatsApp, otro para llamar y otro que abre el lugar en Google Maps.

- **De dónde salen:** los albergues, los dispensarios y seis puntos de donación, del [Portal Municipal de Emergencia](https://emergencia.asuncion.gov.py/), que se lee una vez por día (`seguimiento/ayuda.py`). Otros, de la prensa, con su nota (`datos/ayuda/lugares.csv`). El resto lo suma la gente desde la página.
- **Lo que suma la gente aparece al instante,** sin revisión previa. Va con el pin blanco y su ficha dice "Lo informó una persona". Lo recibe el Worker (`servidor/ayuda.js`) y queda en una base [D1](https://developers.cloudflare.com/d1/), sin nada de quien lo mandó. Rechaza enlaces, cuentas y pedidos de plata. Un lugar no vence: queda hasta que se saca a mano (`uv run seguimiento/ayuda.py --sacar <número>`).
- **Cuánto se usa:** el Worker guarda qué se hace en Ayuda y cada lugar nuevo (`servidor/panel.js`), sin nada de quien lo hizo, para verlo con gráficos en el panel de Cloudflare. Las consultas están en [seguimiento/panel.md](seguimiento/panel.md). Cuántos lugares sumó la gente, también con `uv run seguimiento/ayuda.py --numeros`.
- **No verificado:** no se llamó a ningún lugar. De los 164 albergues de la planilla (24-12-2026), 50 no tienen una ubicación que se pueda leer: están en la lista, no en el mapa. Las familias son las del último día cargado, que no es de hoy. En 22 de los 116 que se pudieron ubicar esa mañana, el mapa pinta agua con el nivel de hoy, 8,94 m: puede estar mal el mapa o la ubicación, y la ficha lo dice.
- **Los teléfonos** son los que muestra el portal. No están en este repositorio: `datos/ayuda/portal.json` y `visor/datos/ayuda.json` se generan y no se suben.
- **La base se crea una sola vez,** antes de publicar: `npx wrangler d1 create crecidas-ayuda` y `npx wrangler d1 migrations apply crecidas-ayuda --remote`. En otro alojamiento no hay base: la página muestra igual los lugares de los organismos y de la prensa.

**Para publicarlo** se usa Cloudflare Workers: los archivos de `visor/`, el contador de uso y los lugares que suma la gente. Desde la carpeta del repositorio: `npx wrangler deploy` (la primera vez, antes, `npx wrangler login`). Antes de subir arma de nuevo todas las ciudades (`seguimiento/ciudades.py --sin-red`, con `uv`), y si una falla no publica nada. Queda en <https://crecidasparaguay.app>, el dominio propio, y también en la dirección de `workers.dev` de la cuenta. `wrangler.jsonc` publica `visor/` menos los scripts y las capturas, que lista `visor/.assetsignore`. Una sola vez, en el panel de Cloudflare: Web Analytics, "Add a site", elegir `crecidasparaguay.app` y "Done". Sirve también cualquier otro alojamiento de archivos estáticos: alcanza con subir `visor/index.html` y `visor/datos/`, reemplazando la carpeta `datos/` anterior. Ahí no hay contador de uso: la página manda sus envíos a `/uso` y el alojamiento contesta que no existe, sin que se note. Qué cambia según el alojamiento y qué mirar después de publicar: [anexos/carga.md](anexos/carga.md), secciones "El alojamiento" y "Al publicar".

**Cuánto tarda en cargar.** En un teléfono de mentira con 4G lento, la primera visita tarda 10,4 s y baja 1,34 MB; quien vuelve al día siguiente tarda 1,9 s y baja 35 kB. Con la simulación en PNG eran 11,7 s y 1,57 MB. Hay dos opciones más, medidas y sin hacer, para cuando haya tráfico: [anexos/carga.md](anexos/carga.md).

## Mariano Roque Alonso y Limpio

Están en el mismo mapa desde el 22-12-2026. No tienen regla propia: usan la del Puerto de Asunción. Adentro del recuadro de Asunción (hasta el puente Remanso, más o menos) vale el modelo de Asunción; más al norte y al este, este otro:

`cota del agua = 54,04 + lectura en Asunción + 0,036 m por cada km de río hacia arriba`

- **La pendiente** sale de comparar las reglas el 22-12-2026: 3,6 cm por km entre Asunción y Concepción. Entre Villeta y Asunción es de 4,2 (1,33 m en 31 km).
- **Lleva la misma corrección de +0,79 m** fuera de lo edificado. No se ajustó con datos de esa zona.
- **Los dos rellenos nuevos no se simulan.** Se dibujaron sobre una imagen de Planet Labs del 14-12-2026 (© Planet Labs PBC, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.es), en [Planet Crisis Response](https://source.coop/planet/disasterdata)).

**Contra 14 fotos de satélite con el río crecido** (de 6,55 a 8,96 m), solo donde el mapa muestra este modelo:

| Dónde | Agua vista que moja | Suelo abierto seco que deja seco |
|---|---|---|
| Mariano Roque Alonso y Limpio | 99 % | 99 % |
| De esa costa, el valle del Salado | 100 % | 99 % |
| Villa Hayes y el Chaco | 99 % | 99 % |

"Suelo seco" se mide como en Asunción desde el 23-12-2026: suelo abierto que la foto muestra claramente seco. Lo permiten 12 de las 14 fotos; las de 1983 no. Antes se contaba todo el suelo abierto donde no se veía agua, y daba 92, 92 y 94 %. [INFERENCIA] Parte de ese suelo tenía agua debajo del pasto. El modelo no cambió.

**Contra la prensa hay solo cuatro informes, en dos lugares:** las pescaderías de Remanso y el puerto de Piquete Cué. Acierta los cuatro a una cuadra y tres en el punto. Son muy pocos para dar una cifra de error, y la página lo dice. Puerto Fénix se ve como pin pero no cuenta: está en el relleno del puerto, que no se simula.

**Donde los dos modelos se tocan** no quedó ningún salto a la vista con 4, 5, 6,5 y 8,7 m. Con 8,7 m, en la parte donde se pisan coinciden en 352 de las 368 ha que moja cualquiera de los dos en la costa este.

**Lo que no se sabe:**

- El Salado y el Itay desbordan también con agua propia y con lluvia. La página muestra solo el agua que les entra del río Paraguay.
- En Costa Azul (Limpio), con más de 8 m, marca mucha agua entre las casas. No hay informes para saber si es así.
- [INFERENCIA] Con 8,50 m la simulación tapa los últimos 500 m de la ruta a Piquete Cué. El 21-12, con ese nivel, [Última Hora](https://www.ultimahora.com/piquete-cue-canoas-se-desplazan-sobre-la-ruta-y-250-familias-ya-dejaron-sus-casas) contó que ahí la gente andaba en canoa, sin decir en qué tramo.

## San Bernardino y la ruta que viene de Luque

Están en el mismo mapa desde el 28-12-2026: el valle del Salado, el lago Ypacaraí, San Bernardino y la costa de Areguá. El lago desagua en el río Paraguay por el río Salado; con el río crecido, el agua entra por ese valle. Eso es lo que se simula (`validacion/simular_lago.py`), con la regla de Asunción:

- **La altura del agua es la que tiene el modelo del norte donde el valle cruza su borde** (longitud -57,40), sin sumarle pendiente hacia el lago.
- **El desfase es de +0,25 m y no de +0,79.** Con el de Asunción mojaba en el valle entre 73 y 79 % del agua que ven las fotos. Se pasa de uno al otro en 2 km, para que el agua no salte.
- **La ruta va sin simular,** en una franja de 45 m a cada lado (`datos/lago/ruta.geojson`, trazado de OpenStreetMap). El terreno de 30 m no tiene su terraplén. El cartel sobre la ruta dice "Ruta sin simular: no sabemos si se puede pasar"; en un teléfono muy chico (360 × 560) queda tapado por los botones hasta que se mueve el mapa o se achica el tablero.

**Contra 10 fotos de satélite con el río crecido** (de 6,63 a 8,96 m):

| Dónde | Agua vista que moja | Suelo bajo seco que deja seco |
|---|---|---|
| Valle del Salado | 93 % | 97 % |
| Orilla del lago | 6 % | 100 % |

- **El suelo seco lo permiten 8 de las 10 fotos,** hasta 8,01 m; las de 1983 no. Con el río más alto puede marcar agua de más y no se midió.
- **Eligiendo el desfase sin cada foto y midiendo en esa, da lo mismo:** 93 y 97 %, y las diez veces sale 0,25.
- **Dos comprobaciones con imágenes que no se usaron para elegirlo.** En la foto del 25-12-2026 (9,01 m, con nubes finas, mirada a ojo) el borde simulado sigue el del agua en las dos orillas del valle, y la ruta y el peaje asoman. En el radar del 19-12-2026 (8,07 m) moja toda el agua que se ve, pero deja seco solo 55 % del suelo donde el radar no ve agua. [INFERENCIA] Parte tiene agua debajo del pasto o de los árboles. El radar deja sin dato la mitad del valle.
- **En la orilla del lago se queda corta:** hasta 8,01 m no moja nada de lo que ven las fotos (hasta 120 hectáreas alrededor del lago), porque el lago sube por su cuenta. Con 8,96 m moja 80 %.

**La prensa de esta crecida coincide, pero no da un lugar para controlar:** el 23-12-2026, con 8,82 m, [La Nación](https://www.lanacion.com.py/pais/2026/12/23/de-los-incendios-a-la-inundacion-humedales-del-lago-ypacarai-quedaron-bajo-agua/) contó agua a los dos lados de la ruta y la calzada habilitada.

**Lo que no se sabe:**

- Cuánto sube el Salado con la lluvia. En junio de 2015 [tenía cortada esta ruta](https://www.hoy.com.py/nacionales/ruta-luque-san-ber-seguir-clausara-por-desborde-de-ro), que estaba en obra, con el río en 5,11 m en Asunción.
- A qué altura está la calzada, y con qué nivel la taparía el agua.
- Cuánto se equivoca entre las casas de San Bernardino y Areguá: no hay ningún informe con calle. La DMH tiene una regla automática en el Club Náutico San Bernardino, pero no se encontró su altura sobre el nivel del mar ni su serie.

## San Antonio y Villeta

Están en el mismo mapa desde el 22-12-2026, al sur del recuadro de Asunción.

- **Villeta tiene su propia regla** ([DMH, estación 2000086211](https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php?code=2000086211)), que sube y baja casi junto con la de Asunción. Con los 41 días que tienen dato en las dos y más de 4 m en Asunción, entre 1983 y 2026: `Villeta = 0,959 + 0,886 × Asunción`. El peor día se apartó 25 cm; el 22-12-2026, 12 cm (marcó 8,53 m y la cuenta da 8,65).
- **La altura del agua en Villeta** es el cero de su regla, 52,86 m ([Universidad Católica, 2017](https://rioparaguay.uc.edu.py/wp-content/uploads/2019/03/Informe-de-Avance-14-IINV-280-30MARZO17.pdf)), más esa lectura. En el medio, San Antonio incluido, la diferencia se reparte por kilómetro de río: 31 km entre las dos reglas.
- **El desfase de +0,79 m se va apagando hasta Villeta** del lado paraguayo. Con el desfase entero, la Costanera y el barrio San Juan se mojaban mucho después de lo que informó la prensa.

**Contra 12 fotos de satélite con el río crecido** (de 6,55 a 8,96 m):

| Dónde | Agua vista que moja | Suelo abierto seco que deja seco |
|---|---|---|
| Villeta, suelo bajo | 95 % | 97 % |
| San Antonio, suelo bajo | 99 % | 71 %, pero son solo 6 hectáreas por foto: no alcanza para medirlo |
| Orilla argentina | 100 % | 93 % |

"Suelo seco" se mide como en Asunción desde el 23-12-2026: suelo abierto que la foto muestra claramente seco. El modelo no cambió.

- **Lo permiten 9 de las 12 fotos,** hasta 8,01 m; las de 1983 no. En la de 8,01 m (1992), la orilla argentina da 74 %: con el río más alto puede marcar agua de más ahí.
- **Antes daba 89, 39 y 47 %,** y la página decía que en la orilla argentina marcaba agua de más. Se contaba como seco todo el suelo abierto donde no se veía agua. [INFERENCIA] Parte de ese suelo tenía agua debajo del pasto.
- **En la orilla argentina, el suelo claramente seco es solo 18 % de ese suelo abierto sin agua a la vista** (56 % en Villeta). Del resto no se puede saber si está seco, y ahí el modelo marca agua en 63 %. La página lo dice.
- **La corrección de +0,79 m hace falta en la orilla argentina:** sin ella deja seco 56 % en vez de 93 %.

**Contra la prensa hay siete informes en seis lugares,** todos mojados: el Paseo Costero de San Antonio y cinco puntos de la costa de Villeta. Acierta los siete a una cuadra y cinco en el punto. En la Costanera de Villeta se queda corta: tenía agua con 4,25 m y la simulación la moja recién con 5,96 m. La página dice las dos cosas.

## Validación

Todo lo de esta sección es de Asunción.

**El modelo.** Un píxel de 30 m queda bajo agua cuando su terreno está por debajo de la cota del agua y hay un camino de agua hasta el río. El terreno sale de FABDEM V1-2. Código: [validacion/modelo.py](validacion/modelo.py).

**El criterio, fijado antes de medir.** Pasa si acierta a una cuadra o menos (100 m) en 9 de cada 10 puntos de control.

### Prueba 1: 62 lugares con nombre

Son lugares que la prensa dio por mojados (46) o secos (16) con el río en un nivel conocido, entre 1983 y diciembre de 2026. Cada uno tiene cita, fuente y coordenada: [anexos/puntos-control.md](anexos/puntos-control.md) y `datos/puntos_control.csv`.

| Variante del modelo, sin ajustar | A una cuadra o menos | En el punto exacto |
|---|---|---|
| FABDEM + Costanera, con el desfase de +0,79 m solo fuera de lo edificado (la base del visor) | 57 de 62 (91,9 %) | 39 de 62 (62,9 %) |
| FABDEM + Costanera agregada a mano | 57 de 62 (91,9 %) | 40 de 62 (64,5 %) |
| FABDEM sin tocar | 55 de 62 (88,7 %) | 39 de 62 (62,9 %) |
| FABDEM con el desfase de altura de +0,79 m | 52 de 62 (83,9 %) | 30 de 62 (48,4 %) |
| Copernicus GLO-30 sin tocar | 52 de 62 (83,9 %) | 26 de 62 (41,9 %) |

Con FABDEM sin tocar, por crecida:

| Crecida | Lugares | A una cuadra | En el punto |
|---|---|---|---|
| 1983 (9,01 m) | 9 | 8 | 2 |
| 2014 (7,20 m) | 2 | 2 | 1 |
| 2015-16 (6,78 a 7,88 m) | 7 | 6 | 5 |
| 2019 (6,86 a 7,54 m) | 7 | 6 | 6 |
| Diciembre 2026 (5,87 a 9,33 m) | 37 | 33 | 25 |

Con la base del visor, los 5 lugares donde falla por más de una cuadra son tres puntos de la avenida Stella Maris, la esquina de Presidente Franco y Colón, y el predio del Gran Hospital. En los cuatro primeros el modelo se queda corto. En el quinto marca agua de más: es un relleno de 2017 a 2019 ([ABC Color](https://www.abc.com.py/economia/2025/04/24/gran-hospital-de-asuncion-sera-edificado-sobre-un-terreno-rellenado-del-banado-sur-mopc-licito-obras/)), más nuevo que el mapa de alturas. Estaba seco con 9,33 m. Desde el 31-12-2026 la página no lo simula: va rayado, con el borde dibujado sobre la foto de Sentinel-2 del 18-12-2026 (`datos/rellenos_asuncion.geojson`). Sigue contando como falla en todas las cifras.

### Prueba 2: agua vista en fotos de satélite

Hay 44 fotos con el nivel del río de ese día, de 1,69 a 8,96 m: 4 de 1983 y 1992 y 40 desde 2014. La del 04-06-1983 muestra la crecida récord con el río en 8,96 m. La del 29-12-2015 (7,86 m) salió 100 % cubierta de nubes. Las cifras de esta prueba son de las primeras 11 fotos de crecida y del modelo sin el desfase; las de todas las fotos están en la prueba 4.

![Crecida de 1983 vista por satélite contra el modelo](validacion/figuras/1983-06-04_mss.png)

- **Donde el agua se ve, el modelo casi nunca se queda corto.** Marca entre 98,8 y 100 % del agua vista en las 7 imágenes de 2014 a 2026. En mayo de 1992 (8,01 m) marca 97,4 % y en junio de 1983 (8,96 m), 95,8 %. En agosto de 1983 (6,91 m), 87,9 %.
- **El satélite no sirve para saber si el modelo moja de más.** De 15 lugares que la prensa dio por inundados y que tienen imagen, el satélite muestra agua en 2, agua en el píxel de al lado en 5 y tierra en 8.
- **Por eso no se usó el borde del agua vista como criterio.** Con 7,0 a 7,5 m el modelo moja entre 9 y 13,5 km² de Asunción donde el satélite no ve agua. De eso, entre 3,5 y 4,5 km² son zona edificada y entre 5 y 7,3 km² son árboles.
- **En 1983 el satélite vio agua donde el modelo no la marca:** la zona del puerto (en rojo en el mapa). Coincide con las crónicas.

Todas las figuras están en `validacion/figuras/`. Las cifras por fecha, en `datos/validacion.csv`.

### Prueba 3: radar contra foto

El radar Sentinel-1 atraviesa las nubes. Se comparó su agua con la de la foto óptica más cercana, a 10 m, donde los dos tienen dato. El umbral del radar se fija en cada escena con agua y tierra seguras, sin mirar la foto.

| Radar | Foto | El radar encuentra | La foto le confirma | El radar ve |
|---|---|---|---|---|
| 13-11-2026 (1,92 m) | 13-11-2026, el mismo día | 89 % del agua de la foto | 90 % de su agua | 24 % de la zona |
| 12-12-2026 (6,38 m) | 13-12-2026 (6,63 m) | 84 % | 94 % | 23 % de la zona |

- **El radar queda sin dato en el 76 % de la zona,** que es edificado o arbolado. El 13-12-2026 la foto muestra 20,1 km² de agua en esos lugares.
- **Dentro de Asunción el radar no sirve para probar el modelo.** Marca 0,3 a 0,4 km² de agua nueva con cualquier nivel. El 13-11, con el río bajo, ya marcaba 0,39 km² que la foto del mismo día no confirma.
- **Sirve para ver crecer el río en campo abierto,** del lado del Chaco y en la bahía. Por eso el visor no lo usa.

Cifras en `datos/validacion_radar.csv`. Más detalle y la comparación con el producto oficial Copernicus GFM: [anexos/plataformas-satelite.md](anexos/plataformas-satelite.md).

### Prueba 4: el modelo corregido, que es el del visor

El visor usa el modelo con tres correcciones (`validacion/medir.py`):

1. **Desfase fuera de lo edificado.** Se suma 0,79 m a la lectura que moja cada píxel, salvo entre las casas. Es la diferencia entre las cotas locales y la referencia del modelo, medida en un mojón.
2. **Escalera de fotos de satélite.** 40 fotos desde 2014, con el río entre 1,69 y 7,88 m. La última, del 18-12-2026 (7,70 m), entró el 22-12-2026. Donde una foto muestra agua unida al río, el modelo no puede pedir más río que ese. Donde muestra suelo abierto y seco, no puede pedir menos. Si dos fotos se contradicen, manda la más nueva.
3. **Lugares informados.** En cada lugar la lectura se mueve lo justo para coincidir con el informe. La corrección se reparte a los alrededores y se apaga a 250 m.
4. **Camino al río.** Después de cada corrección, un lugar se moja recién cuando tiene camino al río por lugares mojados. La Costanera no corta ese camino. Sin este paso, en la foto del 31-12-2015 el agua del arroyo Ferreira, unida al río solo a través de las nubes, quedaba como agua del río: había manchas sueltas en San Vicente, sobre suelo de 95 a 119 m sobre el nivel del mar. Con el río en 7,50 m eran 587 píxeles de 30 m, 0,5 km². Se sacaron el 17-12-2026; las cifras de los lugares con nombre no cambiaron.

**Por qué el desfase va solo fuera de lo edificado.** Las fotos permiten medir el error del modelo en suelo abierto: en 19.581 píxeles vistos secos con un nivel y con agua con otro, el modelo los moja con 1,48 m menos de río que lo visto (mediana; 1,91 m dentro de Asunción). Lo calcula `validacion/sesgo.py`. Entre casas pasa lo contrario: con el desfase, el modelo acierta 18 de 25 informes de agua en vez de 21.

**Qué fotos cuentan para el agua.** Solo las 25 tomadas con el río subiendo o cerca del pico. Cuando el río baja queda agua atrapada en los bajos, y la foto muestra más agua que la que hay con ese nivel en una subida. Para el suelo seco cuentan las 40.

**Cómo se reconoce el suelo seco.** Suelo abierto según WorldCover (pasto, arbustos, cultivo, suelo desnudo), índice de agua menor que -0,10 y reflectancia en el infrarrojo de onda corta de 0,15 o más, a más de un píxel del agua vista. El agua apaga ese infrarrojo aunque tenga pasto encima. Entre casas y bajo árboles no se usa: se ven techos y copas.

**Prueba con las fotos.** Se saca una foto, se corrige con las demás y se compara con la que quedó afuera. Dentro de Asunción, mediana de las fotos:

| | Agua vista que el modelo moja | Suelo abierto seco que deja seco |
|---|---|---|
| Sin las fotos | 96 % | 54 % |
| Con las demás fotos | 94 % | 98 % |

- **En las fotos de esta crecida,** cada una dejada afuera:

  | Foto | Agua vista que moja | Suelo seco que deja seco | Sin las fotos dejaba seco |
  |---|---|---|---|
  | 13-12-2026 (6,63 m) | 99,4 % | 94 % | 29 % |
  | 16-12-2026 (7,30 m) | 99,5 % | 96 % | 25 % |
  | 18-12-2026 (7,70 m) | 99,1 % | 53 % | 20 % |

- **La del 18-12 mostró que el modelo marcaba agua de más con 7,70 m:** de 0,83 km² de suelo abierto visto seco, las otras fotos dejaban seco la mitad. Por eso entró a la corrección.
- **Falla más con el río muy bajo.** Entre 1,7 y 2,3 m moja de 0 a 47 % del agua nueva, que es poca: 0,03 a 0,30 km².
- **Y en el suelo seco de las fotos más altas.** Con 7,56 a 7,88 m deja seco 50 a 72 %: casi ninguna otra foto tiene tanto río. Por encima de 7,88 m no corrige ninguna foto.

Detalle por foto: `datos/validacion_fotos.csv`.

**Prueba con los informes de prensa.** Las fotos no usan los 62 informes de la prueba 1. Los lugares informados sí: por eso se saca un lugar, se ajusta con los demás y se mira si acierta en el que quedó afuera. Los 62 informes caen en 46 lugares distintos.

| | A una cuadra o menos | En el punto exacto |
|---|---|---|
| Base del visor, sin corregir | 57 de 62 | 39 de 62 |
| Solo con las fotos de satélite | 57 de 62 | 41 de 62 |
| Más los lugares informados, radio de 150 m | 58 de 62 | 44 de 62 |
| Radio de 250 m, el que usa el visor | 60 de 62 (96,8 %) | 46 de 62 |
| Radio de 400 m | 60 de 62 | 47 de 62 |

- **Pasa el criterio de 90 %.**
- **Los tres informes que mejoran** son dos de la avenida Stella Maris y el de Presidente Franco y Colón.
- **El radio se eligió con esta misma prueba.** Con 150 m mejora uno solo a una cuadra. Entre los que dan 60, se usó el más chico.
- **Los informes están agrupados** en Stella Maris, el centro y la costa. A más de 250 m de un informe solo corrigen las fotos de satélite.

Con todos los lugares adentro da 61 de 62 a una cuadra y 58 de 62 en el punto, que no es una prueba. Detalle por informe: `datos/validacion_ajuste.csv`.

### Prueba 5: 49 fotos de prensa ubicadas

Son fotos de notas periodísticas y de un archivo fotográfico que muestran un lugar concreto con agua (38) o seco (11): 5 de 1983, 5 de 2014, 9 de 2015-16, 6 de 2019 y 24 de esta crecida. Cada una tiene la frase de la nota que dice dónde es, coordenadas y la dirección de la imagen en el sitio del medio: `datos/fotos_prensa.csv`.

- **Se encontraron 54 y quedaron 49.** Se miró cada foto. Cinco salieron porque la foto no muestra lo que dice la fila o el lugar es dudoso; el motivo de cada una está en `validacion/fotos_prensa.py`.
- **No entran en ninguna corrección.** Sin corregir, el modelo coincide con 43 a una cuadra o menos y con 28 en el punto. Corregido, con 46 y con 40.
- **Ocho están a más de 250 m de todo informe,** donde el ajuste por lugares no llega. Ahí coincide con 5 a una cuadra y con 4 en el punto. Eran once: el 17-12-2026 entró la Comisaría 24 (PC40), al lado de una de ellas, y el 24-12-2026 la avenida Perón en Itá Enramada (PC46), al lado de otra, y el 30-12-2026 la escuela Elisa Alicia Lynch (PC60), que ya tenía una foto de 2016.
- **Las tres que fallan** son el sector inundado del vertedero Cateura (2014), la calle San Estanislao del Bañado Norte (2019) y las calles al pie del Cerro Lambaré, en Cerro Guy (esta crecida, con 4,75 m). Las dos primeras tienen 300 m de incertidumbre en el lugar. La de Cerro Guy acertaba hasta el 17-12-2026 por una mancha suelta a 31 m, sin camino al río; ahora el agua más cercana está a 471 m. [INFERENCIA] Esas calles pueden haberse anegado por lluvia, no por el río.

Detalle por foto: `datos/validacion_fotos_prensa.csv`.

## Con qué nivel empieza la inundación

La regla del visor arranca en 1,50 m para que se vea el río sin inundación. Lo que dicen las fuentes sobre el comienzo:

| Nivel | Qué pasa | Fuente |
|---|---|---|
| 4,50 m | Alerta amarilla de la Municipalidad | [Portal Municipal de Emergencia](https://emergencia.asuncion.gov.py/) |
| 4,50 a 5 m | "El desplazamiento de las familias empieza a partir de los 4.50, cinco metros" (jefe del Centro Municipal 1) | [Última Hora, 26-10-2026](https://www.ultimahora.com/asuncion-alista-5-albergues-para-familias-banadenses) |
| 4,53 m (03-12-2026) | 18 familias "totalmente bajo agua" en Virgen de Luján, Bañado Sur, "las que están muy cerca al cauce" | [Última Hora](https://www.ultimahora.com/el-nino-eleva-el-rio-paraguay-y-ya-inunda-a-pobladores-del-banado-sur) |
| 4,53 m (03-12-2026) | "La crecida del río Paraguay viene golpeando a los bañados Norte y Sur, al igual que al barrio Ricardo Brugada" | [ABC Color](https://www.abc.com.py/nacionales/2026/12/03/video-militares-se-suman-a-las-evacuaciones-en-ricardo-brugada-ante-crecida-del-rio/) |
| 4,75 m (04-12-2026) | La ANDE corta la luz en Ricardo Brugada (Chacarita) "debido a la inundación que afecta al sector" | [Hoy](https://www.hoy.com.py/nacionales/2026/12/04/cortan-la-energia-en-zona-inundada-de-la-costanera-para-evitar-accidentes) |
| 5,50 m | Alerta roja de la Municipalidad | [Portal Municipal de Emergencia](https://emergencia.asuncion.gov.py/) |
| 6,82 m (14-12-2026) | Familias desplazadas: 3.667 del Bañado Sur, 2.653 del Bañado Norte y 375 de la Chacarita | [Hoy, 15-12-2026](https://www.hoy.com.py/nacionales/2026/12/15/asuncion-rio-superaria-los-8-m-a-fin-de-mes-y-suman-35500-desplazados) |

- **Con 5,50 m la simulación marca agua en la parte baja de la Chacarita, detrás de la Costanera.** Coincide con esos informes: había agua del río ahí con 4,53 a 4,75 m.
- **El 02-12-2026, con 4,25 m,** la Municipalidad atribuía el agua en la Chacarita a las lluvias y no al río ([Hoy](https://www.hoy.com.py/nacionales/2026/12/02/evacuan-a-decenas-de-familias-en-la-chacarita-y-los-banados-tras-intensas-lluvias)).
- **Ninguna de esas notas nombra una calle,** así que no entraron como lugares de control. Cuánta agua marca de más la simulación entre las casas con 4,5 a 6 m no se pudo medir.

Otras frases sobre el comienzo, con lugar y fecha: `datos/informes_inicio_2026.csv`.

## Dónde falla el modelo sin ajustar y por cuánto

| Zona | Qué hace el modelo | Error de altura medido |
|---|---|---|
| Bajos abiertos: clubes, playa, Banco San Miguel | Acierta | Menos de 0,5 m |
| Av. Stella Maris | Se queda corto. La da por mojada con 7,5 m; se mojó con 6,82 m | 0,7 m de más en el medio; 2,1 m en el extremo de la Aduana |
| Centro, cerca del puerto (crecida de 1983) | Se queda corto, 40 a 185 m | 1,0 a 6,2 m de más |
| Costanera Norte y Sur | Las daba por inundadas con 3 a 5,5 m | 2,4 a 4,9 m de menos. Corregido al agregarlas a mano |
| Rellenos junto a la Costanera (refugio del ex Autocine) | Lo da por inundado con 3,8 m; estaba seco con 6,63 m | 2,8 m de menos. El ajuste lo corrige solo alrededor del refugio. De los rellenos de Asunción, el único dibujado es el predio del Gran Hospital |

Tres causas:

1. **FABDEM marca el terreno más alto de lo que es donde hay edificación densa junto al río.** Por eso sumarle el desfase de +0,79 m empeora el resultado entre las casas. En suelo abierto pasa lo contrario y el desfase mejora: por eso el visor lo aplica solo fuera de lo edificado.
2. **Le faltan las obras posteriores a 2010.** La Costanera se pudo agregar con las calles de la Municipalidad. Los rellenos a cota 64 no.
3. **Un píxel de 30 m mezcla calle, edificio y barranca.**

Sobre el desfase: las cotas locales quedan unos 0,79 m por encima de la referencia de los modelos globales. [INFERENCIA] Sale de un solo mojón, el RM #2 de DISERGEMIL ([informe CEMIT, Tabla 1](https://cemit.una.py/wp-content/uploads/2024/10/InformeCeroHidroAsuncion_Prueba.pdf)). Detalle en [anexos/elevacion-datos.md](anexos/elevacion-datos.md), sección 5.

## Qué se puede publicar

| Qué | ¿Se puede? | Con qué aviso |
|---|---|---|
| Niveles, pronósticos y récord, con su fuente | Sí | — |
| El simulador, para orientarse por zonas | Sí | Los tres avisos que ya trae la página |
| Las fotos de satélite de otras crecidas | Sí, son observaciones | "Entre casas y bajo árboles el satélite no ve el agua". Ya está en la página |
| Las fotos de prensa, mostradas desde el sitio de cada medio | Sí, con crédito y enlace. Los derechos son del medio: si pide sacarlas, se sacan | "El lugar puede estar corrido una o dos cuadras". Ya está en la página |
| Una frase como "con 8 m el agua llega a tal cuadra" | No | — |

## Cómo seguir la crecida

- **Todos los días, a mano:** la rutina está en [seguimiento/LEEME.md](seguimiento/LEEME.md) y desde Claude Code se corre con `/actualizar`. Trae el nivel, busca pasadas de satélite, lista las notas nuevas de 19 medios y organismos y dice con qué criterios un lugar entra al mapa. Cada nota vista queda en `seguimiento/revisadas.csv`, con su motivo.
- **Primera pasada, 16-12-2026:** 225 notas en cuatro días, 43 abiertas, una sumada (el viaducto del puente Héroes del Chaco, [ABC Color](https://www.abc.com.py/nacionales/2026/12/14/video-asi-afecto-la-crecida-del-rio-al-puente-heroes-del-chaco/)).
- **Para actualizar el último dato del río:** correr `validacion/agua_satelite.py` y después `visor/armar.py`. La regla toma el dato de la DMH.
- **Fotos de satélite nuevas:** Sentinel-2 pasa cada 2 o 3 días, pero entre el 18-11 y el 11-12-2026 las 12 pasadas salieron nubladas. Para sumar una, agregarla a `FECHAS` en `validacion/agua_satelite.py`; si además se quiere mostrar, a `FOTOS` en `visor/fotos.py`.
- **Fotos de prensa nuevas:** agregar la fila a un CSV de `datos/fotos_prensa/` y correr `validacion/fotos_prensa.py`.
- **Radar:** Sentinel-1C pasa cada 5 a 7 días. Las próximas pasadas serían el 19-12 y el 24-12-2026. [INFERENCIA] Sirve en campo abierto, no dentro de la ciudad.
- **Informes nuevos de prensa:** cada lugar con nombre y nivel que se suma a `datos/puntos_control.csv` mejora el ajuste alrededor.
- **Google Maps no sirve:** sus imágenes no son actuales y sus términos prohíben derivar datos de ellas.
- **No hay mapa oficial de emergencia.** Ni Copernicus EMS ni la Carta Internacional tienen una activación para Paraguay.

Fuentes y detalle: [anexos/plataformas-satelite.md](anexos/plataformas-satelite.md).

## Cómo conseguir el modelo de 1 m

No está publicado en ninguno de los 13 sitios revisados. Hay que pedirlo. Detalle, contactos y los dos textos listos: [anexos/obtener-mdt.md](anexos/obtener-mdt.md).

| Vía | Qué pide | Plazo |
|---|---|---|
| BID, [formulario web](https://www.iadb.org/es/quienes-somos/acceso-informacion-ati-request-form) | Correo y país. Sin cuenta | Respuesta en 30 días calendario como máximo |
| MOPC, [Portal de Información Pública](https://informacionpublica.paraguay.gov.py/) | Identidad Electrónica | 15 días hábiles (Ley 5282/14, art. 16) |

- El BID contrató el estudio (cooperación PR-T1243), así que debería tener los archivos.
- Hay un precedente: en 2022 el MOPC entregó los modelos de terreno del Bañado Sur en 11 días hábiles ([solicitud 53909](https://informacionpublica.paraguay.gov.py/#!/ciudadano/solicitud/53909)).
- Las solicitudes del portal quedan públicas, con el nombre de quien pide.

## Datos usados

| Dato | Fuente | Dónde quedó |
|---|---|---|
| Terreno de 30 m | FABDEM V1-2 y Copernicus GLO-30, tile S26 W058 | `datos/*.tif` |
| Agua vista y suelo seco en fotos, 42 fechas | Landsat 4, 5, 7, 8 y Sentinel-2, vía Planetary Computer | `datos/agua/` |
| Fotos con pocas nubes de las crecidas desde 2014, con el nivel de cada día (143 candidatas) | Planetary Computer y DMH | `datos/escenas_candidatas.csv` |
| Agua vista por radar, 5 fechas | Sentinel-1 RTC, vía Planetary Computer | `datos/agua/` |
| Nivel del río en cada fecha y últimos 120 días | DMH | `datos/niveles.csv`, `datos/niveles_diarios.csv` |
| 62 lugares mojados o secos | Prensa y Municipalidad | `datos/puntos_control.csv` |
| 49 fotos de prensa ubicadas (54 encontradas) | 9 medios y el archivo Imagoteca Paraguaya | `datos/fotos_prensa.csv`, `datos/fotos_prensa/` |
| 5 frases sobre el comienzo de esta crecida | ABC Color, Última Hora, Hoy | `datos/informes_inicio_2026.csv` |
| Barrios y calles | Municipalidad de Asunción, "Mapa en capas" | `datos/municipalidad/` |
| Cobertura del suelo de 10 m | ESA WorldCover 2021 | `datos/cobertura_worldcover_2021.tif` |
| Lectura con la que el modelo corregido moja cada píxel | `validacion/medir.py` | `datos/modelo_lectura.tif` |
| Relleno de Asunción que no se simula: el predio del Gran Hospital | Dibujado sobre la foto de Sentinel-2 del 18-12-2026 (Copernicus) | `datos/rellenos_asuncion.geojson` |
| Mariano Roque Alonso y Limpio: eje del río (OpenStreetMap), rellenos, informes de prensa y resultado de la prueba | Ver [su sección](#mariano-roque-alonso-y-limpio) | `datos/norte/` |
| San Bernardino y el valle del Salado: franja de la ruta (OpenStreetMap) y resultado de la prueba | Ver [su sección](#san-bernardino-y-la-ruta-que-viene-de-luque) | `datos/lago/` |
| San Antonio y Villeta: eje del río (OpenStreetMap), niveles de la regla de Villeta (DMH), informes de prensa y resultado de la prueba | Ver [su sección](#san-antonio-y-villeta) | `datos/sur/` |
| Las siete fotos de satélite en color, de todo el mapa | Sentinel-2 (ESA) y Landsat 4, 5 y 8 (USGS y NASA), vía Planetary Computer | `datos/fotos/` |

Los `.tif` y las carpetas `datos/agua/`, `datos/fotos/` y `datos/municipalidad/` no están en el repositorio, por su peso: los bajan y los arman los pasos de [Cómo repetir todo](#cómo-repetir-todo).

Más fuentes de elevación, licencias y enlaces: [anexos/elevacion-datos.md](anexos/elevacion-datos.md). No existe un LiDAR aéreo público de Asunción.

## Qué ya existe

- [Desastres Anunciados](https://desastresanunciados.org/zonas-inundables/) publica en 2D el terreno de Asunción más bajo que el río de hoy, calculado con el nivel de la DINAC y Copernicus GLO-30 ([método](https://desastresanunciados.org/metodologia.html)).
- El [Portal Municipal de Emergencia](https://emergencia.asuncion.gov.py/) publica refugios y la serie del río, sin mancha de agua.
- Copernicus GFM publica agua vista por radar, pero deja sin dato el 72 % de la zona, incluida la ciudad ([anexo de plataformas](anexos/plataformas-satelite.md)).
- Ningún estudio oficial publica sus capas ([anexo de estudios, tabla 1](anexos/estudios-inundacion.md)).

## El tuit

"Hay posibilidad que el agua suba hasta 9 metros, eso implica que las aguas podrían llegar desde Sajonia hasta Colón" ([tuit](https://x.com/tavogabriel/status/2132862104604651983)).

- **Los 9 m no son el pronóstico oficial.** La DMH da 7,72 m ±0,20 para el 28-12 y la Municipalidad habla de 8,20 m a fin de mes. El meteorólogo Julián Báez Benítez consideró posible superar los 9,01 m si siguen las lluvias ([RDN](https://www.rdn.com.py/2026/12/15/la-crecida-del-rio-paraguay-y-la-inundacion-de-1983)).
- **En 1983, con 9,01 m,** el agua llegó a Colón y El Paraguayo Independiente, a la plazoleta frente al puerto y a la cancha del Club Deportivo Sajonia. La imagen satelital del 04-06-1983 muestra agua en la Aduana y pegada a esas esquinas de Colón.
- **Ni las crónicas ni el satélite muestran inundado todo lo que hay entre Sajonia y Colón.** Se moja el borde contra el río en cada punta.

## Plan

1. Probar el simulador en un teléfono real.
2. Publicarlo en Cloudflare Workers y mirar qué contesta: los pasos están al final de [anexos/carga.md](anexos/carga.md). Las otras dos opciones para que cargue más rápido quedan para cuando haya tráfico.
3. Pedir el modelo de 1 m al BID y al MOPC. 20 minutos con los textos del anexo.
4. Sumar lugares con calle y nivel en los Bañados y la Chacarita con 4,5 a 6 m de río, para medir cuánto moja de más el modelo entre las casas. La Municipalidad publica 95 refugios con coordenadas en `https://emergencia.asuncion.gov.py/api/refugios`.
5. Reemplazar FABDEM por el modelo de 1 m cuando llegue y repetir la validación.

## No verificado

- Cuánto moja de más el modelo entre las casas de los Bañados y la Chacarita. Las fotos de satélite solo corrigen el suelo abierto.
- El modelo corregido lejos de los 26 lugares informados, salvo en suelo abierto.
- Mariano Roque Alonso y Limpio entre las casas, y sobre todo en Costa Azul: hay cuatro informes de prensa en dos lugares.
- San Bernardino y Areguá entre las casas: no hay informes de prensa con calle.
- San Antonio y Villeta entre las casas: hay siete informes de prensa en seis lugares, todos pegados al río y todos con agua.
- Si el desfase de +0,79 m vale bajo los árboles. Se midió en suelo abierto y se aplicó a todo lo que no es edificado. [INFERENCIA]
- La simulación por debajo de 4,5 m: entre 1,7 y 2,3 m acertó menos de la mitad del agua nueva de las fotos que no usó.
- La simulación por encima de 9,01 m: nunca pasó. Tampoco se sabe qué pasa si el agua supera la Costanera.
- El permiso de los medios para mostrar sus fotos. El visor las enlaza desde el sitio de cada medio, con crédito; nadie lo autorizó por escrito.
- El lugar exacto de cada foto de prensa. Sale del texto de la nota, con 50 a 300 m de incertidumbre; ninguna se ubicó reconociendo la imagen.
- De las cinco fotos de 1983 solo se sabe que son de mayo de ese año: llevan la fecha del pico.
- Las reglas para reconocer suelo seco (índice e infrarrojo) no se comprobaron en el terreno.
- Si la Costanera, donde arranca en Colón, protege hoy los lugares del centro que se mojaron en 1983. El ajuste los da por mojados con 9 m, salvo la esquina de Colón y El Paraguayo Independiente, que cae sobre la Costanera.
- Qué obras de la costa son posteriores a cada foto de 2014 a 2019. El visor solo avisa que las hubo.
- Las condiciones de uso de OpenFreeMap y Mapterhorn para un sitio con mucho tráfico.
- El visor en Firefox y en un teléfono o una tableta de verdad. Se probó en Chromium, en Safari de escritorio, en Safari de iOS dentro del simulador de Xcode y en Chrome dentro del emulador de Android, donde el mapa no se ve. El arranque en 2D y el cartel de carga, solo en Chromium y en el simulador de iOS. Las pantallas acostadas se probaron solo en Chromium. El detalle está en "Visor", párrafo "Probado".
- Cuánto tarda en repintar un teléfono de gama baja y cuánto le cuesta el 3D. Lo que hay es una medición en Chromium de computadora, con la red y el procesador frenados: "Visor", párrafo "Por qué en teléfono arranca en 2D".
- Por qué una vez, en el simulador de iOS, la página no terminó de cargar. No se repitió en 24 recargas.
- Cuánto tarda en cargar en un teléfono de verdad. Los tiempos son de Chromium en una computadora, con la red y el procesador frenados.
- Qué contesta Cloudflare Workers una vez publicado. Se probó en la computadora con `wrangler dev`, que imita a Cloudflare pero no es el servicio.
- El informe de uso (`seguimiento/uso.py`) contra datos de verdad. Se probó con respuestas inventadas; las consultas no se corrieron nunca contra Cloudflare. En la computadora, `wrangler dev` acepta lo que se escribe en Analytics Engine pero no lo guarda. Que GitHub Pages le cambia la fecha a todos los archivos en cada publicación sale de las cabeceras de dos sitios alojados ahí, no de haber publicado. [INFERENCIA]
- La pestaña que quedó abierta y se carga sola de nuevo, fuera de Chromium.
- Las fechas de las próximas pasadas de Sentinel-1: salen del ciclo de 12 días, no del plan de la ESA.
- La pendiente del río entre la bahía y el Bañado Sur. El modelo usa un nivel plano.
- El desfase de 0,79 m entre cotas locales y los modelos globales: sale de un solo mojón.
- Las nueve filas de 1983 llevan la fecha del pico; ninguna fuente dice qué día se vio el agua en cada lugar. Son crónicas y recuerdos, no mediciones.
- Cinco de los 13 lugares secos son inferidos: cuatro son refugios con gente alojada y uno sale por contraste con un club vecino.
- La imagen de 1983 tiene píxeles de 60 m y un corrimiento de 10 a 38 m hacia el este.
- Si el BID o el MOPC conservan los archivos del modelo de 1 m y si los entregan.
- Cada anexo trae su propia lista de pendientes.

## Cómo repetir todo

```
mkdir -p datos/municipalidad
curl -o datos/municipalidad/MAPA-EN-CAPAS.zip https://www.asuncion.gov.py/wp-content/uploads/2026/02/MAPA-EN-CAPAS.zip
uv run validacion/bajar_dem.py
uv run validacion/bajar_cobertura.py
uv run validacion/agua_satelite.py
uv run validacion/fotos_prensa.py
uv run validacion/medir.py
uv run validacion/simular_norte.py
uv run validacion/simular_sur.py
uv run validacion/simular_lago.py
uv run visor/bajar_fotos.py
uv run visor/armar.py
```

`simular_norte.py`, `simular_sur.py` y `simular_lago.py` son los modelos de las ciudades vecinas: se corren una sola vez, después de los dos primeros. El resto, desde `agua_satelite.py`, es lo que hay que repetir al sumar una fecha, un informe o una foto. `validacion/buscar_escenas.py` lista las fotos de satélite con pocas nubes y el nivel de cada día; con esa lista se eligieron las fechas. `validacion/sesgo.py` mide el desfase del modelo contra las fotos. `validacion/hoja_de_fotos.py` arma una hoja con las fotos de prensa de un CSV, para mirarlas antes de aceptarlas. `datos/puntos_control.csv` se armó a mano; el método está en [anexos/puntos-control.md](anexos/puntos-control.md). Las filas de `datos/fotos_prensa/` las buscaron tres agentes con reglas fijas (frase textual que diga el lugar, imagen que responda, coordenadas de OpenStreetMap) y después se miró cada foto.

## Anexos

- [anexos/plataformas-satelite.md](anexos/plataformas-satelite.md): qué satélites y servicios tienen imágenes de esta crecida, y cuánto ve el radar.
- [anexos/obtener-mdt.md](anexos/obtener-mdt.md): cómo pedir el modelo de 1 m, plazos, contactos y textos listos.
- [anexos/puntos-control.md](anexos/puntos-control.md): los 40 lugares, con cita y fuente.
- [anexos/elevacion-datos.md](anexos/elevacion-datos.md): 10 modelos globales, 15 fuentes locales, referencia de altura de Paraguay.
- [anexos/estudios-inundacion.md](anexos/estudios-inundacion.md): 10 estudios, cotas de las defensas, crecidas con calles nombradas.
- [anexos/visualizacion-3d.md](anexos/visualizacion-3d.md): datos de edificios, 5 librerías, visores con slider. Es anterior al visor, que usa MapLibre.
- [anexos/carga.md](anexos/carga.md): cuánto tarda y cuánto baja el visor en un teléfono, cuatro opciones para acelerarlo con sus mediciones, y qué cambia según el alojamiento.
