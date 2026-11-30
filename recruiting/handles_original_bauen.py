# Baut handles_original.json: Skript-Handle -> echter TikTok-/Backstage-Handle.
#
# HINTERGRUND: tikleap_import.py strippt fuehrende/anhaengende Punkte und
# Unterstriche (_x_ -> x). In tikleap_bestand.json steht daher teils ein Handle,
# den es auf TikTok nicht gibt. Die archivierten Liga-Exporte in
# tikleap_exporte\verarbeitet\ enthalten dagegen im href den ECHTEN Handle.
import json, os, re, glob, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))


def skript_handle(h):
    """Gleiche Normalisierung wie tikleap_import.py."""
    return re.sub(r'[^\w\.\-]', "", h).strip("._-")


kandidaten = {}   # skript -> {original: anzahl Vorkommen}
muster = re.compile(r'/profile/([^"\']+)["\']')
dateien = sorted(glob.glob(os.path.join(BASIS, "tikleap_exporte", "verarbeitet", "*.html")))
for pfad in dateien:
    try:
        text = open(pfad, encoding="utf-8", errors="ignore").read()
    except OSError:
        continue
    for h in muster.findall(text):
        s = skript_handle(h)
        if s:
            kandidaten.setdefault(s, {})
            kandidaten[s][h] = kandidaten[s].get(h, 0) + 1

# Nur echte Abweichungen speichern; bei mehreren Kandidaten den haeufigsten nehmen
karte, mehrdeutig = {}, []
for s, treffer in kandidaten.items():
    if len(treffer) > 1:
        mehrdeutig.append((s, sorted(treffer, key=lambda x: -treffer[x])))
    best = max(treffer, key=lambda x: treffer[x])
    if best != s:
        karte[s] = best

with open(os.path.join(BASIS, "handles_original.json"), "w", encoding="utf-8") as f:
    json.dump(karte, f, ensure_ascii=False, indent=1, sort_keys=True)

bestand = json.load(open(os.path.join(BASIS, "tikleap_bestand.json"), encoding="utf-8"))
betroffen = [k for k in bestand if k in karte]
ohne = [k for k in bestand if k != skript_handle(k)]
print(f"{len(dateien)} archivierte Exporte gelesen, {len(kandidaten)} Handles gesehen")
print(f"{len(karte)} Abweichungen -> handles_original.json")
print(f"davon im Bestand: {len(betroffen)}")
fehlt = [k for k in bestand if k not in kandidaten]
print(f"Bestands-Handles ohne Export-Nachweis: {len(fehlt)}")
if mehrdeutig:
    print(f"\n{len(mehrdeutig)} mehrdeutige Faelle (haeufigster gewinnt):")
    for s, v in mehrdeutig[:15]:
        print(f"  {s}: {v}")
