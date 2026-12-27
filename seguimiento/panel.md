# El panel de uso en Cloudflare

Muestra cuánta gente usa la página y "Ayuda", con gráficos y sin tokens. **Ya está armado** (24-12-2026): Workers & Pages, `crecidas-paraguay`, pestaña **Metrics**, y en la lista de arriba, "Uso de la página". El período se elige arriba a la derecha.

- **Son visitas, no personas:** la página no reconoce a quien vuelve.
- **Lo de la página es aproximado:** se cuenta una de cada dos visitas y las cifras ya vienen multiplicadas. Los lugares nuevos se cuentan todos. Hasta el 27-12-2026 figuran también "Dijo que un lugar sigue" y "ya no está": esa pregunta se sacó.
- **Los datos quedan tres meses.**
- **El 24-12-2026 hay datos de prueba,** hechos al publicar: dos "Sumó un lugar", un "Dijo que un lugar sigue" y una visita a Ayuda, que cuenta por dos.

## Para rehacerlo o cambiarlo

**Edit**, **Add panel**, **Build panel**, **SQL**. Pegar la consulta, elegir el tipo de gráfico y ponerle el título. El período de la página se agrega solo: no va en la consulta. El `+ INTERVAL '3' HOUR` es para que cada día empiece a las 00:00 de Paraguay; sin eso, el 24 figura como "23 de diciembre, 21:00".

Fuentes: [paneles con SQL](https://developers.cloudflare.com/workers/observability/metrics-and-analytics/#customize-the-metrics-tab) y [los conjuntos propios](https://developers.cloudflare.com/analytics/sql-api/datasets/#workers-analytics-engine-datasets).

**Visitas por día (toda la página)**, Bar Chart

```sql
SELECT toStartOfInterval(timestamp, INTERVAL '1' DAY, 'America/Asuncion') + INTERVAL '3' HOUR AS t, SUM(double1) AS visitas
FROM events.analyticsEngine.crecidas_uso WHERE double2 = 1 GROUP BY t ORDER BY t DESC LIMIT 1000
```

**Ayuda: visitas y lugares nuevos por día**, Bar Chart

```sql
SELECT toStartOfInterval(timestamp, INTERVAL '1' DAY, 'America/Asuncion') + INTERVAL '3' HOUR AS t,
  sumIf(double1, blob1 = 'Entró a Ayuda') AS entraron,
  sumIf(double1, blob1 = 'Llegó por el enlace /ayuda') AS por_el_enlace,
  sumIf(double1, blob1 = 'Sumó un lugar') AS lugares_nuevos
FROM events.analyticsEngine.crecidas_ayuda GROUP BY t ORDER BY t DESC LIMIT 1000
```

**Ayuda: qué hace la gente**, Top List

```sql
SELECT blob1 AS que, SUM(double1) AS veces
FROM events.analyticsEngine.crecidas_ayuda GROUP BY que ORDER BY veces DESC LIMIT 20
```

**Ayuda: qué ofrecen los lugares nuevos**, Top List. Uno que ofrece varias cosas va en su propia fila (`comida,donar`)

```sql
SELECT blob2 AS ofrece, SUM(double1) AS lugares
FROM events.analyticsEngine.crecidas_ayuda WHERE blob1 = 'Sumó un lugar' GROUP BY ofrece ORDER BY lugares DESC LIMIT 20
```

**Qué partes usan, por día (toda la página)**, Bar Chart

```sql
SELECT toStartOfInterval(timestamp, INTERVAL '1' DAY, 'America/Asuncion') + INTERVAL '3' HOUR AS t,
  sumIf(double1, position('|regla|' IN blob3) > 0) AS regla,
  sumIf(double1, position('|marca|' IN blob3) > 0) AS marcas,
  sumIf(double1, position('|foto-satelital|' IN blob3) > 0) AS foto_satelital,
  sumIf(double1, position('|lugar|' IN blob3) > 0) AS pines_de_prensa,
  sumIf(double1, position('|subida|' IN blob3) > 0) AS como_subio,
  sumIf(double1, position('|ayuda-abierta|' IN blob3) > 0) AS ayuda,
  sumIf(double1, position('|como-se-calcula|' IN blob3) > 0) AS como_se_calcula
FROM events.analyticsEngine.crecidas_uso GROUP BY t ORDER BY t DESC LIMIT 1000
```

## Ver y borrar los lugares

En Cloudflare: Storage & databases, D1, `crecidas-ayuda`. La tabla `lugares` tiene un lugar por fila. Desde la computadora: `uv run seguimiento/ayuda.py --gente` y `--sacar <número>`.
