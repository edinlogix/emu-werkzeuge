# Schritt 9: Vollstaendige rank_name-Suche auf BA + Region-Code-Test (bk, eu, ...)
import os, sys, re, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import hole, parse, rsc, fp, BASIS

META = re.compile(r'"total":(\d+),"region":"(\w*)","rankName":"([^"]*)","league":"?([^",]*)"?,'
                  r'"resetsAt":"?([^",]*)"?,"isLatest":(\w+),"truncated":(\w+)')


def board(url):
    r = hole(url)
    if r.get("fehler"):
        return {"url": url, "fehler": r["fehler"]}
    roh = rsc(r["text"])
    rows, _ = parse(r["text"])
    m = META.search(roh)
    d = {"url": url, "code": r["code"], "bytes": r["bytes"], "n": len(rows),
         "fp": fp(rows), "leer": '"initialBoard":null' in roh,
         "rows": rows}
    if m:
        d.update(dict(zip(["total", "region", "rankName", "league", "resetsAt", "isLatest", "truncated"],
                          m.groups())))
    return d


RANKS = ["DAILY_RANK", "FANS_TEAM_RANK", "WEEKLY_RANK", "MONTHLY_RANK", "HOURLY_RANK",
         "SALE_RANK", "POPULARITY_RANK", "LIVE_RANK", "GIFTER_RANK", "RISING_RANK",
         "NEW_ANCHOR_RANK", "SUBSCRIPTION_RANK", "GAME_RANK", "TEAM_RANK", "FANS_RANK",
         "ANCHOR_RANK", "REGION_RANK", "GLOBAL_RANK", "HOT_RANK", "PK_RANK",
         "MATCH_RANK", "SEASON_RANK", "CREATOR_RANK", "GIFT_RANK", "DIAMOND_RANK"]
print("=== rank_name-Suche auf /leaderboards/country/ba/<X> ===")
treffer = {}
for rn in RANKS:
    d = board(f"https://www.eulerstream.com/leaderboards/country/ba/{rn}")
    if "fehler" in d:
        print(f"  {rn:20s} FEHLER {d['fehler']}")
        continue
    ok = d["n"] > 0 and not d["leer"]
    print(f"  {rn:20s} {d['bytes']:7d}B n={d['n']:3d} total={d.get('total','-'):>4} "
          f"rank={d.get('rankName','?'):16s} resets={d.get('resetsAt','-')} "
          f"{'<== DATEN' if ok else 'leer'}")
    if ok:
        treffer[rn] = d

print("\n=== Region-Code-Test (Pool-Codes) ===")
for rc in ["bk", "eu", "ww", "global", "world", "yu", "cs", "xy"]:
    d = board(f"https://www.eulerstream.com/leaderboards/country/{rc}")
    if "fehler" in d:
        print(f"  /{rc:8s} FEHLER {d['fehler']}")
        continue
    print(f"  /{rc:8s} HTTP {d['code']} {d['bytes']:7d}B n={d['n']:3d} "
          f"region={d.get('region','-')} total={d.get('total','-')} leer={d['leer']}")
    if d["n"]:
        treffer["region_" + rc] = d

out = {k: {kk: vv for kk, vv in v.items() if kk != "rows"} | {"rows": v["rows"]}
       for k, v in treffer.items()}
with open(os.path.join(BASIS, "wf_pub_s9_boards.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print(f"\n{len(treffer)} Boards mit Daten gefunden -> wf_pub_s9_boards.json")
