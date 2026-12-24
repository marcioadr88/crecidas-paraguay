// Lo que usan las dos partes del Worker: el contador de uso y los lugares de ayuda.

export const vacia = (estado, encabezados) => new Response(null, { status: estado, headers: encabezados });

// El cuerpo del pedido, sin leer más de `limite` bytes: uno más grande no llega a ocupar memoria.
export async function leerHasta(pedido, limite) {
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
