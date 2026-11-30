# Wandelt sweep_raw.txt (Liga-Marker + "handle|feld|feld|...") in
# "League XX TikTok Serbia.html"-Dateien fuer tikleap_import.py um.
import os, html

BASIS = os.path.dirname(os.path.abspath(__file__))
EXPORTE = os.path.join(BASIS, "tikleap_exporte")
os.makedirs(EXPORTE, exist_ok=True)

ligen = {}
liga = None
for zeile in open(os.path.join(BASIS, "sweep_raw.txt"), encoding="utf-8"):
    z = zeile.strip()
    if not z:
        continue
    if z.startswith("## "):
        liga = z[3:].strip().upper()
        ligen[liga] = []
        continue
    teile = z.split("|")
    handle, felder = teile[0], teile[1:]
    if not handle or not liga:
        continue
    ligen[liga].append((handle, felder))

for liga, eintraege in ligen.items():
    zeilen = []
    for handle, felder in eintraege:
        spans = "".join(f"<span>{html.escape(f)}</span>" for f in felder)
        zeilen.append(f'<a class="ranklist-table-row" '
                      f'href="https://www.tikleap.com/profile/{html.escape(handle)}">{spans}</a>')
    pfad = os.path.join(EXPORTE, f"League {liga} TikTok Serbia.html")
    with open(pfad, "w", encoding="utf-8") as f:
        f.write("<html><body>\n" + "\n".join(zeilen) + "\n</body></html>\n")
    print(f"{os.path.basename(pfad)}  {len(eintraege)} Zeilen")
