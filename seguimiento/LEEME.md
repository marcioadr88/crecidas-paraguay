# Rutina diaria: poner el visor al día

Se corre una vez por día, a mano (no está programada), después de las 10:30: la DMH publica el nivel a la mañana (el 16-12-2026, el boletín salió a las 09:10 y la nota de su sitio a las 10:03). Tarda entre 15 y 30 minutos, casi todo en leer notas.

Desde Claude Code alcanza con escribir `/actualizar`. A mano, son estos siete pasos. **Valen para todas las ciudades:** la lista está en `seguimiento/ciudades.py`.

## Los siete pasos

1. **Nivel del río.** `uv run seguimiento/ciudades.py`. Trae el nivel de hoy de cada ciudad y arma sus páginas. Al final dice de qué día es el dato de cada una y a qué hora se consultó, que es la hora que el visor muestra al lado de "Hoy". Si alguna no es de hoy, la DMH todavía no publicó: probar más tarde.
2. **Fotos de satélite.** `uv run seguimiento/pasadas.py`. Lista las pasadas de cada ciudad. Si hay una nueva de Sentinel-2 o Landsat con pocas nubes, ver "Si hay foto satelital nueva".
3. **Titulares.** `uv run seguimiento/titulares.py`. Lista, por ciudad, las notas de los últimos 2 días que nombran el río o un barrio de la costa y que todavía no se revisaron.
4. **Leer y decidir.** Abrir las notas que por el título pueden nombrar un lugar de esa ciudad. Lo que entra y lo que no está en "Criterios". Cada nota vista se anota en el `revisadas.csv` de la ciudad, entre o no.
5. **Ayuda.** El paso 1 ya trajo lo del portal municipal y dice qué albergues son nuevos y cuáles ya no están. De los titulares, leer los de "Ayuda" y sumar los lugares que sirvan: ver "Lugares de ayuda".
6. **Armar y comprobar.** Ver "Después de sumar algo". Si no se sumó nada, ya está armado desde el paso 1.
7. **Publicar,** con el visto bueno de quien mantiene el sitio: `npx wrangler deploy` (1 minuto). Antes de subir arma de nuevo todas las ciudades, así que publica siempre los últimos cambios de la página y de los datos. Si una ciudad no se puede armar, no publica nada y dice cuál. Sin este paso el sitio sigue con el dato anterior: a las 00:00 de Paraguay "Hoy" pasa a "Ayer", y al día siguiente, a "Dato del" y la fecha.

## Las ciudades

- **Asunción** (`/`) sale de `visor/index.html` y `visor/armar.py`. Lo que sigue en este archivo es de Asunción, salvo donde se aclara.
- **Las demás** usan la misma página, con sus textos y sus datos, cada una en su carpeta de `visor/`. Un cambio en `visor/index.html` les llega solo. Esas carpetas no se editan a mano.
- **Mariano Roque Alonso, Limpio, San Bernardino, San Antonio y Villeta van en el mapa de Asunción,** no aparte. Sus notas salen en el informe de Asunción y sus lugares van en `datos/norte/lugares.json`, `datos/lago/lugares.json` y `datos/sur/lugares.json`, siempre con el nivel de la regla de Asunción de ese día. Después, `uv run visor/armar.py`. El nivel de la regla de Villeta lo trae el mismo paso que el de Asunción.
- **Para sumar una:** su entrada en `CIUDADES` (`seguimiento/ciudades.py`), que dice con qué se arma, su recuadro y sus palabras para los titulares. La lista del título (`#ciudades`) sale de ahí.
- **Para esconder una:** `"oculta": True` en esa entrada. Se sigue armando con el nivel de cada día, pero en `prototipos/ocultas/`, que no se publica. Para mostrarla: sacar esa línea y `npx wrangler deploy`.
- **Para comprobarlas todas:** `pruebas/correr.sh ciudades.py http://127.0.0.1:8787/`, con `npx wrangler dev --ip 127.0.0.1 --port 8787` corriendo.

## Criterios: qué entra al mapa

Entra un lugar solo si se cumplen los cuatro:

1. **La fuente es un medio o un organismo,** con fecha y dirección web. Las redes sociales sirven como pista para buscar la nota; no se citan ni se enlazan.
2. **La nota dice que el agua del río llegó (o no llegó) a un lugar con nombre:** una esquina, un tramo de avenida, un club, un edificio, un puente. No sirven "los bañados", "zonas ribereñas", el agua de lluvia ni las cifras de familias.
3. **El lugar se puede ubicar en OpenStreetMap a 300 m o menos.**
4. **Agrega algo.** Vale una zona sin pines, un hito (la primera vez que el agua llega a una avenida o un edificio conocido) o un lugar seco pegado al agua. No vale repetir un lugar que ya está con un nivel parecido.

Además:

- **Pocos pines.** Como mucho tres lugares nuevos por día. Si hay más, van los que cubren zonas sin pines.
- **Qué lugar vale más en Asunción,** de más a menos. Se midió el 22-12-2026: cambiar el cálculo ya no mejora el modelo, y cada informe nuevo sí. La mitad de lo inundable no tiene ninguno cerca.
  1. Un lugar **seco** entre casas, con el río alto. Hay pocos, y son los que dicen dónde para el agua.
  2. **Hasta dónde llega** el agua en una calle (la esquina o el número), no solo "está cortada".
  3. Cualquier lugar de San Cayetano, Botánico, Tacumbú, Jukyty o Tablada Nueva: son los barrios con más casas en zona inundable y sin ningún informe cerca.
  4. Un lugar con el río en menos de 6,50 m: hay solo dos.
- **En Concepción, primero Fátima:** cualquier informe con calle, con agua o seco. No hay ninguno, y es lo único que falta para saber si ahí la simulación marca agua de más (`contexto/mejorar-modelo.md`, "Concepción").
- **Los videos y posteos de cuentas oficiales** (la Municipalidad, Tránsito, la SEN) sirven si muestran un lugar que se puede ubicar y tienen fecha. Como toda red social, son la pista: entra lo que además esté en la página del organismo o en un medio.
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

## Lugares de ayuda

Son los pines de <https://crecidasparaguay.app/ayuda>: dónde donar, dónde retirar comida, albergues y salud. Vienen de tres lados:

| De dónde | Cómo entra |
|---|---|
| Portal Municipal de Emergencia (Asunción) | Solo, en el paso 1 (`seguimiento/ayuda.py`). No se edita a mano |
| La prensa y los organismos, de cualquier ciudad | A mano, una fila en `datos/ayuda/lugares.csv` |
| La gente, desde la página | Solo y al instante, sin que nadie lo apruebe |

**Qué entra de la prensa:** un lugar con nombre que se pueda ubicar a 300 m o menos, que reciba donaciones, dé comida o aloje gente, con la nota de un medio o un organismo. Acá no hay tope de tres por día.

- `tipos`: `donar`, `comida`, `albergue`, `salud` u `otro`. Si es varias cosas, separadas por un espacio: `comida donar`. `fecha` es la de la nota. `hasta`, el último día que funciona, si lo dice: después desaparece solo.
- `horario` y `telefono` van solo si los dice la nota. Sin horario, la página dice que no se sabe.
- No van cuentas bancarias, alias ni centros de campañas partidarias.
- Antes de sumar, revisar que los de antes sigan: una olla popular puede durar una semana. Si una nota dice que cerró, se borra la fila.
- Cada nota vista se anota en `datos/ayuda/revisadas.csv`.

**Lo que suma la gente:** `uv run seguimiento/ayuda.py --gente` lo lista con su número. Si hay uno falso, `--sacar <número>` lo saca de la página, y `--volver <número>` lo devuelve. No vencen: salen solo a mano. La ficha dice "Lo informó una persona", sin poner en duda el aporte. **Cuántos sumó la gente:** `uv run seguimiento/ayuda.py --numeros`. **Cuánta gente usa Ayuda:** en el panel de Cloudflare, ver [panel.md](panel.md).

**Si el portal cambia** y `ayuda.py` falla, queda lo del día anterior. A los 3 días la página deja de mostrar los albergues.

## Cuánta gente lo usa

`uv run seguimiento/uso.py` (unos segundos): visitas por día, qué partes del visor usó la gente y cuánto tardó en verse el agua, de lo que guardó el contador de uso. Necesita el número de cuenta de Cloudflare y un token de solo lectura: cómo conseguirlos está al principio del script. Las visitas, de dónde llegan y con qué aparato están en el panel de Cloudflare, en Web Analytics.

## Después de sumar algo

1. `uv run validacion/fotos_prensa.py`, si se tocó una foto. Comprueba que cada imagen siga en el sitio del medio.
2. `uv run validacion/medir.py` (1 minuto). Rehace las pruebas y el modelo corregido.
3. `uv run visor/armar.py` (12 segundos).
4. `pruebas/correr.sh hoy.py` y `pruebas/correr.sh regresion.py`, con la página servida en el puerto 8765.
5. Si cambiaron las cifras de acierto (las imprime `medir.py`), actualizar las del README. La página las lee sola de `capas.json`.
6. Si lo sumado es relevante para quien usa la página (una foto satelital nueva, varios lugares, algo que cambia lo que se ve), una línea en "Novedades" (`#novedades` en `visor/index.html`), bajo la fecha del día y sin hora. Un pin suelto o el nivel del día no van. Con una fecha nueva, quien ya entró antes ve un punto rojo en el enlace.

## Si hay foto satelital nueva

1. Sumar su fecha a `FECHAS` en `validacion/agua_satelite.py` y correrlo.
2. Mirar la vista rápida en `datos/agua/vista/`: la ciudad y la costa tienen que verse sin nubes.
3. Si sirve, reemplazar la fecha de la última foto en `FOTOS` de `visor/fotos.py` y correr `uv run visor/bajar_fotos.py`.
4. Seguir con "Después de sumar algo". Si la foto es del mismo día que el último dato, el visor la muestra dentro de "Hoy".

## Si el río pasa el récord

Vale para todas las ciudades. El récord de antes de esta crecida está en `RECORD` (`visor/armar.py`) o en el `armar_visor.py` de la ciudad, y no se toca.

1. **La página se acomoda sola** cuando el dato de la DMH lo supera (`record_de()`): la raya "récord" de la regla pasa al día más alto, "Cómo se calcula" dice que por encima de ese nivel nunca se registró, y el gráfico de la subida deja la raya del récord anterior.
2. **Vale el dato de la DMH,** que es uno por día. Una lectura de la ANNP a otra hora puede pasar el récord un día antes: no se carga en `datos/niveles_diarios.csv`.
3. **A mano, el día en que pasa:** las líneas del README que dicen "récord" o "nunca se registró", una línea en "Novedades" y las capturas.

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
