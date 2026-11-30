# Baut aus den Backstage-Ergebnissen kompaktes Status-SQL (Gruppen statt 419 Einzel-UPDATEs).
import json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
daten = json.load(open(os.path.join(BASIS, "backstage", "ergebnisse_2026-09-02.json"), encoding="utf-8"))

GRUND = {
    "Region nicht unterstützt": "region",
    "Nicht gefunden": "nicht_gefunden",
    "In einer anderen Agentur": "andere_agentur",
    "bereits einem anderen Creator Network beigetreten": "bereits_beigetreten",
    "Risiko: mehrere Konten": "mehrere_konten",
    "Anderer Grund": "anderer_grund",
}


def sh(h):
    return re.sub(r'[^\w.\-]', "", h).strip("._-").lower()


def sq(w):
    return "'" + str(w).replace("'", "''") + "'"


einladbar, gruppen, notizen = [], {}, []
for nr in sorted(daten, key=int):
    for orig, status, art in daten[nr]:
        k = sh(orig)
        if orig != k:
            notizen.append((k, orig))
        if status == "Verfügbar" and art == "Regulär":
            einladbar.append(k)
        else:
            g = "premium_ohne_kontingent" if status == "Verfügbar" else GRUND.get(status, "anderer_grund")
            gruppen.setdefault(g, []).append(k)

zeilen = ["-- Liga-Sweep 02.09.2026 - Status aus der Backstage-Pruefung (kompakt)"]
for k, orig in notizen:
    zeilen.append(f"UPDATE emu.kandidaten SET notiz={sq('Backstage-Handle: ' + orig)} "
                  f"WHERE handle={sq(k)} AND status='neu';")
zeilen.append("UPDATE emu.kandidaten SET status='einladbar', einstufung='regular', ablehnungsgrund=NULL "
              "WHERE status='neu' AND handle IN (" + ",".join(sq(h) for h in sorted(einladbar)) + ");")
for g, hs in sorted(gruppen.items()):
    zeilen.append(f"UPDATE emu.kandidaten SET status='nicht_einladbar', ablehnungsgrund={sq(g)} "
                  "WHERE status='neu' AND handle IN (" + ",".join(sq(h) for h in sorted(hs)) + ");")

pfad = os.path.join(BASIS, "tranche_status_sync.sql")
with open(pfad, "w", encoding="utf-8") as f:
    f.write("\n".join(zeilen) + "\n")
print(f"{len(zeilen)-1} Anweisungen, {os.path.getsize(pfad)} Bytes -> tranche_status_sync.sql")
print(f"einladbar={len(einladbar)}, " + ", ".join(f"{g}={len(h)}" for g, h in sorted(gruppen.items())))
