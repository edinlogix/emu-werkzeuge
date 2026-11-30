# Verbucht die Backstage-Prüfung vom 09.09.2026:
#  - alle geprüften Handles an geprueft.txt
#  - Nicht-Einladbare als "handle;grund" an nicht_einladbar.txt
#  - Tranchen-Dateien (lokal + Desktop-Kopie) löschen
#  - Status-SQL nach tranche_status_sync.sql schreiben
import os, json, glob

BASIS = os.path.dirname(os.path.abspath(__file__))
DESKTOP_TRANCHEN = r"C:\Users\ES-SmartCargo\Desktop\EMU Live Agentur\Recruiting\Tranchen"

d = json.load(open(os.path.join(BASIS, "sweep_pruefung_20260909.json"), encoding="utf-8"))
einladbar, premium = d["einladbar"], d["premium"]
gruende = {g: d[g] for g in
           ("andere_agentur", "bereits_beigetreten", "mehrere_konten", "anderer_grund", "region")}

alle = list(einladbar) + list(premium) + [h for v in gruende.values() for h in v]
print(f"geprüft gesamt: {len(alle)}  (einladbar {len(einladbar)}, premium {len(premium)}, "
      f"nicht einladbar {sum(len(v) for v in gruende.values())})")
assert len(set(alle)) == len(alle), "Doppelte Handles!"

# --- geprueft.txt
p = os.path.join(BASIS, "geprueft.txt")
vorher = set(z.strip() for z in open(p, encoding="utf-8") if z.strip())
with open(p, "a", encoding="utf-8") as f:
    for h in alle:
        if h not in vorher:
            f.write(h + "\n")
print(f"geprueft.txt: {len(vorher)} -> {len(vorher | set(alle))}")

# --- nicht_einladbar.txt
p = os.path.join(BASIS, "nicht_einladbar.txt")
with open(p, "a", encoding="utf-8") as f:
    for grund, handles in gruende.items():
        for h in handles:
            f.write(f"{h};{grund}\n")
    for h in premium:
        f.write(f"{h};premium_ohne_kontingent\n")

# --- Tranchen löschen
weg = 0
for ordner in (os.path.join(BASIS, "tranchen"), DESKTOP_TRANCHEN):
    for datei in glob.glob(os.path.join(ordner, "tranche_2*.txt")):
        os.remove(datei); weg += 1
print(f"{weg} Tranchen-Dateien gelöscht")

# --- Status-SQL
def liste(hs):
    return ",".join("'" + h.replace("'", "''") + "'" for h in hs)

teile = []
if einladbar:
    teile.append("UPDATE emu.kandidaten SET status='einladbar', einstufung='regular' "
                 f"WHERE handle IN ({liste(einladbar)}) AND status='neu';")
if premium:
    teile.append("UPDATE emu.kandidaten SET status='premium_ohne_kontingent', einstufung='premium' "
                 f"WHERE handle IN ({liste(premium)}) AND status='neu';")
for grund, handles in gruende.items():
    if handles:
        teile.append(f"UPDATE emu.kandidaten SET status='nicht_einladbar', ablehnungsgrund='{grund}' "
                     f"WHERE handle IN ({liste(handles)}) AND status='neu';")
for h, name in list(einladbar.items()) + list(premium.items()):
    n = name.replace("'", "''")
    teile.append(f"UPDATE emu.kandidaten SET anzeigename='{n}' "
                 f"WHERE handle='{h}' AND coalesce(anzeigename,'')='';")

p = os.path.join(BASIS, "tranche_status_sync.sql")
open(p, "w", encoding="utf-8").write("\n".join(teile) + "\n")
print(f"{len(teile)} SQL-Anweisungen -> {os.path.basename(p)}")
