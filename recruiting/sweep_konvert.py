# Wandelt die geholten Tikleap-Liga-Seiten in das schlanke Format um, das
# tikleap_import.py erwartet: <a class="ranklist-table-row" href=".../profile/H">
# mit den sichtbaren Feldern als <span>.
import glob, html, os, re, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(BASIS, "tikleap_exporte")

ZEILE = re.compile(
    r'<a[^>]+href="[^"]*?/profile/([\w\.\-]{2,30})"[^>]*class="[^"]*ranklist-table-row[^"]*"[^>]*>(.*?)</a>',
    re.S | re.I)

for pfad in sorted(glob.glob(os.path.join(ZIEL, "League * TikTok Serbia.html"))):
    roh = open(pfad, encoding="utf-8", errors="replace").read()
    zeilen = []
    for m in ZEILE.finditer(roh):
        handle, inhalt = m.group(1), m.group(2)
        text = re.sub(r'<(script|style|svg)[^>]*>.*?</\1>', " ", inhalt, flags=re.S | re.I)
        text = re.sub(r'<[^>]+>', "\n", text)
        felder = [html.unescape(t).strip() for t in text.split("\n")]
        felder = [f for f in felder if f]
        if not felder:
            continue
        spans = "".join(f"<span>{html.escape(f)}</span>" for f in felder)
        zeilen.append(f'<a class="ranklist-table-row" '
                      f'href="https://www.tikleap.com/profile/{handle}">{spans}</a>')
    with open(pfad, "w", encoding="utf-8") as f:
        f.write("<html><body>\n" + "\n".join(zeilen) + "\n</body></html>\n")
    print(f"{os.path.basename(pfad)}: {len(zeilen)} Creator")
