// Recibe lo que manda el visor sobre cuánto se usa (pedido 26) y lo guarda en Workers Analytics Engine, de Cloudflare.
// El informe lo arma `seguimiento/uso.py`.
//
// Este código corre solo para lo que no es un archivo del sitio. Los archivos de `visor/` los sirve Cloudflare sin pasar por
// acá, y esos pedidos son gratis y sin límite. Lo que entra acá cuenta en el límite del plan gratis: 100.000 pedidos por día,
// para toda la cuenta. Entra `POST /uso`, una vez por visita contada, y las direcciones que no existen.
//
// No se guarda nada que identifique a nadie: ni la dirección IP, ni el navegador, ni desde dónde se entró. Solo lo que dice
// el visor, después de comprobar que tiene la forma esperada.

const LIMITE = 2048;   // bytes. Lo que manda el visor ocupa unos 300
const MODOS = new Set(['2d', '3d']);
const DISPOSICIONES = new Set(['hoja', 'lateral', 'tarjeta']);
const PARTE = /^[a-z0-9-]{1,32}$/;
const MARCA = /^[\p{L}\p{N} .,-]{1,40}$/u;   // el título de la marca, como se ve en el tablero

export default {
  async fetch(pedido, env) {
    const direccion = new URL(pedido.url);
    if (direccion.pathname !== '/uso') return new Response('No existe.', { status: 404 });
    if (pedido.method !== 'POST') return new Response(null, { status: 405, headers: { Allow: 'POST' } });
    // El visor lo manda desde su misma dirección. Otra página no tiene por qué mandarlo.
    const origen = pedido.headers.get('Origin');
    if (origen && origen !== direccion.origin) return new Response(null, { status: 403 });
    const texto = await leerHasta(pedido, LIMITE);
    const punto = texto === null ? null : puntoDeDatos(texto);
    if (!punto) return new Response(null, { status: 400 });
    env.USO.writeDataPoint(punto);   // vuelve enseguida: Cloudflare lo guarda después, sin hacer esperar la respuesta
    return new Response(null, { status: 204 });
  },
};

// El cuerpo del pedido, sin leer más de `limite` bytes: uno más grande no llega a ocupar memoria.
async function leerHasta(pedido, limite) {
  if (Number(pedido.headers.get('Content-Length')) > limite || !pedido.body) return null;
  const lector = pedido.body.getReader(), trozos = [];
  let total = 0;
  for (;;) {
    const { done, value } = await lector.read();
    if (done) break;
    total += value.byteLength;
    if (total > limite) {
      await lector.cancel();
      return null;
    }
    trozos.push(value);
  }
  const todo = new Uint8Array(total);
  let desde = 0;
  for (const trozo of trozos) {
    todo.set(trozo, desde);
    desde += trozo.byteLength;
  }
  return new TextDecoder().decode(todo);
}

// Lo que manda el visor, como punto de datos de Analytics Engine; `null` si algo no tiene la forma esperada.
// El orden de los campos es fijo: el informe los lee por número (blob1, double1...).
function puntoDeDatos(texto) {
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
  return {
    indexes: ['visita'],
    // Las listas van entre barras, para buscar una parte entera con position('|regla|' IN blob3).
    blobs: [d.modo, d.disposicion, `|${partes.join('|')}|`, `|${marcas.join('|')}|`],
    // peso: cuántas visitas representa (el visor cuenta una de cada tantas); primera: 1 en el primer envío de la visita;
    // agua y completo: segundos hasta ver el agua y hasta el mapa entero (0 si no llegó a pasar); segundos: en la página.
    doubles: [peso, d.primera, agua, completo, segundos],
  };
}
