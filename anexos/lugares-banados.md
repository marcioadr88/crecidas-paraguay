# Lugares en los bañados y la Chacarita con el río entre 4,5 y 6 m

Investigación del 17-12-2026 para sumar puntos de control en el tramo 4,5–6 m, donde hoy no hay informes de prensa para corregir la simulación entre las casas (ver README, "Prueba 4" y "Prueba con los informes de prensa").

**Resultado corto: no se llegó a 15 lugares.** Se hicieron más de 30 búsquedas y se leyeron 9 notas completas (con `curl`/WebFetch), pero la cobertura de prensa de los bañados casi nunca nombra una calle o esquina concreta: dice "el bañado", "la zona", "los pasillos" o un barrio entero, que el criterio del proyecto no acepta (`seguimiento/LEEME.md`: "no sirven 'los bañados', 'zonas ribereñas'"). Además, en esta sesión varias páginas de Última Hora traen una fecha de publicación que no coincide con el contenido de la nota (el pie dice 2026 pero el texto describe una crecida de 2015, 2018 o 2023); se usó la fecha que dice el cuerpo de la nota, no la de la URL ni la del buscador, y se descartó lo que quedó ambiguo.

Entraron **2 lugares, los dos mojados.** No se encontró ningún lugar seco con calle y nivel en el rango pedido: las notas sobre "todavía no llegó" casi siempre hablan de una calle sin nombrar ("una calle sin agua", sin decir cuál) o de un barrio entero.

## Tabla

| lugar | lat | lon | fecha | nivel_m | estado | incertidumbre_m | cita | fuente_url |
|---|---|---|---|---|---|---|---|---|
| Pescaderías y comedores de Remanso (Mariano Roque Alonso) | -25.1950932 | -57.5492920 | 2023-03-15 | 4.73 | mojado | 300 | "La zona de pescaderías y comedores de Remanso ya están totalmente bajo agua" | https://www.lanacion.com.py/pais/2023/03/15/inundacion-en-remanso-vendedoras-se-trasladan-a-zonas-altas-para-seguir-atendiendo/ |
| Alrededores del Club Deportivo Sajonia (junto al Bañado Tacumbú) | -25.2954424 | -57.6693083 | 2015-12-13 | 6.78 | mojado | 200 | "las aguas ya llegaron en los alrededores del Club Sajonia" | https://www.ultimahora.com/la-inundacion-ya-llega-las-calles-del-barrio-sajonia-n951960 |

CSV (mismo encabezado que `datos/puntos_control.csv`, sin `id`):

```csv
lugar,lat,lon,fecha,nivel_m,estado,incertidumbre_m,cita,fuente_url
"Pescaderías y comedores de Remanso (Mariano Roque Alonso)",-25.1950932,-57.5492920,2023-03-15,4.73,mojado,300,"La zona de pescaderías y comedores de Remanso ya están totalmente bajo agua",https://www.lanacion.com.py/pais/2023/03/15/inundacion-en-remanso-vendedoras-se-trasladan-a-zonas-altas-para-seguir-atendiendo/
"Alrededores del Club Deportivo Sajonia (junto al Bañado Tacumbú)",-25.2954424,-57.6693083,2015-12-13,6.78,mojado,200,"las aguas ya llegaron en los alrededores del Club Sajonia",https://www.ultimahora.com/la-inundacion-ya-llega-las-calles-del-barrio-sajonia-n951960
```

### Por qué cada uno, y sus dudas

- **Remanso.** La Nación, nota completa leída dos veces (14-03-2023, 17:25, y 15-03-2023, 19:52): el río pasó de 4,61 m el 14-03 a 4,73 m el 15-03 ("amaneció con 4,73... 12 centímetros más que el día anterior"). Se tomó el dato del 15-03, que es el día de la cita elegida. **Remanso no es una calle con nombre, es un barrio** (OSM lo tiene como "quarter", no como una vía): la coordenada es el centro del barrio dado por Nominatim, no la pescadería exacta, que no se pudo ubicar con un mapa o una dirección. Por eso la incertidumbre es la máxima del criterio (300 m) y el dato es más débil que el resto de `puntos_control.csv`. [INFERENCIA] El barrio es chico (unos 2 km de punta a punta) y pegado al río, así que la pescadería probablemente está dentro de esos 300 m, pero no se confirmó.
  - ABC Color tiene una nota del mismo evento ("Varias familias sin ayuda en el Bañado Sur, en medio del agua", 15-03-2023) que da el mismo nivel (4,61 m del día anterior) pero para el Bañado Sur, no para Remanso: no se sumó porque el único lugar con nombre que da (la casa de un vecino) no es ubicable en un mapa.
  - También existe una nota de ABC Color de 2019 con el mismo título ("Crecida inunda pescaderías de Remanso"), pero WebFetch solo trajo el título y las etiquetas, no el cuerpo: no se pudo confirmar fecha, nivel del río ni si el agua era del río Paraguay. No entra por esto.
- **Club Sajonia.** Última Hora, nota completa (13-12-2015, 22:00): "una crecida de 6,78 metros presentó ayer el río Paraguay" y el agua "ya llegaron en los alrededores del Club Sajonia", junto al Bañado Tacumbú. El club es un lugar con nombre y ubicable en OpenStreetMap (recreation ground "Club Deportivo Sajonia"), por eso entra con menos incertidumbre (200 m: "alrededores" no es el punto exacto). **Ojo: el nivel es 6,78 m, fuera del rango pedido (4,5 a 6 m).** Se dejó igual porque es el único lugar con nombre y cita textual que se consiguió para el eje Sajonia/Tacumbú, y puede servir para otra prueba (está apenas por encima del rango). Si no sirve para esto, se puede sacar de la tabla.

## Lo que se vio y se descartó

- **Bañado Tacumbú, "avenida principal" (Última Hora, 11-12-2026, 6,08 m, "un éxodo lento, doloroso y sin tierra prometida"):** dice que el agua "cubrió la avenida principal", pero no la nombra. No se encontró en otra fuente ni en el mapa cuál es esa avenida. Descartado por falta de nombre.
- **Bañado Norte, avenidas Artigas y San Estanislao (Última Hora, 19-01-2018, "familias damnificadas... esperan ser reubicadas"):** nombra las dos avenidas y dice que hay familias en sus veredas, pero la nota no da el nivel del río de ese día (solo dice "mientras desciende el nivel"). Sin `nivel_m` no se puede sumar. Además Av. Stella Maris / Tte. César Díaz de Pefaur, muy cerca de esa zona, ya está en `puntos_control.csv` (PC01, PC02) con 7,10 m: hubiera sido casi el mismo corredor.
- **Bañado Tacumbú, manifestación en Av. Carlos Antonio López (Última Hora, 14-01-2018):** la avenida es de Sajonia, no de Tacumbú, y la nota no dice que esté bajo agua: ahí se hizo una protesta, no una inundación.
- **Corredor Vial Botánico / viaducto del Botánico (Última Hora, fecha incierta, probablemente 17 o 20-10-2022, jueves de lluvia):** el agua tapó las dos rampas de acceso al puente, cerca de la subestación de la ANDE. No da el nivel del río (podría ser agua de lluvia acumulada y no de río, que no cuenta por el criterio 2 de `LEEME.md`). Descartado por las dos dudas.
- **Arroyo Mburicaó y Costanera Norte (Última Hora, fecha ambigua entre jul/oct 2026, un carril cerrado por el desmoronamiento de una vereda sobre el puente del arroyo):** es un arroyo tributario, no el río Paraguay, y el corte es por la vereda, no por agua en la calle. No cumple el criterio 2.
- **Barrio Sajonia, "calles del barrio" (misma nota del Club Sajonia):** dice que las crecidas "alcanzaron las calles del barrio Sajonia" pero sin nombrar ninguna. Solo entró el dato del club, que sí tiene nombre.
- **Chacarita:** no se encontró ninguna nota, de las leídas o de los resúmenes de búsqueda, que nombre una calle o un lugar concreto de la Chacarita con el nivel del río de ese día. Todo lo que apareció habla del barrio entero ("familias de la Chacarita", "la crecida expulsa familias de la Chacarita").
- **Bañado Sur en general (varias notas de 2014, 2018, 2023 y 2026 con "Bañado Sur bajo agua", "seis familias evacúan"):** ninguna nombra una calle, club o edificio ubicable; todas hablan del bañado como zona.
- **Boletines municipales de 2019 (`asuncion.gov.py`, Boletín N.º 1, 4, 5, 7 y 8):** dan cifras generales (47.434 afectados en mayo de 2019, declaración de emergencia) y mencionan Tacumbú como sitio de un refugio militar, pero no un lugar con agua para medir el borde de la simulación. No se abrieron en detalle por falta de tiempo; quedan pendientes si se repite esta investigación.
- **Remanso 2019 (ABC Color, "Crecida inunda pescaderías de Remanso", 24-04-2019):** ver arriba. Cuerpo de la nota no disponible por WebFetch.
- **Todo lo visto en redes (X, TikTok, Facebook) se usó solo como pista para buscar en los medios, nunca como fuente ni cita**, según la regla 14 del proyecto. No se encontró ningún video de redes con una pista nueva que llevara a una nota de un medio con lugar y nivel.

## Para la próxima pasada

1. Abrir los boletines municipales de 2019 (`asuncion.gov.py/wp-content/uploads/2019/05/`) completos: pueden tener mapas o listas de calles cortadas que esta búsqueda no llegó a mirar.
2. Buscar directamente en los sitios de ABC Color y La Nación con su buscador interno (no con `site:` de un buscador general), que puede dar notas más viejas con fecha confiable.
3. Pedirle a la Municipalidad de Asunción (mismo contacto que para el modelo de terreno, ver `anexos/obtener-mdt.md`) un listado de calles cortadas por crecida, con fecha y nivel: es el dato que la prensa casi nunca da con precisión de calle.
4. Si se usa el punto de Club Sajonia, decidir si conviene por estar en 6,78 m y no en el rango 4,5–6 m pedido.

## Qué se hizo con estas filas (17-12-2026)

- **Sajonia entró** a `datos/puntos_control.csv` como PC39. La DMH confirma 6,78 m el 13-12-2015.
- **Remanso quedó afuera.** La DMH confirma 4,73 m el 15-03-2023, pero el lugar no se puede ubicar bien. Con la coordenada del barrio, y también con la de la pescadería de OpenStreetMap junto al puente, el terreno de 30 m da entre 69 y 86 m de altura. El modelo necesitaría el río a 15 o 32 m para mojarlo: es el terraplén del puente o la barranca, no el borde del agua. Con un lugar así la prueba mide el error de la coordenada y no el del modelo.
