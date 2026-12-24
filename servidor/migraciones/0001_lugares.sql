-- Los lugares de ayuda que suma la gente desde la página. No se guarda quién los sumó ni desde dónde.
CREATE TABLE lugares (
  id INTEGER PRIMARY KEY,
  tipos TEXT NOT NULL,              -- uno o varios, con comas: 'comida,donar'
  nombre TEXT NOT NULL,
  detalle TEXT NOT NULL,
  horario TEXT NOT NULL,
  telefono TEXT NOT NULL,
  lon REAL NOT NULL,
  lat REAL NOT NULL,
  creado TEXT NOT NULL,             -- cuándo se sumó, en UTC
  visto TEXT NOT NULL,              -- la última vez que alguien dijo que sigue: al principio, cuando se sumó
  avisos INTEGER NOT NULL DEFAULT 0,  -- cuántos dijeron seguidos que ya no está
  oculto INTEGER NOT NULL DEFAULT 0   -- 1: lo sacó quien mantiene el sitio (seguimiento/ayuda.py --sacar)
);
CREATE INDEX lugares_a_la_vista ON lugares (oculto, avisos);
