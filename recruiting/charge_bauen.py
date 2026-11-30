# EMU Recruiting – Backstage-Charge zusammenstellen
#
# Baut aus allen Quellen eine priorisierte Kandidatenliste fuer die
# Backstage-Pruefung (max. 30 Namen auf einmal).
#
# Quellen:  rankings/aktuell.json   (Diamanten-Ranglisten, Euler Stream)
#           scans/scan_*.json       (Live-Feed-Sichtungen, Altdaten)
#           profile/angereichert.json (Follower/Bio/Sprache, Altdaten)
# Ausschluss: eigene Creator aus dem neuesten Backstage-Export
#             (Downloads/Creator_innendaten*.xlsx) und bereits geprüfte
#             Kandidaten aus geprueft.txt (eine Zeile je Username).
#
# Aufruf: python charge_bauen.py [anzahl] [--alle-regionen]

import json, glob, os, sys, csv, datetime

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASIS)
from bks_filter import bks_score

ANZAHL = 30
for a in sys.argv[1:]:
    if a.isdigit():
        ANZAHL = int(a)
NUR_BK = "--alle-regionen" not in sys.argv
BK_BOARDS = {"BA", "RS", "HR", "SI", "MK", "AL", "BG", "GR"}
BK_FEEDS = {"BA", "RS", "HR", "ME", "MK", "AL", "SI", "BG", "GR"}


def eigene_creator():
    """Handles der eigenen Creator aus dem neuesten Backstage-Export."""
    muster = [r"C:/Users/ES-SmartCargo/Downloads/Creator_innendaten*.xlsx",
              r"C:/Users/ES-SmartCargo/OneDrive - Logix GmbH/Desktop/EMU Live Agentur/Creator & Daten/Creator_innendaten*.xlsx"]
    dateien = [f for m in muster for f in glob.glob(m)]
    if not dateien:
        print("WARNUNG: kein Backstage-Export gefunden – eigene Creator werden NICHT ausgeschlossen!")
        return set(), None
    neueste = max(dateien, key=os.path.getmtime)
    try:
        import openpyxl
    except ImportError:
        print("WARNUNG: openpyxl fehlt – eigene Creator werden NICHT ausgeschlossen!")
        return set(), None
    # NICHT read_only: dieser Export meldet im Schnell-Lesemodus max_row=1
    wb = openpyxl.load_workbook(neueste, data_only=True)
    ws = wb.active
    zeilen = list(ws.iter_rows(values_only=True))
    kopf = [str(z or "") for z in zeilen[0]]
    try:
        spalte = kopf.index("Creator*innen-Anmeldename")
    except ValueError:
        spalte = 2
    namen = {str(z[spalte]).strip().lower() for z in zeilen[1:] if z[spalte]}
    return namen, os.path.basename(neueste)


def bereits_geprueft():
    pfad = os.path.join(BASIS, "geprueft.txt")
    if not os.path.exists(pfad):
        return set()
    return {z.strip().lower().lstrip("@") for z in open(pfad, encoding="utf-8") if z.strip()
            and not z.startswith("#")}


# ---- Daten laden ----
eigene, export_datei = eigene_creator()
geprueft = bereits_geprueft()

kandidaten = {}

# Ranglisten (Hauptquelle: belegte Diamanten)
rang_datei = os.path.join(BASIS, "rankings", "aktuell.json")
if os.path.exists(rang_datei):
    d = json.load(open(rang_datei, encoding="utf-8"))
    for c in d.get("creator", []):
        board_laender = set()
        for etikett in c.get("boards", []):
            board_laender.update(etikett.split("/")[0].split("+"))
        kandidaten[c["username"]] = {
            "username": c["username"], "nickname": c.get("nickname", ""),
            "diamanten": c.get("diamanten"), "fanteam": c.get("fanteam_punkte"),
            "follower": c.get("follower"), "boards": c.get("boards", []),
            "board_laender": board_laender, "feeds": set(), "sichtungen": 0,
            "bio": "", "sprache": "", "verifiziert": False,
        }

# Feed-Sichtungen (Altdaten) ergaenzen
for datei in glob.glob(os.path.join(BASIS, "scans", "scan_*.json")):
    d = json.load(open(datei, encoding="utf-8"))
    for s in d.get("streamer", []):
        k = kandidaten.setdefault(s["username"], {
            "username": s["username"], "nickname": "", "diamanten": None,
            "fanteam": None, "follower": None, "boards": [], "board_laender": set(),
            "feeds": set(), "sichtungen": 0, "bio": "", "sprache": "", "verifiziert": False,
        })
        k["feeds"].add(d["land"])
        k["sichtungen"] += 1

# Profildaten ergaenzen
prof = os.path.join(BASIS, "profile", "angereichert.json")
if os.path.exists(prof):
    for p in json.load(open(prof, encoding="utf-8")):
        if p.get("status") != "ok":
            continue
        k = kandidaten.get(p["username"])
        if not k:
            continue
        k["follower"] = max(k["follower"] or 0, p.get("follower") or 0) or None
        k["bio"] = p.get("bio") or ""
        k["sprache"] = p.get("sprache") or ""
        k["verifiziert"] = p.get("verifiziert", False)
        if not k["nickname"]:
            k["nickname"] = p.get("nickname") or ""

# ---- Filtern ----
raus = {"eigene": 0, "geprueft": 0, "region": 0, "ohne_wert": 0, "mega": 0}
gefiltert = []
for k in kandidaten.values():
    u = k["username"].lower()
    if u in eigene:
        raus["eigene"] += 1
        continue
    if u in geprueft:
        raus["geprueft"] += 1
        continue
    ist_bk = bool(k["board_laender"] & BK_BOARDS) or bool(k["feeds"] & BK_FEEDS)
    if NUR_BK and not ist_bk:
        raus["region"] += 1
        continue
    # Ohne jeden Leistungsnachweis nicht ansprechen
    if not k["diamanten"] and not k["fanteam"] and (k["follower"] or 0) < 1000:
        raus["ohne_wert"] += 1
        continue
    # Verifizierte Grosskonten sind mit hoher Wahrscheinlichkeit gebunden
    if k["verifiziert"] and (k["follower"] or 0) > 150000:
        raus["mega"] += 1
        continue
    k["bks"] = bks_score(k["username"], k["nickname"], k["bio"], k["sprache"])[0]
    gefiltert.append(k)


def punktzahl(k):
    """Diamanten sind der Umsatzbeweis und wiegen am schwersten.
    Fan-Team-Punkte zaehlen abgeschwaecht, BKS-Bezug und Live-Aktivitaet als Bonus."""
    p = (k["diamanten"] or 0)
    p += (k["fanteam"] or 0) * 0.35
    p += min(k["follower"] or 0, 200000) * 0.15
    if k.get("bks"):
        p *= 1.35                      # passt zur Region BK / Marianna
    p += k["sichtungen"] * 3000        # regelmaessig live gesehen
    return p


gefiltert.sort(key=punktzahl, reverse=True)
charge = gefiltert[:ANZAHL]

# ---- Ausgabe ----
print(f"Eigener Bestand: {len(eigene)} Creator" + (f" (aus {export_datei})" if export_datei else ""))
if geprueft:
    print(f"Bereits geprüft: {len(geprueft)}")
print(f"Kandidaten gesamt: {len(kandidaten)}  ->  nach Filter: {len(gefiltert)}")
print(f"  ausgeschlossen: {raus['eigene']} eigene, {raus['geprueft']} geprüft, "
      f"{raus['region']} andere Region, {raus['ohne_wert']} ohne Leistungsnachweis, "
      f"{raus['mega']} verifizierte Grosskonten")
print()
print(f"{'#':>2} {'Handle':26s} {'💎':>9} {'FanTeam':>8} {'Follower':>9} {'BKS':3} Quelle")
print("-" * 100)
for i, k in enumerate(charge, 1):
    quelle = ",".join(k["boards"][:2]) if k["boards"] else ("Feed " + ",".join(sorted(k["feeds"])[:3]))
    print(f"{i:2d} @{k['username']:25s} {(k['diamanten'] or 0):>9,} {(k['fanteam'] or 0):>8,} "
          f"{(k['follower'] or 0):>9,} {'✓' if k.get('bks') else ' ':3} {quelle[:34]}")

# Namensliste fuer Backstage
ziel = os.path.join(BASIS, "backstage_charge.txt")
with open(ziel, "w", encoding="utf-8") as f:
    f.write("\n".join(k["username"] for k in charge))
print(f"\n-> {len(charge)} Namen gespeichert: {ziel}")

# Begleitliste mit Zahlen (zum Nachschlagen beim Ansprechen)
csv_ziel = os.path.join(BASIS, "backstage_charge.csv")
with open(csv_ziel, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["Nr", "Username", "Anzeigename", "Diamanten", "FanTeam-Punkte",
                "Follower", "BKS", "Quelle", "Bio"])
    for i, k in enumerate(charge, 1):
        w.writerow([i, k["username"], k["nickname"], k["diamanten"] or "",
                    k["fanteam"] or "", k["follower"] or "", "ja" if k.get("bks") else "",
                    ",".join(k["boards"]) or "Feed:" + ",".join(sorted(k["feeds"])),
                    k["bio"]])
print(f"-> Begleitliste: {csv_ziel}")
print("\nNach der Backstage-Prüfung: geprüfte Namen in geprueft.txt eintragen,")
print("dann liefert der nächste Aufruf automatisch die nächsten 30.")
