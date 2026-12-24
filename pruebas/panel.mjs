// Qué anota el Worker para el panel de Cloudflare, sin publicar nada: `wrangler dev` acepta esos datos pero no los guarda.
//     node pruebas/panel.mjs
import { readFileSync } from 'node:fs';
import servidor from '../servidor/index.js';

const SITIO = 'https://prueba.local', filas = [], visitas = [];
let fallas = 0;
const esperar = (que, bien, dio) => { console.log(bien ? 'bien' : 'MAL', que, bien ? '' : JSON.stringify(dio)); fallas += !bien; };
globalThis.caches = { default: { match: async () => null, put: async () => {}, delete: async () => true } };
const consulta = fila => ({ bind: (...x) => ({ first: async () => fila(x), run: async () => ({ meta: { changes: x.at(-1) === 99 ? 0 : 1 } }) }) });
const env = {
  USO: { writeDataPoint: p => visitas.push(p) }, USO_AYUDA: { writeDataPoint: p => filas.push(p) },
  POR_PERSONA: { limit: async () => ({ success: true }) },
  AYUDA: { prepare: sql => consulta(x => (sql.startsWith('INSERT') ? { id: 1, tipos: x[0], nombre: x[1] } : { cuantos: 0 })) },
};
const mandar = async (donde, datos) => (await servidor.fetch(new Request(`${SITIO}/${donde}`, { method: 'POST', body: JSON.stringify(datos) }), env, { waitUntil() {} })).status;
const visita = partes => ({ v: 1, primera: 1, peso: 2, modo: '2d', disposicion: 'hoja', partes, marcas: [], agua: 1, completo: 2, segundos: 3 });
const sacar = () => filas.splice(0).map(f => [...f.blobs, ...f.doubles].join('/'));

esperar('acepta una visita', await mandar('uso', visita(['regla', 'ayuda-abierta', 'ayuda-whatsapp', 'ayuda-sumado', 'ayuda-sigue'])) === 204);
let dio = sacar();
esperar('de Ayuda, una fila por cosa, y lo que cuenta el Worker no se repite', dio.join() === 'Entró a Ayuda//2,Tocó WhatsApp//2', dio);
esperar('la visita se guarda entera como siempre', visitas.length === 1 && visitas[0].blobs[2].includes('|regla|ayuda-abierta|') && visitas[0].doubles.join() === '2,1,1,2,3', visitas);
esperar('una visita rota no anota nada', await mandar('uso', { ...visita(['ayuda-abierta']), peso: 'x' }) === 400 && !filas.length, filas);
esperar('acepta un lugar', await mandar('api/ayuda', { tipos: ['comida', 'donar'], nombre: 'Lugar de prueba', lon: -57.6, lat: -25.29 }) === 201);
dio = sacar();
esperar('un lugar nuevo se cuenta una vez, con lo que ofrece', dio.join() === 'Sumó un lugar/comida,donar/1', dio);
esperar('un lugar rechazado no se cuenta', await mandar('api/ayuda', { tipos: [], nombre: 'Lugar', lon: -57.6, lat: -25.29 }) === 400 && !filas.length, filas);
await mandar('api/ayuda/aviso', { id: 1, sigue: true });
await mandar('api/ayuda/aviso', { id: 1, sigue: false });
await mandar('api/ayuda/aviso', { id: 99, sigue: false });
dio = sacar();
esperar('las respuestas a "¿Sigue ahí?", solo si el lugar existe', dio.join() === 'Dijo que un lugar sigue//1,Dijo que un lugar ya no está//1', dio);

// Las consultas de panel.md nombran cosas que existen.
const leer = f => readFileSync(new URL(`../${f}`, import.meta.url), 'utf8');
const panel = leer('seguimiento/panel.md'), codigo = leer('servidor/panel.js') + leer('servidor/ayuda.js'), informe = leer('seguimiento/uso.py'), wrangler = leer('wrangler.jsonc');
for (const [, nombre] of panel.matchAll(/blob1 = '([^']+)'/g)) esperar(`panel.md: "${nombre}" se anota`, codigo.includes(`'${nombre}'`));
for (const [, parte] of panel.matchAll(/'\|([^|]+)\|'/g)) esperar(`panel.md: la parte "${parte}" existe`, informe.includes(`'${parte}'`));
for (const [, conjunto] of panel.matchAll(/analyticsEngine\.(\w+)/g)) if (!wrangler.includes(`"dataset": "${conjunto}"`)) esperar(`el conjunto ${conjunto} está en wrangler.jsonc`, false);
console.log(fallas ? `${fallas} FALLAS` : 'TODO BIEN');
process.exit(fallas ? 1 : 0);
