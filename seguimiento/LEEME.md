# Rutina diaria: poner el visor al día

Se corre una vez por día, a mano (no está programada), después de las 10:30: la DMH publica el nivel a la mañana (el 16-12-2026, el boletín salió a las 09:10 y la nota de su sitio a las 10:03). Tarda entre 15 y 30 minutos, casi todo en leer notas.

Desde Claude Code alcanza con escribir `/actualizar`. A mano, son estos seis pasos.

## Los seis pasos

1. **Nivel del río.** `uv run validacion/agua_satelite.py`. Trae la lectura del día y anota la hora de la consulta en `datos/niveles_consulta.txt`: es la hora que el visor muestra al lado de "Hoy". Si la última fila de `datos/niveles_diarios.csv` no es de hoy, la DMH todavía no publicó: probar más tarde.
2. **Fotos de satélite.** `uv run seguimiento/pasadas.py`. Si hay una pasada nueva de Sentinel-2 o Landsat con pocas nubes, ver "Si hay foto satelital nueva".
3. **Titulares.** `uv run seguimiento/titulares.py`. Lista las notas de los últimos 2 días que nombran el río o un barrio de la costa y que todavía no se revisaron.
4. **Leer y decidir.** Abrir las notas que por el título pueden nombrar un lugar de Asunción. Lo que entra y lo que no está en "Criterios". Cada nota vista se anota en `seguimiento/revisadas.csv`, entre o no.
5. **Armar y comprobar.** Ver "Después de sumar algo". Si no se sumó nada, alcanza con `uv run visor/armar.py`, que pone el nivel de hoy.
6. **Publicar,** con el visto bueno de quien mantiene el sitio: `npx wrangler deploy` (1 minuto). Sin este paso el sitio sigue con el dato anterior: a las 00:00 de Paraguay "Hoy" pasa a "Ayer", y al día siguiente, a "Dato del" y la fecha.

## Criterios: qué entra al mapa

Entra un lugar solo si se cumplen los cuatro:

1. **La fuente es un medio o un organismo,** con fecha y dirección web. Las redes sociales sirven como pista para buscar la nota; no se citan ni se enlazan.
2. **La nota dice que el agua del río llegó (o no llegó) a un lugar con nombre:** una esquina, un tramo de avenida, un club, un edificio, un puente. No sirven "los bañados", "zonas ribereñas", el agua de lluvia ni las cifras de familias.
3. **El lugar se puede ubicar en OpenStreetMap a 300 m o menos.**
4. **Agrega algo.** Vale una zona sin pines, un hito (la primera vez que el agua llega a una avenida o un edificio conocido) o un lugar seco pegado al agua. No vale repetir un lugar que ya está con un nivel parecido.

Además:

- **Pocos pines.** Como mucho tres lugares nuevos por día. Si hay más, van los que cubren zonas sin pines.
- **La cita es textual** y se copia de la nota abierta, no del buscador ni de memoria.
- **La foto se mira antes de aceptarla.** Tiene que mostrar ese lugar con agua, y hay que saber de qué día es. `uv run validacion/hoja_de_fotos.py` arma una hoja con todas.
- **Las fotos no se copian al proyecto.** Va la dirección de la imagen en el sitio del medio, con su crédito.
- **Lo que se deduce se marca** `[INFERENCIA]` en la columna `evidencia` o `cita`.

## Dónde se anota cada cosa

| Qué | Dónde | Columnas que importan |
|---|---|---|
| Informe escrito (el agua llegó o no llegó) | `datos/puntos_control.csv`, con el número `PC` que sigue | `lugar`, `lat`, `lon`, `fecha`, `nivel_m` (la lectura de la DMH de ese día), `estado` (`mojado` o `seco`), `incertidumbre_m`, `cita`, `fuente_url` |
| Foto de prensa | `datos/fotos_prensa/2026.csv`, con el número `F26` que sigue | Las mismas, más `imagen_url`, `pie`, `credito`, `medio`, `nota_url` y `evidencia` |
| Toda nota vista | `seguimiento/revisadas.csv` | `decision`: `agregada`, `descartada`, `leída` (cifras, sin lugar) o `por el título`; y el `motivo` |

- **Ubicación:** una esquina es el nodo que comparten las dos calles; un lugar, el centro de su polígono; un tramo, su punto medio.
- **`incertidumbre_m`:** 30 a 50 para una esquina, 60 a 200 para un club o un edificio, 250 a 300 para un tramo.
- Un informe corrige la simulación alrededor. Una foto no: sirve para mostrar y para comprobar.

## Cuánta gente lo usa

`uv run seguimiento/uso.py` (unos segundos): visitas por día, qué partes del visor usó la gente y cuánto tardó en verse el agua, de lo que guardó el contador de uso. Necesita el número de cuenta de Cloudflare y un token de solo lectura: cómo conseguirlos está al principio del script. Las visitas, de dónde llegan y con qué aparato están en el panel de Cloudflare, en Web Analytics.

## Después de sumar algo

1. `uv run validacion/fotos_prensa.py`, si se tocó una foto. Comprueba que cada imagen siga en el sitio del medio.
2. `uv run validacion/medir.py` (1 minuto). Rehace las pruebas y el modelo corregido.
3. `uv run visor/armar.py` (12 segundos).
4. `pruebas/correr.sh hoy.py` y `pruebas/correr.sh regresion.py`, con la página servida en el puerto 8765.
5. Si cambiaron las cifras de acierto (las imprime `medir.py`), actualizar las del README. La página las lee sola de `capas.json`.

## Si hay foto satelital nueva

1. Sumar su fecha a `FECHAS` en `validacion/agua_satelite.py` y correrlo.
2. Mirar la vista rápida en `datos/agua/vista/`: la ciudad y la costa tienen que verse sin nubes.
3. Si sirve, reemplazar la fecha de la última foto en `FOTOS` de `visor/fotos.py` y correr `uv run visor/bajar_fotos.py`.
4. Seguir con "Después de sumar algo". Si la foto es del mismo día que el último dato, el visor la muestra dentro de "Hoy".

## Lo que el recolector no ve

- **No responden** desde esta conexión (16-12-2026): la agencia IP (`ip.gov.py`) y la SEN (`sen.gov.py`). Mirarlas a mano si hace falta una cifra oficial.
- **A veces no responden:** Crónica, Hoy y el MOPC. El script avisa al final cuáles quedaron sin leer.
- **Videos y audios** sin texto: el título puede nombrar un lugar que la nota no describe.
- **Pronósticos.** La marca "Proyección municipal" está en `REFERENCIAS`, en `visor/armar.py`. Se cambia solo si la Municipalidad publica un número nuevo, con su enlace. El pronóstico de la DMH se sacó el 17-12-2026 porque no aportaba; no se vuelve a sumar sin que lo pida el usuario.

## Qué se encontró el 16-12-2026 (primera pasada)

- 225 notas en cuatro días, de 14 medios. Se abrieron 43.
- Entró una: el viaducto del puente Héroes del Chaco (ABC Color, foto de dron fechada el 14-12).
- Las otras 42, con su motivo, están en `revisadas.csv`. Lo más repetido: nombran un barrio entero y no un lugar.
- Pistas de redes que no se pudieron confirmar en un portal: "Cateura bajo agua" (video de dron de Radio 780 AM) y Chaco'i inundado (video aéreo).
