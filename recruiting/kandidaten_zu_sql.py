# -*- coding: utf-8 -*-
"""Erzeugt SQL-INSERTs für emu.kandidaten aus dem lokalen Tikleap-Bestand.

Quellen:
  tikleap_bestand.json   – alle gesichteten Creator (Handle -> Metadaten)
  nicht_einladbar.txt    – Handle;Grund  (Backstage-Ablehnungen)
  geprueft.txt           – geprüfte Handles (geprueft ∧ nicht abgelehnt = einladbar)

Einstufung wie in tikleap_import.py: D3/D4/D5 = regular, A1 = zu_gross, sonst premium.
Ausgabe: kandidaten_insert_NN.sql (Batches à 200 Zeilen) für execute_sql.
"""
import json, os

BASIS = os.path.dirname(os.path.abspath(__file__))

def lies_liste(pfad):
    eintraege = {}
    if not os.path.exists(pfad):
        return eintraege
    with open(pfad, encoding="utf-8") as f:
        for zeile in f:
            zeile = zeile.strip()
            if not zeile or zeile.startswith("#"):
                continue
            teile = zeile.split(";")
            handle = teile[0].strip().lstrip("@").lower()
            grund = teile[1].strip() if len(teile) > 1 else None
            eintraege[handle] = grund
    return eintraege

def einstufung(ligen):
    ligen = ligen or []
    if any(l in ("D3", "D4", "D5") for l in ligen):
        return "regular"
    if "A1" in ligen:
        return "zu_gross"
    return "premium"

def sq(wert):
    if wert is None:
        return "NULL"
    return "'" + str(wert).replace("'", "''") + "'"

def arr(werte):
    if not werte:
        return "NULL"
    innen = ",".join(sq(w) for w in werte)
    return f"ARRAY[{innen}]::text[]"

bestand = json.load(open(os.path.join(BASIS, "tikleap_bestand.json"), encoding="utf-8"))
abgelehnt = lies_liste(os.path.join(BASIS, "nicht_einladbar.txt"))
geprueft = set(lies_liste(os.path.join(BASIS, "geprueft.txt")).keys())

zeilen = []
statistik = {"einladbar": 0, "nicht_einladbar": 0, "neu": 0}
for handle, info in bestand.items():
    h = handle.strip().lstrip("@").lower()
    if h in abgelehnt:
        status, grund = "nicht_einladbar", abgelehnt[h]
    elif h in geprueft or info.get("status") == "geprueft":
        status, grund = "einladbar", None
    else:
        status, grund = "neu", None
    statistik[status] += 1
    zeilen.append(
        "(" + ",".join([
            sq(h), sq("tikleap"), sq(info.get("erstmals")), sq(info.get("zuletzt")),
            str(len(info.get("tage_gesehen") or [])),
            str(info.get("dia_tag_max") if info.get("dia_tag_max") is not None else "NULL"),
            arr(info.get("ligen")), arr(info.get("laender")),
            sq(einstufung(info.get("ligen"))),
            str(info.get("tranche")) if info.get("tranche") is not None else "NULL",
            sq(status), sq(grund),
        ]) + ")"
    )

BATCH = 200
dateien = []
for i in range(0, len(zeilen), BATCH):
    nr = i // BATCH + 1
    pfad = os.path.join(BASIS, f"kandidaten_insert_{nr:02d}.sql")
    with open(pfad, "w", encoding="utf-8") as f:
        f.write("INSERT INTO emu.kandidaten (handle, quelle, erstmals, zuletzt, tage_gesehen, dia_tag_max, ligen, laender, einstufung, tranche, status, ablehnungsgrund) VALUES\n")
        f.write(",\n".join(zeilen[i:i + BATCH]))
        f.write("\nON CONFLICT (handle) DO NOTHING;\n")
    dateien.append(pfad)

print(f"Bestand: {len(bestand)} | einladbar: {statistik['einladbar']} | "
      f"nicht_einladbar: {statistik['nicht_einladbar']} | neu/ungeprueft: {statistik['neu']}")
print(f"{len(dateien)} SQL-Dateien geschrieben (Batches à {BATCH}).")
