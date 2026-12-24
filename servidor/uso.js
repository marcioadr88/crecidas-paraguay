// Recibe lo que manda el visor sobre cuánto se usa (pedido 26) y lo guarda en Workers Analytics Engine, de Cloudflare.
// El informe lo arma `seguimiento/uso.py`.
//
// Entra `POST /uso`, una vez por visita contada.
//
// No se guarda nada que identifique a nadie: ni la dirección IP, ni el navegador, ni desde dónde se entró. Solo lo que dice
// el visor, después de comprobar que tiene la forma esperada.

import { leerHasta, vacia } from './comun.js';
import { anotarVisita } from './panel.js';

const LIMITE = 2048;   // bytes. Lo que manda el visor ocupa unos 300
const MODOS = new Set(['2d', '3d']);
const DISPOSICIONES = new Set(['hoja', 'lateral', 'tarjeta']);
const PARTE = /^[a-z0-9-]{1,32}$/;
const MARCA = /^[\p{L}\p{N} .,-]{1,40}$/u;   // el título de la marca, como se ve en el tablero

export async function recibirUso(pedido, env) {
  if (pedido.method !== 'POST') return vacia(405, { Allow: 'POST' });
  const texto = await leerHasta(pedido, LIMITE);
  const visita = texto === null ? null : leerVisita(texto);
  if (!visita) return vacia(400);
  anotarVisita(env, visita.partes, visita.peso);
  env.USO.writeDataPoint(visita.punto);   // vuelve enseguida: Cloudflare lo guarda después, sin hacer esperar la respuesta
  return vacia(204);
}

// Lo que manda el visor, con su punto de datos de Analytics Engine; `null` si algo no tiene la forma esperada.
// El orden de los campos es fijo: el informe los lee por número (blob1, double1...).
function leerVisita(texto) {
  let d;
  try {
    d = JSON.parse(texto);
  } catch {
    return null;
  }
  if (!d || d.v !== 1) return null;
  const numero = (x, maximo) => (typeof x === 'number' && x >= 0 && x <= maximo ? x : null);
  const lista = (x, forma, maximo) => (Array.isArray(x) && x.length <= maximo && x.every(e => typeof e === 'string' && forma.test(e)) ? x : null);
  const partes = lista(d.partes, PARTE, 40), marcas = lista(d.marcas, MARCA, 20);
  const peso = numero(d.peso, 100), agua = numero(d.agua, 600), completo = numero(d.completo, 600), segundos = numero(d.segundos, 7 * 86400);
  if (!MODOS.has(d.modo) || !DISPOSICIONES.has(d.disposicion) || !partes || !marcas || !(peso >= 1) || ![0, 1].includes(d.primera)
    || agua === null || completo === null || segundos === null) return null;
  const punto = {
    indexes: ['visita'],
    // Las listas van entre barras, para buscar una parte entera con position('|regla|' IN blob3).
    blobs: [d.modo, d.disposicion, `|${partes.join('|')}|`, `|${marcas.join('|')}|`],
    // peso: cuántas visitas representa (el visor cuenta una de cada tantas); primera: 1 en el primer envío de la visita;
    // agua y completo: segundos hasta ver el agua y hasta el mapa entero (0 si no llegó a pasar); segundos: en la página.
    doubles: [peso, d.primera, agua, completo, segundos],
  };
  return { partes, peso, punto };
}
