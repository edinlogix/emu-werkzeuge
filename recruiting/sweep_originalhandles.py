# Ordnet den (evtl. gestrippten) Skript-Handles aus tranchen\ die ORIGINAL-
# Schreibweise aus den Tikleap-Extraktionen (sweep_*.json) zu.
# Schreibt je Tranche >= 32 eine Datei backstage\tranche_NN_original.txt
# und eine Gesamtliste der Abweichungen.
import glob, json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(BASIS, "backstage")
os.makedirs(ZIEL, exist_ok=True)

LIGEN = ["c1", "c2", "c3", "c4", "c5", "d1", "d2", "d3", "d5"]
original = {}
for liga in LIGEN:
    pfad = os.path.join(BASIS, f"sweep_{liga}.json")
    if not os.path.exists(pfad):
        continue
    for e in json.load(open(pfad, encoding="utf-8")):
        h = (e.get("h") or "").strip()
        if not h:
            continue
        kern = re.sub(r'[^\w.\-]', "", h).strip("._-").lower()
        original.setdefault(kern, h)

abweichungen = []
for pfad in sorted(glob.glob(os.path.join(BASIS, "tranchen", "tranche_*.txt"))):
    nr = int(re.search(r'tranche_(\d+)', pfad).group(1))
    if nr < 32:
        continue
    handles = [z.strip() for z in open(pfad, encoding="utf-8") if z.strip()]
    zeilen = []
    for h in handles:
        orig = original.get(h.lower(), h)
        zeilen.append(orig)
        if orig != h:
            abweichungen.append(f"{h}\t{orig}")
    with open(os.path.join(ZIEL, f"tranche_{nr}_original.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(zeilen) + "\n")
    print(f"tranche_{nr}: {len(zeilen)} Handles")

with open(os.path.join(ZIEL, "abweichungen.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(abweichungen) + "\n")
print(f"\n{len(abweichungen)} Handles weichen vom Original ab -> backstage\\abweichungen.txt")
