// Lo que se hace en "Ayuda", una fila por cosa y con su nombre en castellano: así el panel de Cloudflare lo puede mostrar sin
// descifrar nada. Las consultas del panel están en seguimiento/panel.md.
//
//   blob1    qué se hizo
//   blob2    en un lugar nuevo, qué ofrece
//   double1  cuántas visitas representa: la página cuenta una de cada tantas. Lo que pasa por el Worker se cuenta entero, con 1

// Lo que cuenta la página. Sumar un lugar y decir si sigue no están acá: los cuenta el Worker cuando los guarda, sin muestra.
const DE_LA_PAGINA = {
  'ayuda-abierta': 'Entró a Ayuda',
  'enlace-ayuda-directo': 'Llegó por el enlace /ayuda',
  'ayuda-lugar': 'Abrió un lugar',
  'ayuda-lista': 'Abrió la lista',
  'ayuda-whatsapp': 'Tocó WhatsApp',
  'ayuda-llamar': 'Tocó Llamar',
  'ayuda-como-llegar': 'Abrió Google Maps',
  'ayuda-sumar': 'Empezó a sumar un lugar',
  'ayuda-formulario': 'Marcó el punto y abrió el formulario',
};

export const anotar = (env, que, detalle = '', visitas = 1) => env.USO_AYUDA.writeDataPoint({ indexes: [que], blobs: [que, detalle], doubles: [visitas] });

export function anotarVisita(env, partes, visitas) {
  for (const parte of partes) if (Object.hasOwn(DE_LA_PAGINA, parte)) anotar(env, DE_LA_PAGINA[parte], '', visitas);
}
