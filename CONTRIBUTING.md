# Cómo colaborar

El simulador muestra hasta dónde llegaría el río Paraguay en Asunción con cada nivel del hidrómetro del Puerto. Mejora con cada lugar donde se vio agua, y puede hacerse para otras ciudades.

Hay tres formas de ayudar:

1. **Avisar de un lugar con agua.** No hace falta programar.
2. **Cargar el lugar vos mismo,** con un cambio en el repositorio.
3. **Hacer el simulador de otra ciudad.**

Para avisar de un lugar o proponer una ciudad sin cuenta, están los formularios de Google de la página: [avisar de un lugar](https://forms.gle/edvD6J69rE9WjJDM8) y [proponer otra ciudad](https://forms.gle/AEhRvMN3qkUspbpE6). Lo demás se hace en GitHub, con una cuenta gratis.

## 1. Avisar de un lugar con agua

Abrí un aviso con el formulario [Sumar un lugar con agua](https://github.com/marcioadr88/crecidas-paraguay/issues/new?template=lugar.yml). Lleva 2 minutos.

Un lugar entra al mapa si cumple las cuatro cosas:

1. **Lo dice un medio o un organismo,** en una nota con fecha y enlace. Una publicación de redes sociales sirve para buscar la nota, pero no como fuente.
2. **La nota nombra el lugar y dice que el agua del río llegó, o que no llegó.** Sirve una esquina, un tramo de avenida, un club, un edificio o un puente. No sirven "los bañados" ni "las zonas ribereñas", ni el agua de lluvia.
3. **El lugar se puede ubicar en el mapa a 300 metros o menos.**
4. **Agrega algo:** una zona sin puntos, la primera vez que el agua llega a un lugar conocido, o un lugar que sigue seco pegado al agua.

Para no llenar el mapa de puntos entran como mucho tres lugares nuevos por día. Si hay más, van los de zonas sin puntos.

## 2. Cargar el lugar vos mismo

Si sabés usar Git, podés cargarlo y proponer el cambio.

1. Hacé una copia del repositorio en tu cuenta (*fork*) y bajala.
2. Agregá una fila al archivo que corresponda:

   | Qué tenés | Archivo | Número de la fila |
   |---|---|---|
   | Una nota que dice que el agua llegó (o no) | `datos/puntos_control.csv` | `PC` y el que sigue |
   | Una foto de un medio con el lugar con agua | `datos/fotos_prensa/2026.csv` | `F26-` y el que sigue |

3. Completá las columnas:
   - `lugar`, `lat` y `lon`. Una esquina es el punto donde se cruzan las dos calles en [OpenStreetMap](https://www.openstreetmap.org); un edificio o un club, su centro; un tramo, su punto medio.
   - `fecha` y `nivel_m`: el nivel que publicó la [DMH](https://www.meteorologia.gov.py/nivel-rio/vermas_convencional.php?code=2000086218) ese día.
   - `estado`: `mojado` o `seco`.
   - `incertidumbre_m`: de 30 a 50 para una esquina, de 60 a 200 para un club o un edificio, de 250 a 300 para un tramo.
   - `cita`: la frase de la nota que nombra el lugar, copiada tal cual. Lo que deduzcas, marcalo `[INFERENCIA]`.
   - En una foto, además: `imagen_url` (la dirección de la imagen en el sitio del medio), `pie`, `credito`, `medio`, `nota_url` y `evidencia`. **No subas la foto al repositorio:** la página la muestra desde el sitio del medio.
4. Proponé el cambio (*pull request*) contando de dónde salió el dato.

Con eso alcanza: quien mantiene el proyecto rehace la simulación. Si querés rehacerla vos, necesitás los datos crudos (131 MB), que no están en el repositorio. Los pasos están en el README, en "Cómo repetir todo"; después de sumar un lugar son estos:

```
uv run validacion/fotos_prensa.py   # si sumaste una foto: comprueba que siga en el sitio del medio
uv run validacion/medir.py          # rehace las pruebas y el modelo corregido (1 minuto)
uv run visor/armar.py               # rehace los datos de la página (12 segundos)
```

Un informe escrito corrige la simulación alrededor del lugar. Una foto no la cambia: se muestra y sirve para comprobar.

## 3. Otra ciudad

La guía paso a paso está en [docs/otra-ciudad.md](docs/otra-ciudad.md): qué datos hacen falta, qué se corre, qué hay que cambiar y cómo se comprueba antes de publicar.

Si querés proponer una ciudad, abrí el formulario [Proponer otra ciudad](https://github.com/marcioadr88/crecidas-paraguay/issues/new?template=ciudad.yml). Hoy el código y la página sirven para una ciudad por vez.

## Cambios en la página o en el código

- **La página es un solo archivo,** `visor/index.html`, sin paso de compilación. Los datos que lee los arma `visor/armar.py`: no se editan a mano.
- **Nombres en español, comentarios que dicen el porqué** y sin bibliotecas nuevas.
- **Los tres avisos de precisión se quedan:** el del principio, la línea fija del tablero y la hoja "Cómo se calcula".
- **Nunca decir "esta casa se inunda".** El borde liso del agua sale de interpolar píxeles de 30 metros.
- **Las pruebas** están en [pruebas/LEEME.md](pruebas/LEEME.md). Corré las de Chromium antes de proponer un cambio en la página.

## Para todo lo que se sume

- Cada dato lleva su fuente con enlace. Lo que no se pudo comprobar se dice.
- Las fotos y las notas de prensa son de cada medio: se enlazan, no se copian.
- Lo que sumes se publica con la licencia del proyecto: MIT el código y CC BY-NC-SA 4.0 los datos. Ver [LICENCIA-DE-LOS-DATOS.md](LICENCIA-DE-LOS-DATOS.md).
