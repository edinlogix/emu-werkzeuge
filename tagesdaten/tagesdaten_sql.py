"""Backstage-Tagesexport (Creator*innendaten, Start = Ende) in SQL für emu.streamer_stats_tag umwandeln.

Aufruf: python -I tagesdaten_sql.py <export.xlsx> <BK|DE|UK> <ausgabeordner>
Schreibt teil_01.sql, teil_02.sql ... (je höchstens 120 Zeilen) und gibt eine JSON-Zusammenfassung aus.
Bricht mit Exit-Code 2 ab, wenn die Datei nicht genau einen Tag enthält oder nicht zum Markt passt.
"""
import json
import os
import re
import sys

import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

# Gruppe, an der man den Markt erkennt; andere Gruppen (Level_Up, ohne Gruppe) kommen in allen Märkten vor
MARKT_GRUPPE = {"BK": "mica ubica team", "DE": "mica_ubica.007", "UK": "mica_ubica.07"}

SPALTEN = {
    "creator_id": "Creator*in-ID",
    "username": "Creator*innen-Anmeldename",
    "gruppe": "Gruppe",
    "beitritt_am": "Beitrittszeit",
    "tage_seit_beitritt": "Tage seit dem Beitritt",
    "diamonds": "Diamanten",
    "live_minutes": "LIVE-Dauer",
    "valid_day": "Gültige LIVE-Gehen-Tage",
    "new_followers": "Neue Follower*innen",
    "livestreams": "Livestreams",
    "matches": "Matches",
    "match_diamonds": "Diamanten aus Matches",
    "mg_diamonds": "Diamanten von Multi-Gast-LIVEs",
    "mg_host_diamonds": "Diamanten von Multi-Gast-LIVEs (als Host)",
    "mg_guest_diamonds": "Diamanten von Multi-Gast-LIVEs (als Gäst*in)",
    "graduation": "Graduierungsstatus",
    "level_status": "Stufen-Status",
    "new_fans": "Neue Fans",
    "fanclub_diamonds": "Gesamte Diamanten des Fanclubs",
    "fans_pct": "Beitrag durch Fans in %",
    "fans": "Fans insgesamt",
    "active_fans": "Aktive Fans vom Fanclub",
    "status": "Status",
}
ZAHLEN = ["tage_seit_beitritt", "diamonds", "valid_day", "new_followers", "livestreams", "matches",
          "match_diamonds", "mg_diamonds", "mg_host_diamonds", "mg_guest_diamonds", "new_fans",
          "fanclub_diamonds", "fans", "active_fans"]
TEXTE = ["creator_id", "username", "gruppe", "graduation", "level_status", "status"]


def zahl(v):
    s = re.sub(r"[^\d-]", "", str(v if v is not None else ""))
    return int(s) if s not in ("", "-") else 0


def minuten(v):
    s = str(v or "")
    h = re.search(r"(\d+)\s*Std", s)
    m = re.search(r"(\d+)\s*Min", s)
    sek = re.search(r"(\d+)\s*Sek", s)
    return round((int(h.group(1)) if h else 0) * 60 + (int(m.group(1)) if m else 0)
                 + (int(sek.group(1)) if sek else 0) / 60)


def zeitpunkt(v):
    m = re.match(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})", str(v or ""))
    return m.group(1) + "+00" if m else None


def anteil(v):
    try:
        return float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return None


def q(v):
    if v is None:
        return "null"
    if isinstance(v, (int, float)):
        return repr(v)
    return "'" + str(v).replace("'", "''") + "'"


def fehler(text):
    print(json.dumps({"ok": False, "fehler": text}, ensure_ascii=False))
    sys.exit(2)


def main():
    if len(sys.argv) != 4 or sys.argv[2] not in MARKT_GRUPPE:
        fehler("Aufruf: tagesdaten_sql.py <export.xlsx> <BK|DE|UK> <ausgabeordner>")
    pfad, markt, ziel = sys.argv[1], sys.argv[2], sys.argv[3]
    zeilen = list(openpyxl.load_workbook(pfad, data_only=True).worksheets[0].iter_rows(values_only=True))
    kopf = [str(h or "").strip() for h in zeilen[0]]
    ix = {h: i for i, h in enumerate(kopf)}
    fehlend = [s for s in SPALTEN.values() if s not in ix] + ([] if "Datenzeitraum" in ix else ["Datenzeitraum"])
    if fehlend:
        fehler("Spalten fehlen: " + ", ".join(fehlend))

    zeitraeume = {str(r[ix["Datenzeitraum"]]) for r in zeilen[1:] if r[ix["Datenzeitraum"]]}
    if len(zeitraeume) != 1:
        fehler("Mehrere oder keine Zeiträume: " + ", ".join(sorted(zeitraeume)))
    zr = zeitraeume.pop()
    m = re.fullmatch(r"(\d{4}-\d{2}-\d{2}) ~ (\d{4}-\d{2}-\d{2})", zr)
    if not m or m.group(1) != m.group(2):
        fehler("Kein Einzeltag: " + zr)
    tag = m.group(1)

    gruppen = {str(r[ix["Gruppe"]] or "").strip().lower() for r in zeilen[1:]}
    if MARKT_GRUPPE[markt] not in gruppen:
        andere = [k for k, g in MARKT_GRUPPE.items() if g in gruppen]
        fehler(f"Datei passt nicht zu {markt}, Gruppen deuten auf {andere or 'keinen Markt'}")

    saetze = {}
    gesamt = 0
    for r in zeilen[1:]:
        d = {k: r[ix[s]] for k, s in SPALTEN.items()}
        cid = str(d["creator_id"] or "").strip()
        if not cid:
            continue
        satz = {k: zahl(d[k]) for k in ZAHLEN}
        satz.update({k: str(d[k] or "").strip() for k in TEXTE})
        satz["creator_id"] = cid
        satz["live_minutes"] = minuten(d["live_minutes"])
        satz["beitritt_am"] = zeitpunkt(d["beitritt_am"])
        satz["fans_pct"] = anteil(d["fans_pct"])
        satz["valid_day"] = 1 if satz["valid_day"] >= 1 else 0
        gesamt += 1
        # nur Creator mit Aktivität an diesem Tag; fehlende Zeile = kein LIVE
        if not (satz["livestreams"] or satz["diamonds"] or satz["live_minutes"]
                or satz["new_followers"] or satz["new_fans"]):
            continue
        saetze[cid] = satz  # doppelte IDs: letzte Zeile gewinnt

    felder = ["creator_id", "username", "gruppe", "beitritt_am", "tage_seit_beitritt", "diamonds",
              "live_minutes", "valid_day", "new_followers", "livestreams", "matches", "match_diamonds",
              "mg_diamonds", "mg_host_diamonds", "mg_guest_diamonds", "graduation", "level_status",
              "new_fans", "fanclub_diamonds", "fans_pct", "fans", "active_fans", "status"]
    datei = os.path.basename(pfad)
    os.makedirs(ziel, exist_ok=True)
    liste = list(saetze.values())
    teile = []
    for n in range(0, len(liste), 120):
        werte = ",\n".join(
            "(" + ", ".join([q(tag), q(markt)] + [q(s[f]) for f in felder] + [q(datei)]) + ")"
            for s in liste[n:n + 120])
        sql = (f"insert into emu.streamer_stats_tag (tag, region, {', '.join(felder)}, quelle_datei)\nvalues\n{werte}\n"
               "on conflict (tag, region, creator_id) do update set "
               + ", ".join(f"{f} = excluded.{f}" for f in felder[1:] + ["quelle_datei"])
               + ", importiert_am = now();\n")
        teil = os.path.join(ziel, f"{markt}_teil_{len(teile) + 1:02d}.sql")
        with open(teil, "w", encoding="utf-8") as f:
            f.write(sql)
        teile.append(teil)

    print(json.dumps({
        "ok": True, "tag": tag, "markt": markt, "creator_in_datei": gesamt, "aktiv": len(liste),
        "diamanten": sum(s["diamonds"] for s in liste),
        "gueltige_tage": sum(s["valid_day"] for s in liste),
        "teile": teile,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
