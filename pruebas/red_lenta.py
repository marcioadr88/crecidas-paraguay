"""Una red de teléfono de mentira: un proxy SOCKS5 que demora y frena todo lo que pasa por él.

El freno de red de Chrome (el de las herramientas de desarrollo, que usan carga.py y costo_3d.py) no alcanza a lo que
MapLibre pide desde su hilo de trabajo, que son las teselas del mapa de base, ni cobra lo que cuesta abrir cada
conexión. Este proxy sí: por él pasa todo lo que pide el navegador, también a esta computadora, y además cuenta los
bytes que bajan de cada servidor.

Qué imita:
- la ida y vuelta: cada tramo de datos tarda la mitad en cada sentido;
- el ancho de banda: un enlace de bajada y uno de subida, que comparten todas las conexiones;
- abrir una conexión: una ida y vuelta, y otra más la primera vez que se nombra un servidor (la consulta del nombre).
Qué no imita: paquetes perdidos, el arranque lento de cada conexión, ni HTTP/3 (por un proxy el navegador usa HTTP/2).
"""
import asyncio, collections, socket, threading

PERFILES = {
    # nombre: (cómo se lo llama, ida y vuelta en ms, bajada en kbit/s, subida en kbit/s)
    '4g': ('4G lento', 150, 1638.4, 750),   # el perfil "móvil" de Lighthouse
    '3g': ('3G lento', 400, 400, 400),      # el "Slow 3G" de las herramientas de Chrome
}
TRAMO = 1400   # bytes: lo que entra en un paquete


class Enlace:
    """Un sentido del enlace: deja pasar tantos bytes por segundo, de a un tramo por vez, sea de la conexión que sea."""

    def __init__(self, bucle, kbit_por_segundo):
        self.bucle, self.ritmo, self.libre = bucle, kbit_por_segundo * 1000 / 8, 0.0

    def turno(self, cuantos):
        """A qué hora termina de pasar un tramo que entra ahora a la cola."""
        self.libre = max(self.libre, self.bucle.time()) + cuantos / self.ritmo
        return self.libre


class RedLenta:
    def __init__(self, perfil):
        self.nombre, ida_y_vuelta, self.kbit_bajada, self.kbit_subida = PERFILES[perfil]
        self.ida_y_vuelta = ida_y_vuelta / 1000
        self.bajado = collections.Counter()       # servidor -> bytes que bajaron
        self.subido = collections.Counter()
        self.conexiones = collections.Counter()   # servidor -> conexiones abiertas
        self.conocidos, self.tareas = set(), set()

    def arrancar(self):
        """Arranca el proxy en un hilo aparte y devuelve su puerto."""
        listo = threading.Event()

        def correr():
            self.bucle = asyncio.new_event_loop()
            asyncio.set_event_loop(self.bucle)
            self.bajada, self.subida = Enlace(self.bucle, self.kbit_bajada), Enlace(self.bucle, self.kbit_subida)
            servidor = self.bucle.run_until_complete(asyncio.start_server(self._atender, '127.0.0.1', 0))
            self.puerto = servidor.sockets[0].getsockname()[1]
            listo.set()
            self.bucle.run_forever()

        threading.Thread(target=correr, daemon=True).start()
        listo.wait()
        return self.puerto

    def reiniciar(self):
        """Corta las conexiones abiertas y pone las cuentas en cero: lo que sigue es una visita nueva."""
        hecho = threading.Event()

        def limpiar():
            for tarea in self.tareas:
                tarea.cancel()
            for cuenta in (self.bajado, self.subido, self.conexiones, self.conocidos):
                cuenta.clear()
            hecho.set()

        self.bucle.call_soon_threadsafe(limpiar)
        hecho.wait()

    async def _atender(self, lector, escritor):
        tarea = asyncio.current_task()
        self.tareas.add(tarea)
        afuera = None
        try:
            _, cuantos = await lector.readexactly(2)
            await lector.readexactly(cuantos)
            escritor.write(b'\x05\x00')   # sin contraseña
            _, orden, _, tipo = await lector.readexactly(4)
            if tipo == 1:
                servidor = socket.inet_ntoa(await lector.readexactly(4))
            elif tipo == 3:
                servidor = (await lector.readexactly((await lector.readexactly(1))[0])).decode()
            else:
                servidor = socket.inet_ntop(socket.AF_INET6, await lector.readexactly(16))
            puerto = int.from_bytes(await lector.readexactly(2), 'big')
            if orden != 1:   # solo se atiende "conectar"
                escritor.write(b'\x05\x07\x00\x01' + bytes(6))
                return
            # Abrir la conexión cuesta una ida y vuelta, y otra más si es la primera vez que se nombra el servidor.
            espera = self.ida_y_vuelta
            if tipo == 3 and servidor not in self.conocidos:
                self.conocidos.add(servidor)
                espera += self.ida_y_vuelta
            abrir = asyncio.ensure_future(asyncio.open_connection(servidor, puerto))
            await asyncio.sleep(espera)   # la conexión de verdad se abre mientras tanto: su demora queda adentro de esta
            lector_afuera, afuera = await abrir
            escritor.write(b'\x05\x00\x00\x01' + bytes(6))
            await escritor.drain()
            self.conexiones[servidor] += 1
            await asyncio.gather(
                self._pasar(lector, afuera, self.subida, self.subido, servidor),
                self._pasar(lector_afuera, escritor, self.bajada, self.bajado, servidor))
        except (asyncio.IncompleteReadError, asyncio.CancelledError, ConnectionError, OSError):
            pass
        finally:
            self.tareas.discard(tarea)
            for w in (escritor, afuera):
                if w:
                    w.close()

    async def _pasar(self, lector, escritor, enlace, cuenta, servidor):
        """Lleva los datos de un lado al otro: primero hacen cola en el enlace y después viajan media ida y vuelta."""
        en_viaje = asyncio.Queue()

        async def enlazar():
            try:
                while datos := await lector.read(TRAMO):
                    sale = enlace.turno(len(datos))
                    await asyncio.sleep(max(0, sale - self.bucle.time()))
                    en_viaje.put_nowait((sale + self.ida_y_vuelta / 2, datos))
            finally:
                en_viaje.put_nowait((self.bucle.time() + self.ida_y_vuelta / 2, b''))

        async def entregar():
            while True:
                llega, datos = await en_viaje.get()
                await asyncio.sleep(max(0, llega - self.bucle.time()))
                if not datos:
                    break
                escritor.write(datos)
                await escritor.drain()
                cuenta[servidor] += len(datos)
            if escritor.can_write_eof():
                escritor.write_eof()

        await asyncio.gather(enlazar(), entregar())
