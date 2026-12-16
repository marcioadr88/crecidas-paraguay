---
description: "Pone el visor al día: nivel de hoy, fotos de satélite nuevas y notas de prensa con lugares"
---

Corré la rutina diaria del visor siguiendo `seguimiento/LEEME.md` al pie de la letra.

1. Traé el nivel de hoy (`uv run validacion/agua_satelite.py`) y fijate si hay pasada de satélite nueva (`uv run seguimiento/pasadas.py`).
2. Listá los titulares (`uv run seguimiento/titulares.py`) y abrí solo los que por el título pueden nombrar un lugar de Asunción y alrededores.
3. Aplicá los criterios de `seguimiento/LEEME.md`. Ante la duda, no entra. Como mucho tres lugares nuevos.
4. Anotá cada nota vista en `seguimiento/revisadas.csv`, entre o no, con su motivo.
5. Si sumaste algo, corré los pasos de "Después de sumar algo". Si no, solo `uv run visor/armar.py`.

Antes de dar por terminado:

- Mirá cada foto nueva: tiene que mostrar ese lugar con agua y tener fecha.
- Corré `pruebas/correr.sh hoy.py` y `pruebas/correr.sh regresion.py`.
- No publiques nada: mostrame qué entraría y esperá mi visto bueno. Con el visto bueno, recordame publicar con `! npx wrangler deploy`: sin eso, el sitio sigue con el dato anterior.

Informe final, corto: el nivel de hoy y cuánto cambió, si hay foto satelital nueva, qué lugares proponés sumar (con medio, fecha, cita y enlace), cuántas notas descartaste y por qué motivo principal, y qué no pudiste leer.
