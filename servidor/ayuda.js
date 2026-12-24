// Los lugares de ayuda que suma la gente: dónde donar, dónde retirar comida, albergues. Se publican al instante, sin que nadie
// los apruebe (decisión del 24-12-2026). Por eso la página los muestra distintos de los que vienen de un organismo o de la prensa.
//
//   GET  /api/ayuda         los que están a la vista
//   POST /api/ayuda         suma uno
//   POST /api/ayuda/aviso   dice si uno sigue o ya no está
//
// Un lugar no vence: queda hasta que AVISOS_PARA_SACARLO personas seguidas digan que ya no está, o hasta que lo saque a mano quien
// mantiene el sitio (seguimiento/ayuda.py --sacar). No se guarda la dirección IP ni nada de quien lo sumó: el límite de envíos por
// persona lo lleva Cloudflare en memoria.
import { leerHasta, vacia } from './comun.js';
import { anotar } from './panel.js';

const TIPOS = new Set(['donar', 'comida', 'albergue', 'salud', 'otro']);
const AVISOS_PARA_SACARLO = 3;
const LIMITE = 4096;              // bytes del envío
const NUEVOS_POR_HORA = 120;      // entre todos: un aluvión de lugares falsos se corta acá
const SEGUNDOS_GUARDADO = 60;     // la lista se guarda este rato, para no leer la base en cada visita
const PARAGUAY = { oeste: -62.7, sur: -27.7, este: -54.2, norte: -19.2 };
// Enlaces y pedidos de plata. Es la estafa más común en una emergencia, y la página no puede comprobar una cuenta.
const NO_VA = /https?:|www\.|\.com\b|\bcuentas? (bancarias?|corrientes?|de ahorro|n[°ºr])|\balias\b|\btransferencias?\b|\bgiros\b|\bbilletera\b/i;
const CAMPOS = 'id, tipos, nombre, detalle, horario, telefono, lon, lat, creado, visto';

const json = (datos, estado = 200, encabezados = {}) => Response.json(datos, { status: estado, headers: { 'Cache-Control': 'no-store', ...encabezados } });
const fallo = (error, estado = 400) => json({ error }, estado);
const deLaBase = fila => ({ ...fila, tipos: fila.tipos.split(',') });
const haceDias = n => new Date(Date.now() - n * 864e5).toISOString();

export async function atenderAyuda(pedido, direccion, env, ctx) {
  const parte = direccion.pathname.slice('/api/ayuda'.length);
  if (parte === '' && pedido.method === 'GET') return listar(direccion, env, ctx);
  if (parte !== '' && parte !== '/aviso') return vacia(404);
  if (pedido.method !== 'POST') return vacia(405, { Allow: parte ? 'POST' : 'GET, POST' });

  // La dirección IP se usa solo para esto y no se guarda.
  const { success } = await env.POR_PERSONA.limit({ key: pedido.headers.get('CF-Connecting-IP') || 'sin-ip' });
  if (!success) return fallo('seguido', 429);
  let datos;
  try {
    datos = JSON.parse(await leerHasta(pedido, LIMITE));
  } catch {
    datos = null;
  }
  if (!datos || typeof datos !== 'object') return fallo('forma');
  const respuesta = await (parte ? avisar(datos, env) : sumar(datos, env));
  if (respuesta.ok) ctx.waitUntil(caches.default.delete(claveDeLaLista(direccion)));
  return respuesta;
}

const claveDeLaLista = direccion => new Request(`${direccion.origin}/api/ayuda`);

async function listar(direccion, env, ctx) {
  const clave = claveDeLaLista(direccion), guardada = await caches.default.match(clave);
  if (guardada) return json(await guardada.json());
  const { results } = await env.AYUDA.prepare(`SELECT ${CAMPOS} FROM lugares WHERE oculto = 0 AND avisos < ? ORDER BY id DESC LIMIT 3000`)
    .bind(AVISOS_PARA_SACARLO).all();
  const lugares = results.map(deLaBase);
  ctx.waitUntil(caches.default.put(clave, json({ lugares }, 200, { 'Cache-Control': `max-age=${SEGUNDOS_GUARDADO}` })));
  return json({ lugares });
}

// Un texto de una línea: sin saltos ni caracteres de control, y sin pasarse del largo. `null` si no sirve.
function renglon(x, largo, obligatorio) {
  if (x === undefined || x === null) x = '';
  if (typeof x !== 'string') return null;
  const limpio = x.replace(/[\p{C}\s]+/gu, ' ').trim();
  return limpio.length > largo || (obligatorio && limpio.length < 3) ? null : limpio;
}

async function sumar(datos, env) {
  const nombre = renglon(datos.nombre, 80, true), detalle = renglon(datos.detalle, 240), horario = renglon(datos.horario, 80), telefono = renglon(datos.telefono, 24);
  const { lon, lat } = datos, tipos = Array.isArray(datos.tipos) ? [...new Set(datos.tipos)] : [];
  if (!tipos.length || !tipos.every(t => TIPOS.has(t)) || nombre === null || detalle === null || horario === null || telefono === null) return fallo('forma');
  if (telefono && !/^[+\d][\d ().-]{5,}$/.test(telefono)) return fallo('telefono');
  if ([nombre, detalle, horario].some(t => NO_VA.test(t))) return fallo('plata');
  if (!Number.isFinite(lon) || !Number.isFinite(lat) || lon < PARAGUAY.oeste || lon > PARAGUAY.este || lat < PARAGUAY.sur || lat > PARAGUAY.norte) return fallo('lugar');
  const { cuantos } = await env.AYUDA.prepare('SELECT COUNT(*) AS cuantos FROM lugares WHERE creado >= ?').bind(haceDias(1 / 24)).first();
  if (cuantos >= NUEVOS_POR_HORA) return fallo('muchos', 429);
  const ahora = new Date().toISOString(), redondo = x => Math.round(x * 1e6) / 1e6;
  const lugar = await env.AYUDA.prepare(`INSERT INTO lugares (tipos, nombre, detalle, horario, telefono, lon, lat, creado, visto) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING ${CAMPOS}`)
    .bind(tipos.join(','), nombre, detalle, horario, telefono, redondo(lon), redondo(lat), ahora, ahora).first();
  anotar(env, 'Sumó un lugar', lugar.tipos);
  return json({ lugar: deLaBase(lugar) }, 201);
}

// "Sigue" pone en cero la cuenta de los que dijeron que no está.
async function avisar({ id, sigue }, env) {
  if (!Number.isInteger(id) || typeof sigue !== 'boolean') return fallo('forma');
  const orden = sigue
    ? env.AYUDA.prepare('UPDATE lugares SET avisos = 0, visto = ? WHERE id = ? AND oculto = 0 AND avisos < ?').bind(new Date().toISOString(), id, AVISOS_PARA_SACARLO)
    : env.AYUDA.prepare('UPDATE lugares SET avisos = avisos + 1 WHERE id = ? AND oculto = 0').bind(id);
  const { meta } = await orden.run();
  if (!meta.changes) return fallo('no-esta', 404);
  anotar(env, sigue ? 'Dijo que un lugar sigue' : 'Dijo que un lugar ya no está');
  return vacia(204);
}
