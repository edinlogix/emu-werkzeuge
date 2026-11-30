# EMU Recruiting – lokaler Proxy-Vermittler
# Nimmt Verbindungen ohne Anmeldung an (127.0.0.1) und leitet sie mit
# Proxy-Authorization an den Apify-Proxy weiter. So kann Chrome (das keine
# Proxy-Passwoerter unterstuetzt) durch die Residential-IPs surfen.
#
# Aufruf: python proxy_forwarder.py <lokaler_port> <apify_username> <apify_passwort>
#   apify_username z.B. "groups-RESIDENTIAL,country-BA,session-emu1"

import asyncio, base64, sys

UPSTREAM_HOST = "proxy.apify.com"
UPSTREAM_PORT = 8000


async def pumpe(quelle, ziel):
    try:
        while True:
            daten = await quelle.read(65536)
            if not daten:
                break
            ziel.write(daten)
            await ziel.drain()
    except (ConnectionResetError, BrokenPipeError, asyncio.IncompleteReadError):
        pass
    finally:
        try:
            ziel.close()
        except Exception:
            pass


async def behandle_client(reader, writer, auth_header):
    try:
        # Erste Anfrage-Zeile + Header des Clients lesen
        anfrage = await reader.readuntil(b"\r\n\r\n")
    except (asyncio.IncompleteReadError, asyncio.LimitOverrunError):
        writer.close()
        return

    try:
        up_reader, up_writer = await asyncio.open_connection(UPSTREAM_HOST, UPSTREAM_PORT)
    except OSError:
        writer.write(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
        await writer.drain()
        writer.close()
        return

    # Anfrage mit eingefuegter Proxy-Authorization weiterreichen
    kopf_ende = anfrage.rfind(b"\r\n\r\n")
    neuer_kopf = anfrage[:kopf_ende] + b"\r\nProxy-Authorization: Basic " + auth_header + b"\r\n\r\n"
    up_writer.write(neuer_kopf)
    await up_writer.drain()

    await asyncio.gather(pumpe(reader, up_writer), pumpe(up_reader, writer))


async def main():
    port = int(sys.argv[1])
    benutzer, passwort = sys.argv[2], sys.argv[3]
    auth = base64.b64encode(f"{benutzer}:{passwort}".encode())

    server = await asyncio.start_server(
        lambda r, w: behandle_client(r, w, auth), "127.0.0.1", port
    )
    print(f"Vermittler laeuft auf 127.0.0.1:{port} -> {UPSTREAM_HOST}:{UPSTREAM_PORT} ({benutzer})", flush=True)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
