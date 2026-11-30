# Baut aus kompakten Pipe-Dateien (handle|rang|eur|dia) die Liga-HTML-Dateien
# im Format, das tikleap_import.py erwartet.
import os, sys, glob, html

BASIS = os.path.dirname(os.path.abspath(__file__))
ROH = os.path.join(BASIS, "sweep_roh")
ZIEL = os.path.join(BASIS, "tikleap_exporte")

os.makedirs(ZIEL, exist_ok=True)

for pfad in sorted(glob.glob(os.path.join(ROH, "*.pipe"))):
    liga = os.path.splitext(os.path.basename(pfad))[0].upper()
    zeilen = []
    for z in open(pfad, encoding="utf-8"):
        z = z.rstrip("\n")
        if not z.strip():
            continue
        teile = z.split("|")
        if len(teile) < 4:
            continue
        handle, rang, eur, dia = teile[0], teile[1], teile[2], teile[3]
        spans = "".join("<span>%s</span>" % html.escape(t)
                        for t in (rang, "@" + handle, eur, dia))
        zeilen.append(
            '<a class="ranklist-table-row" href="https://www.tikleap.com/profile/%s">%s</a>'
            % (html.escape(handle), spans))
    ziel = os.path.join(ZIEL, "League %s TikTok Serbia.html" % liga)
    with open(ziel, "w", encoding="utf-8") as f:
        f.write("<html><body>\n" + "\n".join(zeilen) + "\n</body></html>")
    print("%s -> %d Zeilen" % (os.path.basename(ziel), len(zeilen)))
