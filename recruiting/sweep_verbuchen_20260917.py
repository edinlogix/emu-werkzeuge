# -*- coding: utf-8 -*-
"""Verbucht die Backstage-Pruefung des Liga-Sweeps vom 17.09.2026:
Abgleich mit den Tranchen, geprueft.txt / nicht_einladbar.txt fortschreiben,
Tranchen-Dateien (inkl. Desktop-Kopie) loeschen und die Status-SQL schreiben."""
import os, glob, datetime

BASIS = os.path.dirname(os.path.abspath(__file__))
DESKTOP = r"C:\Users\ES-SmartCargo\Desktop\EMU Live Agentur\Recruiting\Tranchen"
HEUTE = "17.09.2026"

GRUND = {
    "reg":   (None, "regular"),
    "prem":  ("premium_ohne_kontingent", "premium"),
    "netz":  ("bereits_beigetreten", None),
    "multi": ("mehrere_konten", None),
    "risk":  ("kontorisiko", None),
    "perf":  ("live_leistung", None),
    "prog":  ("einladung_laeuft", None),
}

# ---- 1. Pruefergebnis lesen ----
ergebnis = {}
for z in open(os.path.join(BASIS, "sweep_pruefung_20260917.txt"), encoding="utf-8"):
    z = z.strip()
    if not z or z.startswith("#"):
        continue
    handle, kat, name = (z.split(";", 2) + ["", ""])[:3]
    ergebnis[handle] = (kat, name)
print(f"Pruefergebnis: {len(ergebnis)} Handles")

# ---- 2. Gegen die Tranchen pruefen ----
tranchen = sorted(glob.glob(os.path.join(BASIS, "tranchen", "tranche_*.txt")))
in_tranchen = []
for pfad in tranchen:
    for z in open(pfad, encoding="utf-8"):
        if z.strip():
            in_tranchen.append(z.strip())
fehlt = [h for h in in_tranchen if h not in ergebnis]
extra = [h for h in ergebnis if h not in in_tranchen]
print(f"Tranchen: {len(tranchen)} Dateien, {len(in_tranchen)} Handles")
if fehlt:
    print("  ! ungeprueft geblieben:", fehlt)
if extra:
    print("  ! nicht in den Tranchen:", extra)
if fehlt or extra:
    raise SystemExit("ABBRUCH – Abgleich stimmt nicht, nichts verbucht.")

# ---- 3. geprueft.txt / nicht_einladbar.txt fortschreiben ----
with open(os.path.join(BASIS, "geprueft.txt"), "a", encoding="utf-8") as f:
    for h in in_tranchen:
        f.write(h + "\n")

abgelehnt = [(h, GRUND[k][0]) for h, (k, _) in ergebnis.items() if GRUND[k][0]]
with open(os.path.join(BASIS, "nicht_einladbar.txt"), "a", encoding="utf-8") as f:
    f.write(f"# --- Liga-Sweep {HEUTE}, Tranchen 294-302 "
            f"({len(in_tranchen)} geprueft, "
            f"{sum(1 for k,_ in ergebnis.values() if k=='reg')} Regular einladbar, "
            f"{sum(1 for k,_ in ergebnis.values() if k=='prem')} Premium ohne Kontingent) ---\n")
    for h, g in abgelehnt:
        f.write(f"{h};{g}\n")
print(f"geprueft.txt +{len(in_tranchen)}, nicht_einladbar.txt +{len(abgelehnt)}")

# ---- 4. Status-SQL schreiben ----
def liste(kat):
    return [h for h, (k, _) in ergebnis.items() if k == kat]

def zitat(werte):
    return ",".join("'" + w.replace("'", "''") + "'" for w in werte)

teile = []
einladbar = liste("reg")
if einladbar:
    teile.append("UPDATE emu.kandidaten SET status='einladbar', einstufung='regular' "
                 f"WHERE handle IN ({zitat(einladbar)}) AND status='neu';")
premium = liste("prem")
if premium:
    teile.append("UPDATE emu.kandidaten SET status='premium_ohne_kontingent', einstufung='premium' "
                 f"WHERE handle IN ({zitat(premium)}) AND status='neu';")
for kat in ("netz", "multi", "risk", "perf", "prog"):
    hs = liste(kat)
    if hs:
        teile.append(f"UPDATE emu.kandidaten SET status='nicht_einladbar', "
                     f"ablehnungsgrund='{GRUND[kat][0]}' "
                     f"WHERE handle IN ({zitat(hs)}) AND status='neu';")
for h, (k, name) in ergebnis.items():
    if name:
        teile.append("UPDATE emu.kandidaten SET anzeigename='%s' WHERE handle='%s' "
                     "AND coalesce(anzeigename,'')='';"
                     % (name.replace("'", "''"), h.replace("'", "''")))

ziel = os.path.join(BASIS, "tranche_status_sync.sql")
open(ziel, "w", encoding="utf-8").write("\n".join(teile) + "\n")
print(f"tranche_status_sync.sql geschrieben ({len(teile)} Anweisungen)")

# ---- 5. Tranchen loeschen (lokal + Desktop) ----
weg = 0
for pfad in tranchen:
    os.remove(pfad)
    weg += 1
    kopie = os.path.join(DESKTOP, os.path.basename(pfad))
    if os.path.exists(kopie):
        os.remove(kopie)
        weg += 1
print(f"{weg} Tranchen-Datei(en) geloescht")

print("\nVerteilung:")
for kat in ("reg", "prem", "netz", "multi", "risk", "perf", "prog"):
    print(f"  {kat:6s} {len(liste(kat)):3d}")
