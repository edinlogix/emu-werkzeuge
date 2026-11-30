import json, glob, os, sys, datetime
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
PRUEF = os.path.join(BASIS, "sweep_pruef_20260921")

GRUND = {
    "Not found": "nicht_gefunden",
    "Unsupported region": "region",
    "Ineligible | In another Creator Network": "andere_agentur",
    "Ineligible | Multiple account risk": "mehrere_konten",
    "Ineligible | Account risk requirements not met": "konto_risiko",
    "Ineligible | Invitation in progress": "einladung_laeuft",
    "Ineligible | LIVE performance requirements not met": "live_leistung",
    "Ineligible | Profile requirements not met": "profil_anforderungen",
}

einladbar, premium, nicht = [], [], []
namen = {}
alle = []
for p in sorted(glob.glob(os.path.join(PRUEF, "t*.json"))):
    d = json.load(open(p, encoding="utf-8"))
    rows = d["rows"] if isinstance(d, dict) else d
    for h, status, art, name in rows:
        alle.append(h)
        if name and name != "Name":
            namen[h] = name
        if status == "Available" and art == "Regular":
            einladbar.append(h)
        elif status == "Available" and art == "Premium":
            premium.append(h)
        else:
            g = GRUND.get(status)
            if g is None:
                print("UNBEKANNTER STATUS:", h, repr(status)); sys.exit(1)
            nicht.append((h, g))

print(f"geprueft gesamt: {len(alle)}  (einladbar {len(einladbar)}, premium {len(premium)}, nicht einladbar {len(nicht)})")
import collections
print("Gruende:", dict(collections.Counter(g for _, g in nicht)))

# Gegenprobe: stimmen die geprueften Handles mit den Tranchen ueberein?
tranche = []
for p in sorted(glob.glob(os.path.join(BASIS, "tranchen", "tranche_*.txt"))):
    tranche += [z.strip() for z in open(p, encoding="utf-8") if z.strip()]
print(f"Tranchen-Handles: {len(tranche)}")
fehlt = set(tranche) - set(alle)
zuviel = set(alle) - set(tranche)
print("in Tranche, aber nicht geprueft:", sorted(fehlt) or "keine")
print("geprueft, aber nicht in Tranche:", sorted(zuviel) or "keine")

json.dump({"einladbar": einladbar, "premium": premium, "nicht": nicht, "namen": namen},
          open(os.path.join(BASIS, "sweep_ergebnis_20260921.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
