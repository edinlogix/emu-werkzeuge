# wf_pub_holen.py -- Produktionsreifer Tagesabruf der OEFFENTLICHEN Euler-Stream-Ranglisten.
#
# Erkenntnisse, die hier eingebaut sind (alle am 19.08.2026 gemessen):
#  1. Die Basis-URL /leaderboards/country/<cc> liefert NICHT garantiert DAILY_RANK.
#     Fehlt/veraltet das Diamanten-Board, faellt sie still auf FANS_TEAM_RANK zurueck
#     (dessen score sind "Points", KEINE Diamanten). Darum immer die explizite
#     Unterroute /leaderboards/country/<cc>/<RANK_NAME> abrufen und rankName pruefen.
#  2. Es gibt genau 2 Boards je Land: DAILY_RANK (Diamanten) und FANS_TEAM_RANK (Punkte).
#  3. "resetsAt" ist UTC und liegt auf 22:00:0x = 00:00 Ortszeit (UTC+2). Liegt resetsAt
#     in der Vergangenheit, ist der Snapshot von jenem Tag -> VERALTET.
#  4. Query-Parameter (page/offset/limit/date/league/...) werden komplett ignoriert.
#     Gast sieht 20 von total=99 ("truncated":true). Mehr geht oeffentlich nicht.
#  5. Leere Boards kommen vor (SI/DAILY_RANK war leer) -> nie den Altstand ueberschreiben.
#
# Aufruf: python wf_pub_holen.py
# Ergebnis: wf_pub_tag_<YYYYMMDD>.json  (+ Warnungen auf stdout, Exitcode 1 bei Problemen)

import os, sys, re, json, time, datetime, urllib.request, urllib.error, collections

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
UA = ("EMU-Live-Agentur-Radar/1.0 (+https://emu-live-agentur.at; "
      "Kontakt: es@emu-live-agentur.at) Python-urllib")
LAENDER = ["ba", "rs", "hr", "si", "mk", "al", "bg", "gr"]   # ME/XK existieren nicht
BOARDS = ["DAILY_RANK", "FANS_TEAM_RANK"]
SCORE_ART = {"DAILY_RANK": "diamanten", "FANS_TEAM_RANK": "punkte"}
PAUSE = 1.5

RSC_RE = re.compile(r'self\.__next_f\.push\(\[1,\s*"(.*?)"\]\)', re.S)
ROW_RE = re.compile(
    r'\{"rank":(\d+),"numericId":"(\d+)","uniqueId":"([\w\.\-]+)","nickname":"(.*?)"'
    r'.*?"score":(\d+).*?"region":"(\w+)","followerCount":(\d+)\}')
# ACHTUNG: Der Metablock hat KEINE stabile Schluesselmenge -- "league":"$undefined"
# ist je Antwort mal vorhanden, mal weggelassen. Darum jeden Schluessel einzeln lesen,
# nie mit einem starren Gesamtmuster.
META_BLOCK_RE = re.compile(r'"total":\d+,"region":"\w*","rankName":.{0,260}?"truncated":\w+')
META_KEYS = {
    "total": r'"total":(\d+)',
    "meta_region": r'"region":"(\w*)"',
    "rankName": r'"rankName":"([^"]*)"',
    "league": r'"league":"?([^",}]*)"?',
    "resetsAt": r'"resetsAt":"?([^",}]*)"?',
    "isLatest": r'"isLatest":(\w+)',
    "truncated": r'"truncated":(\w+)',
}


def hole(cc, board):
    url = f"https://www.eulerstream.com/leaderboards/country/{cc}/{board}"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "de,en;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            html, code = r.read().decode("utf-8", "replace"), r.status
    except urllib.error.HTTPError as e:
        return {"land": cc.upper(), "board": board, "fehler": f"HTTP {e.code}", "eintraege": []}
    except Exception as e:
        return {"land": cc.upper(), "board": board, "fehler": type(e).__name__, "eintraege": []}

    roh = "".join(RSC_RE.findall(html)).encode("utf-8", "replace").decode("unicode_escape", "replace")
    eintraege = []
    for rang, nid, handle, nick, score, region, follower in (m.groups() for m in ROW_RE.finditer(roh)):
        eintraege.append({"rang": int(rang), "username": handle, "nickname": nick,
                          SCORE_ART[board]: int(score), "score": int(score),
                          "score_art": SCORE_ART[board], "follower": int(follower),
                          "region": region, "tiktok_id": nid})
    eintraege.sort(key=lambda x: x["rang"])
    d = {"land": cc.upper(), "board": board, "status": code, "bytes": len(html),
         "eintraege": eintraege,
         "abgerufen_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
    mb = META_BLOCK_RE.search(roh)
    if mb:
        blob = mb.group(0)
        for k, pat in META_KEYS.items():
            mm = re.search(pat, blob)
            if mm:
                d[k] = mm.group(1)
    return d


def pruefe(d, jetzt_utc):
    """Produktionspruefungen. Gibt Liste von Warnungen zurueck."""
    w = []
    tag = f"{d['land']}/{d['board']}"
    if d.get("fehler"):
        w.append(f"FEHLER {tag}: {d['fehler']} -> Altstand behalten")
        return w
    n = len(d["eintraege"])
    if n == 0:
        w.append(f"LEER {tag}: 0 Zeilen -> Altstand behalten, NICHT ueberschreiben")
        return w
    if n < 20:
        w.append(f"KURZ {tag}: nur {n} statt 20 Zeilen")
    # Board-Identitaet: muss das angeforderte Board sein
    if d.get("rankName") and d["rankName"] != d["board"]:
        w.append(f"BOARDWECHSEL {tag}: Seite lieferte {d['rankName']} statt {d['board']}"
                 f" -> score ist NICHT {SCORE_ART[d['board']]}")
    if d.get("meta_region") and d["meta_region"] != d["land"]:
        w.append(f"REGIONWECHSEL {tag}: meta_region={d['meta_region']}")
    # Frische: resetsAt muss in der Zukunft liegen
    ra = d.get("resetsAt")
    if not ra:
        w.append(f"KEIN resetsAt {tag}: Frische nicht pruefbar")
    else:
        try:
            t = datetime.datetime.strptime(ra[:19], "%Y-%m-%d %H:%M:%S").replace(
                tzinfo=datetime.timezone.utc)
            alter = (jetzt_utc - t).total_seconds() / 86400
            if alter > 0:
                w.append(f"VERALTET {tag}: Snapshot vom {ra[:10]} ({alter:.1f} Tage alt)")
        except ValueError:
            w.append(f"resetsAt unlesbar {tag}: {ra!r}")
    # Region der Zeilen muss zum Land passen
    regs = {e["region"] for e in d["eintraege"]}
    if regs != {d["land"]}:
        w.append(f"REGIONFELD {tag}: Zeilen tragen {sorted(regs)}")
    # Plausibilitaet: Raenge 1..n lueckenlos, score monoton fallend
    if [e["rang"] for e in d["eintraege"]] != list(range(1, n + 1)):
        w.append(f"RANGLUECKE {tag}")
    sc = [e["score"] for e in d["eintraege"]]
    if sc != sorted(sc, reverse=True):
        w.append(f"SCORE NICHT FALLEND {tag}")
    if sc and sc[0] == 0:
        w.append(f"ALLE SCORES 0 {tag}")
    return w


def main():
    jetzt = datetime.datetime.now(datetime.timezone.utc)
    datum = jetzt.strftime("%Y%m%d")
    ergebnis, warnungen, i = {}, [], 0
    for cc in LAENDER:
        for b in BOARDS:
            if i:
                time.sleep(PAUSE)
            i += 1
            d = hole(cc, b)
            warnungen += pruefe(d, jetzt)
            ergebnis[f"{d['land']}_{b}"] = d
            print(f"  {d['land']}/{b:14s} n={len(d['eintraege']):3d} "
                  f"rankName={d.get('rankName','-'):15s} resetsAt={d.get('resetsAt','-')[:10]:10s} "
                  f"total={d.get('total','-')}")

    # Ausbeute
    uniq = collections.defaultdict(lambda: {"laender": set(), "boards": set()})
    for k, d in ergebnis.items():
        for e in d["eintraege"]:
            u = uniq[e["username"]]
            u["laender"].add(d["land"])
            u["boards"].add(d["board"])
            u["tiktok_id"] = e["tiktok_id"]
            u["follower"] = max(u.get("follower", 0), e["follower"])
    nur_diamanten = {u for u, v in uniq.items() if "DAILY_RANK" in v["boards"]}
    print(f"\n{i} Anfragen | {len(uniq)} einzigartige Creator "
          f"({len(nur_diamanten)} davon auf einem Diamanten-Board)")

    ziel = os.path.join(BASIS, f"wf_pub_tag_{datum}.json")
    json.dump({"lauf_utc": jetzt.isoformat(timespec="seconds"), "anfragen": i,
               "warnungen": warnungen,
               "einzigartig": {u: {"laender": sorted(v["laender"]), "boards": sorted(v["boards"]),
                                   "tiktok_id": v.get("tiktok_id"), "follower": v.get("follower")}
                               for u, v in uniq.items()},
               "boards": ergebnis},
              open(ziel, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("gespeichert:", ziel)

    if warnungen:
        print(f"\n{len(warnungen)} WARNUNG(EN):")
        for x in warnungen:
            print("  !", x)
        return 1
    print("\nKeine Warnungen.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
