# Wandelt die kompakte Panel-Extraktion (extrakt_JJJJMMTT.txt, Zeilen
# "handle|diamanten", Ligen mit "#D1" getrennt) in die HTML-Dateien um, die
# tikleap_import.py erwartet: eine Datei je Liga mit ranklist-table-row-Links.
import os, sys, glob, html

BASIS = os.path.dirname(os.path.abspath(__file__))
EXPORTE = os.path.join(BASIS, "tikleap_exporte")

quelle = sys.argv[1] if len(sys.argv) > 1 else max(
    glob.glob(os.path.join(BASIS, "extrakt_*.txt")), key=os.path.getmtime)

ligen, aktuell = {}, None
for zeile in open(quelle, encoding="utf-8"):
    zeile = zeile.strip()
    if not zeile:
        continue
    if zeile.startswith("#"):
        aktuell = zeile[1:].strip().upper()
        ligen[aktuell] = []
    elif aktuell and "|" in zeile:
        ligen[aktuell].append(zeile.split("|", 1))

os.makedirs(EXPORTE, exist_ok=True)
for liga, zeilen in ligen.items():
    reihen = []
    for i, (handle, dia) in enumerate(zeilen, 1):
        reihen.append(
            '<a class="ranklist-table-row" '
            f'href="https://www.tikleap.com/profile/{html.escape(handle)}">'
            f'<span>{i}</span><span>{html.escape(dia)}</span></a>')
    ziel = os.path.join(EXPORTE, f"League {liga} TikTok Serbia.html")
    with open(ziel, "w", encoding="utf-8") as f:
        f.write("<html><body>\n" + "\n".join(reihen) + "\n</body></html>\n")
    print(f"{os.path.basename(ziel):40s} {len(reihen):3d} Zeilen")
