# Wandelt die vom Browser uebergebenen JSON-Zeilen in das HTML-Format um,
# das tikleap_import.py erwartet.
import json, os, sys, html, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
ROH = os.path.join(BASIS, "sweep_roh_20260921")
ZIEL = os.path.join(BASIS, "tikleap_exporte")

for p in sorted(glob.glob(os.path.join(ROH, "*.json"))):
    liga = os.path.splitext(os.path.basename(p))[0]
    rows = json.load(open(p, encoding="utf-8"))
    zeilen = []
    for r in rows:
        h = r.get("h", "")
        if not h:
            continue
        spans = "".join("<span>" + html.escape(x, quote=False) + "</span>" for x in r.get("f", []))
        zeilen.append('<a class="ranklist-table-row" href="https://www.tikleap.com/profile/'
                      + html.escape(h, quote=True) + '">' + spans + '</a>')
    ziel = os.path.join(ZIEL, f"League {liga.upper()} TikTok Serbia.html")
    open(ziel, "w", encoding="utf-8").write("<html><body>\n" + "\n".join(zeilen) + "\n</body></html>")
    print(f"{liga.upper()}: {len(zeilen)} Creator -> {os.path.basename(ziel)}")
