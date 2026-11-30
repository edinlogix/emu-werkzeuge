# Schritt 8: Sub-Route /leaderboards/country/<land>/<rank_name> richtig auswerten
# + weitere rank_names + league/date-Parameter auf der Sub-Route
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import hole, parse, rsc, fp, BASIS


def bewerte(url, basis_fp=None):
    r = hole(url)
    if r.get("fehler"):
        return {"url": url, "fehler": r["fehler"]}
    roh = rsc(r["text"])
    rows, _ = parse(r["text"])
    meta = re.search(r'"total":(\d+),"region":"(\w*)","rankName":"([^"]*)","league":"?([^",]*)"?,'
                     r'"resetsAt":"?([^",]*)"?,"isLatest":(\w+),"truncated":(\w+)', roh)
    # gerenderte 404? -> dann fehlt der Board-Metablock UND es gibt kein initialBoard
    board_null = '"initialBoard":null' in roh
    d = {"url": url, "code": r["code"], "bytes": r["bytes"], "n": len(rows),
         "fp": fp(rows), "board_null": board_null,
         "top": (rows[0]["username"], rows[0]["diamanten"]) if rows else None}
    if meta:
        d.update(dict(zip(["total", "region", "rankName", "league", "resetsAt", "isLatest", "truncated"],
                          meta.groups())))
    if basis_fp:
        d["identisch_basis"] = d["fp"] == basis_fp
    return d


basis_html = open(os.path.join(BASIS, "wf_pub_ba_basis.html"), encoding="utf-8").read()
BFP = fp(parse(basis_html)[0])
print("Basis-FP (/leaderboards/country/ba):", BFP)

URLS = [
    "https://www.eulerstream.com/leaderboards/country/ba/DAILY_RANK",
    "https://www.eulerstream.com/leaderboards/country/ba/FANS_TEAM_RANK",
    "https://www.eulerstream.com/leaderboards/country/ba/SALE_RANK",
    "https://www.eulerstream.com/leaderboards/country/ba/DAILY_RANK?league=RANKING_LEAGUE",
    "https://www.eulerstream.com/leaderboards/country/ba/DAILY_RANK?date=2026-08-18",
    "https://www.eulerstream.com/leaderboards/country/ba/DAILY_RANK?league=1&date=2026-08-18",
    "https://www.eulerstream.com/leaderboards/country/rs/DAILY_RANK",
    "https://www.eulerstream.com/leaderboards/country/me/DAILY_RANK",
]
erg = []
for u in URLS:
    d = bewerte(u, BFP)
    erg.append(d)
    if "fehler" in d:
        print(f"  {u[42:]:52s} FEHLER {d['fehler']}")
        continue
    print(f"  {u[42:]:52s} HTTP {d['code']} {d['bytes']:7d}B n={d['n']:3d} "
          f"total={d.get('total','-'):>4} rank={d.get('rankName','-'):14s} "
          f"league={d.get('league','-'):12s} resets={d.get('resetsAt','-')} "
          f"trunc={d.get('truncated','-')} identBasis={d.get('identisch_basis')} "
          f"boardNull={d['board_null']} top={d['top']}")

with open(os.path.join(BASIS, "wf_pub_s8_ranknames.json"), "w", encoding="utf-8") as f:
    json.dump(erg, f, indent=1, ensure_ascii=False)
