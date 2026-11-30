# Holt die Serbien-Ligen ueber die offizielle Liga-API und schreibt sie in das
# Format, das tikleap_import.py seit jeher liest: eine HTML-Datei je Liga in
# tikleap_exporte/ mit ranklist-table-row-Links (Handle im href).
#
# Ersetzt seit 12.10.2026 Schritt 2 des Liga-Sweeps (Abruf im Browser-Panel).
# Alles danach (Import, Tranchen, Backstage-Pruefung, Datenbank) bleibt gleich.
#
# Schluessel: Benutzer-Umgebungsvariable TIKLEAP_API_KEY (nie im Chat, nie in
# Dateien). Premium: 50 Anfragen am Tag, 30 pro Minute. Ein Lauf = 9 Anfragen.
#
# Aufruf:  PYTHONIOENCODING=utf-8 python tikleap_api.py            (alle 9 Ligen)
#          PYTHONIOENCODING=utf-8 python tikleap_api.py d1 c3      (nur diese)
# Exit 0 = alle Ligen geschrieben, 2 = Schluessel fehlt, 3 = API-Fehler.
import html, json, os, sys, time, urllib.request, urllib.error

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
EXPORTE = os.path.join(BASIS, "tikleap_exporte")
ROH = os.path.join(BASIS, "api_roh")          # Rohantworten, 14 Tage zur Nachschau
# Seit 12.10.2026 (Edin, Punkt 4): auch B1-B5 und A2, A3. D4 bewusst nicht
# (fast nur Nicht-Balkan), A1 nicht (ueber 500k im Monat, Import sortiert
# sie ohnehin als zu gross aus). 16 Ligen = 16 Anfragen je Lauf.
LIGEN = ["d1", "d2", "d3", "d5", "c1", "c2", "c3", "c4", "c5",
         "b1", "b2", "b3", "b4", "b5", "a2", "a3"]
REGION = "RS"
BASIS_URL = "https://api.tikleap.com"


def schluessel():
    k = ""
    if os.name == "nt":
        # Benutzer-Variable zuerst direkt aus der Registry: Die App gibt Tasks
        # die Umgebung von ihrem Start mit, ein neu eingetragener Schluessel
        # kaeme sonst erst nach einem App-Neustart an (19.10.2026).
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as reg:
                k = str(winreg.QueryValueEx(reg, "TIKLEAP_API_KEY")[0]).strip()
        except OSError:
            k = ""
    return k or os.environ.get("TIKLEAP_API_KEY", "").strip()


def abrufen(pfad, key):
    req = urllib.request.Request(
        BASIS_URL + pfad,
        headers={"Authorization": "Bearer " + key, "Accept": "application/json",
                 "User-Agent": "EMU-Liga-Sweep/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        rest = r.headers.get("X-Daily-Remaining")
        return json.loads(r.read().decode("utf-8")), rest


def liga_schreiben(liga, daten):
    reihen = []
    for e in daten:
        handle = str(e.get("username") or "").strip()
        if not handle:
            continue
        # Felder wie im Browser-Abruf: Rang, Anzeigename, @handle, Betrag, Diamanten.
        # tikleap_import.py nimmt den Handle aus dem href, Betrag = zweite Zahl,
        # Diamanten = letzte Zahl.
        felder = [str(e.get("rank") or len(reihen) + 1),
                  str(e.get("name") or handle),
                  "@" + handle,
                  "$" + str(e.get("earnings") if e.get("earnings") is not None else 0),
                  str(e.get("diamonds") if e.get("diamonds") is not None else 0)]
        spans = "".join("<span>" + html.escape(f, quote=False) + "</span>" for f in felder)
        reihen.append('<a class="ranklist-table-row" href="https://www.tikleap.com/profile/'
                      + html.escape(handle, quote=True) + '">' + spans + "</a>")
    os.makedirs(EXPORTE, exist_ok=True)
    ziel = os.path.join(EXPORTE, f"League {liga.upper()} TikTok Serbia.html")
    with open(ziel, "w", encoding="utf-8") as f:
        f.write("<html><body>\n" + "\n".join(reihen) + "\n</body></html>\n")
    return ziel, len(reihen)


def roh_sichern(liga, antwort):
    os.makedirs(ROH, exist_ok=True)
    stempel = time.strftime("%Y%m%d")
    with open(os.path.join(ROH, f"{stempel}_{liga}.json"), "w", encoding="utf-8") as f:
        json.dump(antwort, f, ensure_ascii=False)
    # Aufräumen: älter als 14 Tage
    grenze = time.time() - 14 * 86400
    for name in os.listdir(ROH):
        p = os.path.join(ROH, name)
        if os.path.isfile(p) and os.path.getmtime(p) < grenze:
            os.remove(p)


def main():
    ligen = [a.lower() for a in sys.argv[1:]] or LIGEN
    key = schluessel()
    if not key:
        print("FEHLER: TIKLEAP_API_KEY fehlt (Benutzer-Umgebungsvariable).")
        return 2
    fehler = 0
    rest = None
    for i, liga in enumerate(ligen):
        try:
            antwort, rest = abrufen(f"/leagues/{liga.upper()}?region={REGION}", key)
        except urllib.error.HTTPError as e:
            text = e.read().decode("utf-8", "replace")[:200]
            print(f"{liga.upper()}: HTTP {e.code} {text}")
            fehler += 1
            if e.code in (401, 403):
                print("Abbruch: Schluessel ungueltig oder kein Premium.")
                return 3
            if e.code == 429:
                print("Abbruch: Tageslimit oder Minutenlimit erreicht.")
                return 3
            continue
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            print(f"{liga.upper()}: {e}")
            fehler += 1
            continue
        daten = antwort.get("data") if isinstance(antwort, dict) else antwort
        if not isinstance(daten, list):
            print(f"{liga.upper()}: unerwartete Antwort")
            fehler += 1
            continue
        roh_sichern(liga, antwort)
        ziel, n = liga_schreiben(liga, daten)
        print(f"{os.path.basename(ziel):40s} {n:3d} Zeilen")
        if i < len(ligen) - 1:
            time.sleep(2.5)   # weit unter 30 pro Minute
    print(f"Fertig: {len(ligen) - fehler} von {len(ligen)} Ligen, Rest heute: {rest}")
    return 3 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
