# Verbucht das Ergebnis der Backstage-Pruefung aus sweep_ergebnis.json:
#   - geprueft.txt / nicht_einladbar.txt fortschreiben
#   - Status-SQL fuer emu.kandidaten schreiben
#   - geprüfte Tranchen loeschen (lokal + Desktop-Kopie)
import json, os, sys, glob

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
DESKTOP = r"C:\Users\ES-SmartCargo\OneDrive - Logix GmbH\Desktop\EMU Live Agentur\Recruiting\Tranchen"

erg = json.load(open(os.path.join(BASIS, "sweep_ergebnis.json"), encoding="utf-8"))
GRUENDE = ["andere_agentur", "einladung_laeuft", "mehrere_konten",
           "konto_risiko", "live_leistung"]

einladbar = erg["einladbar"]
premium = erg["premium"]
alle_geprueft = [h for h, _ in einladbar] + [h for h, _ in premium]
nicht_einladbar = []
for grund in GRUENDE:
    for h in erg[grund]:
        nicht_einladbar.append((h, grund))
        alle_geprueft.append(h)

# Gegenprobe: alle Handles aus den Tranchen-Dateien muessen vorkommen
aus_tranchen = []
for pfad in sorted(glob.glob(os.path.join(BASIS, "tranchen", "tranche_*.txt"))):
    aus_tranchen += [z.strip() for z in open(pfad, encoding="utf-8") if z.strip()]
fehlend = [h for h in aus_tranchen if h not in set(alle_geprueft)]
zuviel = [h for h in alle_geprueft if h not in set(aus_tranchen)]
print(f"Tranchen: {len(aus_tranchen)}  geprueft: {len(alle_geprueft)}")
if fehlend or zuviel:
    print(f"  ABBRUCH – fehlend: {fehlend}  unbekannt: {zuviel}")
    sys.exit(1)

# 1) geprueft.txt
with open(os.path.join(BASIS, "geprueft.txt"), "a", encoding="utf-8") as f:
    for h in alle_geprueft:
        f.write(h + "\n")
print(f"geprueft.txt: +{len(alle_geprueft)}")

# 2) nicht_einladbar.txt (Premium zaehlt als premium_ohne_kontingent)
with open(os.path.join(BASIS, "nicht_einladbar.txt"), "a", encoding="utf-8") as f:
    for h, grund in nicht_einladbar:
        f.write(f"{h};{grund}\n")
    for h, _ in premium:
        f.write(f"{h};premium_ohne_kontingent\n")
print(f"nicht_einladbar.txt: +{len(nicht_einladbar) + len(premium)}")


def q(s):
    return "'" + s.replace("'", "''") + "'"


# 3) Status-SQL
teile = ["-- EMU Liga-Sweep 18.09.2026 – Backstage-Pruefung Tranchen 302–310", ""]
teile.append("UPDATE emu.kandidaten SET status='einladbar', einstufung='regular', "
             "geprueft_am=now() WHERE handle IN ("
             + ", ".join(q(h) for h, _ in einladbar) + ") AND status='neu';")
teile.append("")
teile.append("UPDATE emu.kandidaten SET status='premium_ohne_kontingent', einstufung='premium', "
             "geprueft_am=now() WHERE handle IN ("
             + ", ".join(q(h) for h, _ in premium) + ") AND status='neu';")
teile.append("")
for grund in GRUENDE:
    if not erg[grund]:
        continue
    teile.append(f"UPDATE emu.kandidaten SET status='nicht_einladbar', ablehnungsgrund={q(grund)}, "
                 "geprueft_am=now() WHERE handle IN ("
                 + ", ".join(q(h) for h in erg[grund]) + ") AND status='neu';")
    teile.append("")
teile.append("-- Anzeigenamen nachtragen")
for h, name in einladbar + premium:
    if name:
        teile.append(f"UPDATE emu.kandidaten SET anzeigename={q(name)} "
                     f"WHERE handle={q(h)} AND coalesce(anzeigename,'')='';")

ziel = os.path.join(BASIS, "tranche_status_sync.sql")
open(ziel, "w", encoding="utf-8").write("\n".join(teile) + "\n")
print(f"SQL geschrieben: {os.path.basename(ziel)}")

# 4) Tranchen loeschen (lokal + Desktop)
weg = 0
for pfad in glob.glob(os.path.join(BASIS, "tranchen", "tranche_*.txt")):
    name = os.path.basename(pfad)
    os.remove(pfad)
    weg += 1
    kopie = os.path.join(DESKTOP, name)
    if os.path.exists(kopie):
        os.remove(kopie)
print(f"{weg} Tranchen-Dateien geloescht")

print(f"\nEINLADBAR (regular): {len(einladbar)}   Premium: {len(premium)}")
for grund in GRUENDE:
    print(f"  {grund}: {len(erg[grund])}")
