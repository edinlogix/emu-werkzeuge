import json, os, sys, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
e = json.load(open(os.path.join(BASIS, "sweep_ergebnis_20260921.json"), encoding="utf-8"))

alle = e["einladbar"] + e["premium"] + [h for h, _ in e["nicht"]]
with open(os.path.join(BASIS, "geprueft.txt"), "a", encoding="utf-8") as f:
    for h in alle:
        f.write(h + "\n")
print(f"geprueft.txt: +{len(alle)}")

with open(os.path.join(BASIS, "nicht_einladbar.txt"), "a", encoding="utf-8") as f:
    for h, g in e["nicht"]:
        f.write(f"{h};{g}\n")
    for h in e["premium"]:
        f.write(f"{h};premium_ohne_kontingent\n")
print(f"nicht_einladbar.txt: +{len(e['nicht']) + len(e['premium'])}")

DESKTOP = r"C:\Users\ES-SmartCargo\Desktop\EMU Live Agentur\Recruiting\Tranchen"
weg = 0
for p in glob.glob(os.path.join(BASIS, "tranchen", "tranche_*.txt")):
    d = os.path.join(DESKTOP, os.path.basename(p))
    if os.path.exists(d):
        os.remove(d); weg += 1
    os.remove(p)
print(f"Tranchen geloescht: {len(glob.glob(os.path.join(BASIS,'tranchen','tranche_*.txt')))} verbleibend, Desktop-Kopien entfernt: {weg}")
