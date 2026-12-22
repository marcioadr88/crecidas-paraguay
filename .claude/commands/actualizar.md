---
description: "Pone el visor al día: nivel de hoy, fotos de satélite nuevas y notas de prensa con lugares"
---

Corré la rutina diaria del visor siguiendo `seguimiento/LEEME.md` al pie de la letra, para **todas** las ciudades de `seguimiento/ciudades.py`, no solo Asunción.

1. Traé el nivel de hoy de todas y armá sus páginas (`uv run seguimiento/ciudades.py`), y fijate si hay pasada de satélite nueva (`uv run seguimiento/pasadas.py`).
2. Listá los titulares (`uv run seguimiento/titulares.py`) y abrí solo los que por el título pueden nombrar un lugar de la ciudad en la que salen listados.
3. Aplicá los criterios de `seguimiento/LEEME.md`. Ante la duda, no entra. Como mucho tres lugares nuevos por ciudad.
4. Anotá cada nota vista en el `revisadas.csv` de su ciudad (la ruta está en `CIUDADES`), entre o no, con su motivo.
5. Si sumaste algo en Asunción, corré los pasos de "Después de sumar algo". En las otras ciudades, un lugar va en `prototipos/<ciudad>/modelo/lugares_prensa.json` (ver `anexos/ciudades/<ciudad>.md`). Al final, `uv run seguimiento/ciudades.py --sin-red` arma todas.

Antes de dar por terminado:

- Mirá cada foto nueva: tiene que mostrar ese lugar con agua y tener fecha.
- Corré `pruebas/correr.sh hoy.py`, `pruebas/correr.sh regresion.py` y, con `npx wrangler dev --ip 127.0.0.1 --port 8787` corriendo, `pruebas/correr.sh ciudades.py http://127.0.0.1:8787/` y `pruebas/correr.sh ../prototipos/comun/probar.py <ciudad>` con cada una de las otras (`concepcion`). Las ocultas (`"oculta": True` en `CIUDADES`) no están en ese servidor: `python3 -m http.server 8770 --bind 127.0.0.1 -d prototipos/ocultas` y la misma prueba con `http://127.0.0.1:8770/` al final.
- No publiques nada: mostrame qué entraría y esperá mi visto bueno. Con el visto bueno, recordame publicar con `! npx wrangler deploy`: sin eso, el sitio sigue con el dato anterior. Ese comando arma y sube todas las ciudades.

Informe final, corto y por ciudad: el nivel de hoy y cuánto cambió, si hay foto satelital nueva, qué lugares proponés sumar (con medio, fecha, cita y enlace), cuántas notas descartaste y por qué motivo principal, y qué no pudiste leer.
