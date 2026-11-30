# Wandelt die extract_*.json aus dem Liga-Sweep in die HTML-Dateien um,
# die tikleap_import.py erwartet (gespeicherte Tikleap-Liga-Seite).
import json, os, html, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(BASIS, "tikleap_exporte")

for liga in ["d1", "d2", "d3", "d5", "c1", "c2", "c3", "c4", "c5"]:
    quelle = os.path.join(BASIS, f"extract_{liga}.json")
    if not os.path.exists(quelle):
        print(f"FEHLT: {quelle}")
        continue
    daten = json.load(open(quelle, encoding="utf-8"))
    zeilen = []
    for e in daten:
        felder = "".join(f"<span>{html.escape(f)}</span>" for f in e["f"])
        zeilen.append(
            f'<a class="ranklist-table-row" '
            f'href="https://www.tikleap.com/profile/{html.escape(e["h"])}">{felder}</a>'
        )
    ziel = os.path.join(ZIEL, f"League {liga.upper()} TikTok Serbia.html")
    with open(ziel, "w", encoding="utf-8") as f:
        f.write("<html><body>" + "\n".join(zeilen) + "</body></html>")
    print(f"{liga.upper()}: {len(daten)} Zeilen -> {os.path.basename(ziel)}")
