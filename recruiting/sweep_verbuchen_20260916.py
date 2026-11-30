# Verbucht die Backstage-Pruefung vom 16.09.2026:
#  - geprueft.txt / nicht_einladbar.txt fortschreiben
#  - Tranchen-Dateien (lokal + Desktop-Kopie) loeschen
#  - Status-SQL fuer emu.kandidaten schreiben
import json, os, glob

BASIS = os.path.dirname(os.path.abspath(__file__))
DESKTOP = r"C:\Users\ES-SmartCargo\Desktop\EMU Live Agentur\Recruiting\Tranchen"
d = json.load(open(os.path.join(BASIS, "sweep_pruefung_20260916.json"), encoding="utf-8"))

reg   = d["einladbar_regular"]
prem  = d["premium_ohne_kontingent"]
nicht = d["nicht_einladbar"]
alle  = list(reg) + list(prem) + list(nicht)
print(f"regular {len(reg)}  premium {len(prem)}  nicht {len(nicht)}  gesamt {len(alle)}")

# 1) geprueft.txt
with open(os.path.join(BASIS, "geprueft.txt"), "a", encoding="utf-8") as f:
    for h in alle:
        f.write(h + "\n")

# 2) nicht_einladbar.txt
with open(os.path.join(BASIS, "nicht_einladbar.txt"), "a", encoding="utf-8") as f:
    for h, grund in nicht.items():
        f.write(f"{h};{grund}\n")

# 3) Tranchen loeschen (lokal + Desktop)
weg = 0
for pfad in glob.glob(os.path.join(BASIS, "tranchen", "tranche_*.txt")):
    os.remove(pfad); weg += 1
if os.path.isdir(DESKTOP):
    for pfad in glob.glob(os.path.join(DESKTOP, "tranche_*.txt")):
        os.remove(pfad); weg += 1
print(f"{weg} Tranchen-Dateien geloescht")

# 4) Status-SQL
def liste(handles):
    return ", ".join("'" + h.replace("'", "''") + "'" for h in handles)

teile = ["-- EMU Liga-Sweep 16.09.2026 - Status-Updates emu.kandidaten"]
teile.append(
    "UPDATE emu.kandidaten SET status='einladbar', einstufung='regular'\n"
    f"WHERE handle IN ({liste(reg)}) AND status='neu';")
teile.append(
    "UPDATE emu.kandidaten SET status='premium_ohne_kontingent', einstufung='premium'\n"
    f"WHERE handle IN ({liste(prem)}) AND status='neu';")
for grund in sorted(set(nicht.values())):
    hs = [h for h, g in nicht.items() if g == grund]
    teile.append(
        f"UPDATE emu.kandidaten SET status='nicht_einladbar', ablehnungsgrund='{grund}'\n"
        f"WHERE handle IN ({liste(hs)}) AND status='neu';")
# Anzeigenamen
for h, name in list(reg.items()) + list(prem.items()):
    if not name:
        continue
    teile.append("UPDATE emu.kandidaten SET anzeigename='{}' WHERE handle='{}' "
                 "AND coalesce(anzeigename,'')='';".format(
                     name.replace("'", "''"), h.replace("'", "''")))
teile.append("SELECT status, count(*) FROM emu.kandidaten GROUP BY status ORDER BY status;")
teile.append("SELECT count(*) AS noch_ungeprueft FROM emu.kandidaten "
             "WHERE status='neu' AND tranche IS NOT NULL;")

ziel = os.path.join(BASIS, "tranche_status_sync.sql")
open(ziel, "w", encoding="utf-8").write("\n\n".join(teile) + "\n")
print("-> " + ziel)
