# Wandelt eine roh geladene Tikleap-Liga-Seite in das Format um, das
# tikleap_import.py erwartet (<a class="ranklist-table-row" href="...">...)
import re, os, sys, html
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROW = re.compile(r'<a\b([^>]*\bclass="[^"]*ranklist-table-row[^"]*"[^>]*)>(.*?)</a>', re.S | re.I)
HREF = re.compile(r'href="([^"]*)"', re.I)

def felder(inhalt):
    t = re.sub(r'<(script|style|svg)\b[^>]*>.*?</\1>', " ", inhalt, flags=re.S | re.I)
    t = re.sub(r'<[^>]+>', "\n", t)
    t = html.unescape(t)
    return [x.strip() for x in t.split("\n") if x.strip()]

def konvertiere(pfad_roh, pfad_ziel):
    roh = open(pfad_roh, encoding="utf-8", errors="replace").read()
    zeilen = []
    for m in ROW.finditer(roh):
        attrs, inhalt = m.group(1), m.group(2)
        hm = HREF.search(attrs)
        if not hm or "/profile/" not in hm.group(1):
            continue
        handle = hm.group(1).split("/profile/")[1].split("?")[0].split("#")[0].rstrip("/")
        f = felder(inhalt)
        # quote=False: Anfuehrungszeichen im Anzeigenamen sollen nicht als
        # &quot; im spaeteren Anzeigenamen landen (tikleap_import unescaped nicht).
        spans = "".join("<span>" + html.escape(x, quote=False) + "</span>" for x in f)
        zeilen.append('<a class="ranklist-table-row" href="https://www.tikleap.com/profile/'
                      + html.escape(handle, quote=True) + '">' + spans + '</a>')
    open(pfad_ziel, "w", encoding="utf-8").write(
        "<html><body>\n" + "\n".join(zeilen) + "\n</body></html>")
    return len(zeilen)

if __name__ == "__main__":
    for p in sys.argv[1:]:
        n = konvertiere(p, p)
        print(f"{os.path.basename(p)}: {n} Zeilen")
