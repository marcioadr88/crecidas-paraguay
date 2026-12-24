// El Worker del sitio. Corre solo para lo que no es un archivo: los de `visor/` los sirve Cloudflare sin pasar por acá, y esos
// pedidos son gratis y sin límite. Lo que entra acá cuenta en el plan gratis: 100.000 pedidos por día, para toda la cuenta.
import { atenderAyuda } from './ayuda.js';
import { vacia } from './comun.js';
import { recibirUso } from './uso.js';

export default {
  async fetch(pedido, env, ctx) {
    const direccion = new URL(pedido.url);
    // La página lo manda desde su misma dirección. Otra página no tiene por qué mandar nada.
    const origen = pedido.headers.get('Origin');
    if (pedido.method !== 'GET' && origen && origen !== direccion.origin) return vacia(403);
    if (direccion.pathname === '/uso') return recibirUso(pedido, env);
    if (direccion.pathname.startsWith('/api/ayuda')) return atenderAyuda(pedido, direccion, env, ctx);
    return new Response('No existe.', { status: 404 });
  },
};
