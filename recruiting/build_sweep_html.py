import json, glob, os, html
BASIS = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(BASIS, "tikleap_exporte")
for pfad in sorted(glob.glob(os.path.join(BASIS, "sweep_raw_*.json"))):
    liga = os.path.basename(pfad).replace("sweep_raw_", "").replace(".json", "").upper()
    rows = json.load(open(pfad, encoding="utf-8"))
    teile = ["<html><body>"]
    for r in rows:
        handle = r[0]
        felder = r[1:]
        spans = "".join("<span>%s</span>" % html.escape(str(f)) for f in felder)
        teile.append('<a class="ranklist-table-row" href="https://www.tikleap.com/profile/%s">%s</a>'
                     % (html.escape(handle), spans))
    teile.append("</body></html>")
    ziel = os.path.join(ZIEL, "League %s TikTok Serbia.html" % liga)
    open(ziel, "w", encoding="utf-8").write("\n".join(teile))
    print("%s -> %d Zeilen" % (os.path.basename(ziel), len(rows)))
