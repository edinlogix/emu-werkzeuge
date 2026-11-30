# Lokaler Empfaenger auf 127.0.0.1: der Browser-Tab navigiert hierher und
# uebergibt die extrahierten Liga-Zeilen base64-kodiert im Query-String.
import http.server, os, sys, urllib.parse, base64, json
BASIS = os.path.dirname(os.path.abspath(__file__))
ROH = os.path.join(BASIS, sys.argv[1] if len(sys.argv) > 1 else "sweep_roh_20260921")
os.makedirs(ROH, exist_ok=True)

class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        liga = os.path.basename(u.path.strip("/").split("/")[-1]) or "unbenannt"
        d = q.get("d", [""])[0]
        if not d:
            return self._antwort(400, "keine Daten")
        try:
            roh = base64.b64decode(d).decode("utf-8")
            json.loads(roh)
        except Exception as e:
            return self._antwort(400, f"ungueltig: {e}")
        pfad = os.path.join(ROH, liga + ".json")
        open(pfad, "w", encoding="utf-8").write(roh)
        print(f"empfangen: {liga} ({len(roh)} Zeichen)", flush=True)
        self._antwort(200, f"ok {liga} {len(roh)}")
    def _antwort(self, code, text):
        b = text.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass

srv = http.server.HTTPServer(("127.0.0.1", 8777), H)
srv.serve_forever()
