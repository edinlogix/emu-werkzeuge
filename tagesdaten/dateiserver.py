"""Lokaler Dateiserver für den Cockpit-Import der Routine emu-tagesdaten.

Gibt nur .xlsx-Dateien aus exporte/monat frei, nur an 127.0.0.1 und nur an die
Cockpit-Seite. Der eingebaute Browser hat kein Datei-Hochladen; die Import-Seite
holt die Monatsdateien deshalb per fetch hier ab. Beendet sich nach 15 Minuten selbst.

Aufruf: python -I dateiserver.py [port]
"""
import http.server
import pathlib
import sys
import threading
import urllib.parse

ORDNER = pathlib.Path(__file__).resolve().parent / "exporte" / "monat"
HERKUNFT = "https://emu-cockpit-core.lovable.app"
LAUFZEIT_S = 15 * 60


class Handler(http.server.BaseHTTPRequestHandler):
    def _kopf(self, status, laenge=0, typ=None):
        self.send_response(status)
        self.send_header("Access-Control-Allow-Origin", HERKUNFT)
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Cache-Control", "no-store")
        if typ:
            self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(laenge))
        self.end_headers()

    def do_OPTIONS(self):
        self._kopf(204)

    def do_GET(self):
        name = urllib.parse.unquote(self.path.lstrip("/"))
        datei = (ORDNER / name).resolve()
        if datei.parent != ORDNER or datei.suffix.lower() != ".xlsx" or not datei.is_file():
            self._kopf(404)
            return
        daten = datei.read_bytes()
        self._kopf(200, len(daten), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        self.wfile.write(daten)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Timer(LAUFZEIT_S, server.shutdown).start()
    print(f"bereit auf 127.0.0.1:{port}", flush=True)
    server.serve_forever()
