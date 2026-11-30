# Verbucht eine Backstage-Pruefung: liest die Ausnahmeliste (pruefung_JJJJMMTT.txt,
# Format handle|art|grund|anzeigename, Tranchen mit "#T175" getrennt) und die
# noch offenen Tranchen-Dateien. Alles, was in der Ausnahmeliste NICHT steht,
# war "Region nicht unterstuetzt".
#
# Schreibt: geprueft.txt (alle), nicht_einladbar.txt (handle;grund),
#           tranche_status_sync.sql (Status + Anzeigename fuer emu.kandidaten)
# Loescht:  tranchen\tranche_NN.txt und die Desktop-Kopien.
import os, sys, glob, re

BASIS = os.path.dirname(os.path.abspath(__file__))
TRANCHEN = os.path.join(BASIS, "tranchen")
DESKTOP = r"C:\Users\ES-SmartCargo\OneDrive - Logix GmbH\Desktop\EMU Live Agentur\Recruiting\Tranchen"

quelle = sys.argv[1] if len(sys.argv) > 1 else max(
    glob.glob(os.path.join(BASIS, "pruefung_*.txt")), key=os.path.getmtime)

# Ausnahmen einlesen
ausnahmen = {}
for z in open(quelle, encoding="utf-8"):
    z = z.rstrip("\n")
    if not z.strip() or z.startswith("#"):
        continue
    teile = z.split("|")
    while len(teile) < 4:
        teile.append("")
    ausnahmen[teile[0].strip().lower()] = (teile[1].strip(), teile[2].strip(), teile[3].strip())

dateien = sorted(glob.glob(os.path.join(TRANCHEN, "tranche_*.txt")))
alle, einladbar, premium, nicht = [], [], [], []
namen = {}
for pfad in dateien:
    for z in open(pfad, encoding="utf-8"):
        h = z.strip()
        if not h or h.startswith("#"):
            continue
        alle.append(h)
        art, grund, anzeige = ausnahmen.get(h.lower(), ("n", "region", ""))
        if anzeige:
            namen[h] = anzeige
        if art == "j":
            einladbar.append(h)
        elif art == "p":
            premium.append(h)
        else:
            nicht.append((h, grund or "region"))

def anhaengen(pfad, zeilen):
    vorher = ""
    if os.path.exists(pfad):
        vorher = open(pfad, encoding="utf-8").read()
    trenner = "" if (not vorher or vorher.endswith("\n")) else "\n"
    with open(pfad, "a", encoding="utf-8") as f:
        f.write(trenner + "\n".join(zeilen) + "\n")

anhaengen(os.path.join(BASIS, "geprueft.txt"), alle)
anhaengen(os.path.join(BASIS, "nicht_einladbar.txt"), [f"{h};{g}" for h, g in nicht])

def liste(handles):
    return ",".join("'" + h.replace("'", "''") + "'" for h in handles)

sql = []
if einladbar:
    sql.append("UPDATE emu.kandidaten SET status='einladbar', einstufung='regular' "
               f"WHERE handle IN ({liste(einladbar)}) AND status='neu';")
if premium:
    sql.append("UPDATE emu.kandidaten SET status='premium_ohne_kontingent', einstufung='premium' "
               f"WHERE handle IN ({liste(premium)}) AND status='neu';")
gruende = {}
for h, g in nicht:
    gruende.setdefault(g, []).append(h)
for g, hs in sorted(gruende.items()):
    sql.append(f"UPDATE emu.kandidaten SET status='nicht_einladbar', ablehnungsgrund='{g}' "
               f"WHERE handle IN ({liste(hs)}) AND status='neu';")
for h, n in sorted(namen.items()):
    sql.append("UPDATE emu.kandidaten SET anzeigename='" + n.replace("'", "''") + "' "
               "WHERE handle='" + h.replace("'", "''") + "' AND coalesce(anzeigename,'')='';")
with open(os.path.join(BASIS, "tranche_status_sync.sql"), "w", encoding="utf-8") as f:
    f.write("\n".join(sql) + "\n")

geloescht = 0
for pfad in dateien:
    os.remove(pfad)
    geloescht += 1
    kopie = os.path.join(DESKTOP, os.path.basename(pfad))
    if os.path.exists(kopie):
        os.remove(kopie)

print(f"{len(alle)} Handles verbucht: {len(einladbar)} einladbar, {len(premium)} premium, "
      f"{len(nicht)} nicht einladbar")
for g, hs in sorted(gruende.items(), key=lambda x: -len(x[1])):
    print(f"   {len(hs):3d}x {g}")
print(f"{geloescht} Tranchen-Dateien geloescht; {len(sql)} SQL-Anweisungen -> tranche_status_sync.sql")
