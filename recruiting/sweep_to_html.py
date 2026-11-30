# Wandelt die sweep_*.json (Extraktion aus dem Browser) in die HTML-Form um,
# die tikleap_import.py liest (a.ranklist-table-row mit /profile/HANDLE im href).
import glob, html, json, os, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(BASIS, "tikleap_exporte")
os.makedirs(ZIEL, exist_ok=True)

for pfad in sorted(glob.glob(os.path.join(BASIS, "sweep_*.json"))):
    liga = os.path.basename(pfad)[len("sweep_"):-len(".json")].upper()
    daten = json.load(open(pfad, encoding="utf-8"))
    zeilen = []
    for e in daten:
        h = (e.get("h") or "").strip()
        if not h:
            continue
        spans = "".join(f"<span>{html.escape(str(x))}</span>" for x in e.get("f", []))
        zeilen.append(
            f'<a class="ranklist-table-row" '
            f'href="https://www.tikleap.com/profile/{html.escape(h)}">{spans}</a>')
    name = f"League {liga} TikTok Serbia.html"
    with open(os.path.join(ZIEL, name), "w", encoding="utf-8") as f:
        f.write("<html><body>" + "\n".join(zeilen) + "</body></html>")
    print(f"{name}: {len(zeilen)} Zeilen")
