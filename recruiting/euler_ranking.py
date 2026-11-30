# EMU Radar – Diamanten-Ranglisten der Region BK (Quelle: eulerstream.com)
#
# Kein TikTok-Zugriff, kein Login, kein Proxy – ein HTTPS-GET pro Board.
# eulerstream.com/robots.txt erlaubt "*" ueberall ausser /dashboard/, /admin/, /api/.
# Die Leaderboard-Seiten sind ausdruecklich frei; Avatar-Bilder liegen unter /api/
# und werden NICHT abgerufen.
#
# WICHTIG – zwei Fallen, die hier bewusst behandelt werden:
#  1) Die Basis-URL /leaderboards/country/<cc> faellt still auf FANS_TEAM_RANK zurueck,
#     wenn es kein Tagesboard gibt (belegt fuer SI und MK). Fan-Team-PUNKTE sind KEINE
#     Diamanten. Darum immer die explizite Unterroute abrufen und rankName pruefen.
#  2) Das Feld "region" ist die ABFRAGE-Region des Boards, nicht das Land des Creators.
#     Mehrere Laender liefern oft dasselbe Board (heute: RS = GR = AL, 20/20 identisch).
#     Deshalb werden identische Boards erkannt und zusammengefasst – wir behaupten
#     keine Laenderzugehoerigkeit, die die Daten nicht hergeben.
#
# Aufruf: python euler_ranking.py            (alle BK-Boards)
#         python euler_ranking.py ba rs      (nur bestimmte Laender)
# Ergebnis: rankings/euler_<datum>.json  +  rankings/aktuell.json

import urllib.request, urllib.error, re, json, os, sys, datetime, time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASIS = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(BASIS, "rankings")

# TikTok fuehrt den Balkan als eine Region "BK" – diese Laender teilen sich den Pool.
BK_LAENDER = ["ba", "rs", "hr", "si", "mk", "al", "bg", "gr"]
# Zusaetzlich fuer Max (DE) und Wanzi Li (UK)
WEITERE = ["de", "gb", "at"]
BOARDS = ["DAILY_RANK", "FANS_TEAM_RANK"]

UA = ("EMU-Live-Agentur-Radar/1.0 (+https://emu-live-agentur.at; "
      "Kontakt: es@emu-live-agentur.at) Python-urllib")


def hole_board(land, board):
    """Ein Board abrufen. Gibt (rankName, eintraege, meta) zurueck."""
    url = f"https://www.eulerstream.com/leaderboards/country/{land}/{board}"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "de,en;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            html = r.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return None, [], {"fehler": f"HTTP {e.code}"}
    except Exception as e:
        return None, [], {"fehler": type(e).__name__}

    # Daten liegen in React-Server-Component-Bloecken als JS-String-Literale
    teile = []
    for c in re.findall(r'self\.__next_f\.push\(\[1,\s*"(.*?)"\]\)', html, re.S):
        try:
            teile.append(json.loads('"' + c + '"'))
        except json.JSONDecodeError:
            teile.append(c)
    roh = "".join(teile)

    def feld(muster, umwandeln=str):
        m = re.search(muster, roh)
        return umwandeln(m.group(1)) if m else None

    rank_name = feld(r'"rankName":"(\w+)"')
    meta = {
        "total": feld(r'"total":(\d+)', int),
        "resetsAt": feld(r'"resetsAt":"([^"]+)"'),
        "abgeschnitten": '"truncated":true' in roh,
    }

    # Eintraege als JSON-Liste lesen statt per Suchmuster. Das alte Muster erwartete das
    # Objektende direkt nach followerCount; seit Anfang November 2026 folgen dort weitere
    # Felder (isLive, league), das Muster fand nichts mehr und lief sich bis zum
    # Zeitueberlauf fest. raw_decode ist unabhaengig von Reihenfolge und Zusatzfeldern.
    eintraege, gesehen = [], set()
    decoder = json.JSONDecoder()
    for m in re.finditer(r'"entries":\[', roh):
        try:
            liste, _ = decoder.raw_decode(roh, m.end() - 1)
        except json.JSONDecodeError:
            continue
        for e in liste:
            if not isinstance(e, dict):
                continue
            try:
                handle = str(e["uniqueId"])
                eintrag = {
                    "rang": int(e["rank"]), "username": handle, "nickname": str(e.get("nickname") or ""),
                    "punkte": int(e["score"]), "follower": int(e.get("followerCount") or 0),
                    "tiktok_id": str(e.get("numericId") or ""),
                }
            except (KeyError, TypeError, ValueError):
                continue
            if handle in gesehen:
                continue
            gesehen.add(handle)
            eintraege.append(eintrag)
    eintraege.sort(key=lambda x: x["rang"])
    return rank_name, eintraege, meta


def main():
    args = [a.lower() for a in sys.argv[1:]]
    laender = args or (BK_LAENDER + WEITERE)
    os.makedirs(ZIEL, exist_ok=True)

    rohboards = []
    for land in laender:
        for board in BOARDS:
            if rohboards:
                time.sleep(1.4)          # hoeflich: ~1 Anfrage alle 1,4 s
            rank_name, eintraege, meta = hole_board(land, board)
            if meta.get("fehler"):
                print(f"  {land.upper()}/{board:15s} FEHLER {meta['fehler']}")
                continue
            if not eintraege:
                print(f"  {land.upper()}/{board:15s} –  (Board existiert nicht)")
                continue
            if rank_name != board:
                # Sicherheitsnetz: Server hat ein anderes Board geliefert als angefragt
                print(f"  {land.upper()}/{board:15s} !! lieferte {rank_name} – verworfen")
                continue
            rohboards.append({
                "land": land.upper(), "board": board, "eintraege": eintraege,
                "summe": sum(e["punkte"] for e in eintraege), **meta,
            })
            art = "💎 Diamanten" if board == "DAILY_RANK" else "Fan-Team-Punkte"
            print(f"  {land.upper()}/{board:15s} {len(eintraege):2d} Plätze | {art} | "
                  f"Spitze @{eintraege[0]['username']} {eintraege[0]['punkte']:,}")

    # ---- Identische Boards erkennen (mehrere Laender = derselbe Datensatz) ----
    gruppen = {}
    for b in rohboards:
        schluessel = (b["board"], b["summe"], b["eintraege"][0]["username"] if b["eintraege"] else "")
        g = gruppen.setdefault(schluessel, {"board": b["board"], "laender": [],
                                            "eintraege": b["eintraege"], "resetsAt": b.get("resetsAt")})
        g["laender"].append(b["land"])

    doppelt = [g for g in gruppen.values() if len(g["laender"]) > 1]
    if doppelt:
        print("\nHinweis – identische Boards (der Anbieter liefert denselben Datensatz):")
        for g in doppelt:
            print(f"  {g['board']}: {' = '.join(g['laender'])}")

    # ---- Je Creator zusammenfassen: Diamanten und Fan-Team-Punkte GETRENNT ----
    creator = {}
    for g in gruppen.values():
        etikett = "+".join(g["laender"]) + "/" + ("DAILY" if g["board"] == "DAILY_RANK" else "FANTEAM")
        for e in g["eintraege"]:
            c = creator.setdefault(e["username"], {
                "username": e["username"], "nickname": e["nickname"],
                "tiktok_id": e["tiktok_id"], "follower": e["follower"],
                "diamanten": None, "diamanten_rang": None,
                "fanteam_punkte": None, "boards": [],
            })
            c["boards"].append(etikett)
            c["follower"] = max(c["follower"] or 0, e["follower"])
            if g["board"] == "DAILY_RANK":
                if (c["diamanten"] or 0) < e["punkte"]:
                    c["diamanten"] = e["punkte"]
                    c["diamanten_rang"] = e["rang"]
            else:
                c["fanteam_punkte"] = max(c["fanteam_punkte"] or 0, e["punkte"])

    ergebnis = {
        "abgerufen": datetime.datetime.now().isoformat(timespec="seconds"),
        "boards": [{"board": g["board"], "laender": g["laender"], "anzahl": len(g["eintraege"]),
                    "resetsAt": g.get("resetsAt")} for g in gruppen.values()],
        "creator": sorted(creator.values(),
                          key=lambda c: -(c["diamanten"] or 0)),
    }
    datum = datetime.datetime.now().strftime("%Y%m%d")
    with open(os.path.join(ZIEL, f"euler_{datum}.json"), "w", encoding="utf-8") as f:
        json.dump(ergebnis, f, ensure_ascii=False, indent=1)
    with open(os.path.join(ZIEL, "aktuell.json"), "w", encoding="utf-8") as f:
        json.dump(ergebnis, f, ensure_ascii=False, indent=1)

    mit_dia = sum(1 for c in creator.values() if c["diamanten"])
    print(f"\n{len(creator)} einzigartige Creator aus {len(gruppen)} verschiedenen Boards "
          f"({mit_dia} mit Diamanten-Wert).")


if __name__ == "__main__":
    main()
