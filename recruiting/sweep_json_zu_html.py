# Wandelt die sweep_extract_<liga>.json-Dateien (Liste aus {"h":handle,"f":[felder]})
# in die HTML-Dateien um, die tikleap_import.py erwartet.
import os, glob, json, html

BASIS = os.path.dirname(os.path.abspath(__file__))
EXPORTE = os.path.join(BASIS, "tikleap_exporte")
os.makedirs(EXPORTE, exist_ok=True)

for quelle in sorted(glob.glob(os.path.join(BASIS, "sweep_extract_*.json"))):
    liga = os.path.basename(quelle).split("_")[-1].split(".")[0].upper()
    daten = json.load(open(quelle, encoding="utf-8"))
    reihen = []
    for eintrag in daten:
        spans = "".join(f"<span>{html.escape(f)}</span>" for f in eintrag["f"])
        reihen.append(
            '<a class="ranklist-table-row" '
            f'href="https://www.tikleap.com/profile/{html.escape(eintrag["h"])}">'
            f'{spans}</a>')
    ziel = os.path.join(EXPORTE, f"League {liga} TikTok Serbia.html")
    with open(ziel, "w", encoding="utf-8") as f:
        f.write("<html><body>\n" + "\n".join(reihen) + "\n</body></html>\n")
    print(f"{os.path.basename(ziel):40s} {len(reihen):3d} Zeilen")
