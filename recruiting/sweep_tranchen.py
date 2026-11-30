# Gibt die neuen Tranchen (NN >= 32) aus und ordnet jedem Skript-Handle
# das ORIGINAL-Handle zu (Skript strippt fuehrende/anhaengende Punkte und
# Unterstriche). Quelle: die heute archivierten Liga-HTML-Dateien.
import os, re, glob, datetime

BASIS = os.path.dirname(os.path.abspath(__file__))
heute = datetime.date.today().strftime("%Y%m%d")

original = {}
for pfad in glob.glob(os.path.join(BASIS, "tikleap_exporte", "verarbeitet",
                                   f"{heute}_*.html")):
    h = open(pfad, encoding="utf-8", errors="replace").read()
    for m in re.finditer(r'/profile/([\w.\-]{2,30})"', h):
        roh = m.group(1)
        kern = re.sub(r'[^\w.\-]', "", roh).strip("._-").lower()
        if kern and kern != roh.lower():
            original[kern] = roh

print(f"# {len(original)} gestrippte Handles erkannt\n")

for pfad in sorted(glob.glob(os.path.join(BASIS, "tranchen", "tranche_*.txt")),
                   key=lambda p: int(re.search(r'(\d+)', os.path.basename(p)).group(1))):
    nr = int(re.search(r'(\d+)', os.path.basename(pfad)).group(1))
    if nr < 32:
        continue
    handles = [z.strip() for z in open(pfad, encoding="utf-8") if z.strip()]
    abw = [(h, original[h.lower()]) for h in handles if h.lower() in original]
    print(f"### tranche_{nr:02d}  ({len(handles)} Handles, {len(abw)} gestrippt)")
    # Zum Einfuegen in Backstage: alles mit ORIGINAL-Schreibweise
    print("\n".join(original.get(h.lower(), h) for h in handles))
    if abw:
        print("  Abweichungen (Skript -> Backstage): " +
              ", ".join(f"{s}->{o}" for s, o in abw))
    print()
