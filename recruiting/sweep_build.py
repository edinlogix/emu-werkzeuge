# Baut aus den kompakten Sweep-Rohdateien (sweep_raw\*.txt) die HTML-Exporte,
# die tikleap_import.py erwartet ("League D1 TikTok Serbia.html").
import os, html, glob

BASIS = os.path.dirname(os.path.abspath(__file__))
ROH = os.path.join(BASIS, "sweep_raw")
ZIEL = os.path.join(BASIS, "tikleap_exporte")

os.makedirs(ZIEL, exist_ok=True)
gebaut = 0
for pfad in sorted(glob.glob(os.path.join(ROH, "*.txt"))):
    liga = os.path.splitext(os.path.basename(pfad))[0].upper()
    zeilen = []
    for z in open(pfad, encoding="utf-8"):
        z = z.rstrip("\n")
        if not z.strip():
            continue
        t = z.split("|")
        if len(t) < 6:
            print(f"  ! {liga}: Zeile uebersprungen -> {z[:60]}")
            continue
        rang, handle, name, eur, rev, dia = t[0], t[1], t[2], t[3], t[4], t[5]
        felder = "".join(f"<span>{html.escape(w)}</span>"
                         for w in (rang, name, eur, rev, dia))
        zeilen.append(f'<a class="ranklist-table-row" '
                      f'href="https://www.tikleap.com/profile/{html.escape(handle)}">'
                      f'{felder}</a>')
    ziel = os.path.join(ZIEL, f"League {liga} TikTok Serbia.html")
    with open(ziel, "w", encoding="utf-8") as f:
        f.write("<html><body>\n" + "\n".join(zeilen) + "\n</body></html>\n")
    print(f"  {os.path.basename(ziel):38s} {len(zeilen):3d} Zeilen")
    gebaut += 1
print(f"\n{gebaut} Liga-Dateien gebaut.")
