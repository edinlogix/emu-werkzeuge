# Schritt 10: Akkumulation + Datenqualitaet
# Holt alle 8 BK-Laender x (DAILY_RANK, FANS_TEAM_RANK), vergleicht mit dem Vormittagsstand.
import os, sys, re, json, glob, datetime, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import hole, parse, rsc, fp, BASIS

META = re.compile(r'"total":(\d+),"region":"(\w*)","rankName":"([^"]*)","league":"?([^",]*)"?,'
                  r'"resetsAt":"?([^",]*)"?,"isLatest":(\w+),"truncated":(\w+)')
LAENDER = ["ba", "rs", "hr", "si", "mk", "al", "bg", "gr"]
BOARDS = ["DAILY_RANK", "FANS_TEAM_RANK"]
MARKE = sys.argv[1] if len(sys.argv) > 1 else datetime.datetime.now().strftime("%H%M")


def hol(land, rn):
    r = hole(f"https://www.eulerstream.com/leaderboards/country/{land}/{rn}")
    if r.get("fehler"):
        return {"land": land.upper(), "board": rn, "fehler": r["fehler"], "rows": []}
    roh = rsc(r["text"])
    rows, _ = parse(r["text"])
    m = META.search(roh)
    d = {"land": land.upper(), "board": rn, "code": r["code"], "bytes": r["bytes"],
         "n": len(rows), "fp": fp(rows), "rows": rows,
         "abgerufen": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
    if m:
        d.update(dict(zip(["total", "region", "rankName", "league", "resetsAt", "isLatest", "truncated"],
                          m.groups())))
    return d


daten = {}
print(f"=== Abruf {MARKE} (16 Anfragen) ===")
for land in LAENDER:
    for rn in BOARDS:
        d = hol(land, rn)
        daten[f"{d['land']}_{rn}"] = d
        if "fehler" in d:
            print(f"  {d['land']}/{rn:14s} FEHLER {d['fehler']}")
        else:
            print(f"  {d['land']}/{rn:14s} n={d['n']:3d} total={d.get('total','-'):>4} "
                  f"resets={d.get('resetsAt','-')} regionFeld={d.get('region','-')} "
                  f"top=@{d['rows'][0]['username'] if d['rows'] else '-'}")
ziel = os.path.join(BASIS, f"wf_pub_snap_{MARKE}.json")
with open(ziel, "w", encoding="utf-8") as f:
    json.dump(daten, f, indent=1, ensure_ascii=False)
print("gespeichert:", ziel)

# ---- Vergleich mit Vormittagsstand (rankings/euler_*_20260819.json) ----
print("\n=== Vergleich DAILY_RANK mit Vormittagsstand rankings/euler_<L>_*.json ===")
for land in LAENDER:
    L = land.upper()
    alt_f = sorted(glob.glob(os.path.join(BASIS, "rankings", f"euler_{L}_*.json")))
    if not alt_f:
        print(f"  {L}: kein Altstand")
        continue
    alt = json.load(open(alt_f[-1], encoding="utf-8"))
    a_rows = alt.get("eintraege", [])
    n_rows = daten[f"{L}_DAILY_RANK"]["rows"]
    a_set = {r["username"] for r in a_rows}
    n_set = {r["username"] for r in n_rows}
    gleiche_platz = sum(1 for x, y in zip(a_rows, n_rows) if x["username"] == y["username"])
    dia_gleich = sum(1 for x, y in zip(a_rows, n_rows)
                     if x["username"] == y["username"] and x["diamanten"] == y["diamanten"])
    print(f"  {L}: alt={len(a_set)} neu={len(n_set)} | Schnittmenge={len(a_set & n_set)} "
          f"| neu hinzu={len(n_set - a_set)} | raus={len(a_set - n_set)} "
          f"| Platz identisch={gleiche_platz}/20 | Platz+Diamanten identisch={dia_gleich}/20"
          f" | alt-Zeit={alt.get('abgerufen')}")

# ---- Datenqualitaet: Ueberlappung zwischen Laendern ----
print("\n=== Ueberlappung DAILY_RANK zwischen den 8 Laendern (aktueller Abruf) ===")
sets = {l.upper(): {r["username"] for r in daten[f"{l.upper()}_DAILY_RANK"]["rows"]} for l in LAENDER}
print("      " + "".join(f"{l:>6}" for l in sets))
for a in sets:
    print(f"  {a:4s}" + "".join(f"{len(sets[a] & sets[b]):6d}" for b in sets))
alle = collections.Counter()
for s in sets.values():
    alle.update(s)
print(f"\n  Summe Zeilen: {sum(len(s) for s in sets.values())}  ->  einzigartige Creator: {len(alle)}")
print("  Creator in mehreren Laenderlisten (Top 15):")
for u, c in alle.most_common(15):
    if c > 1:
        print(f"    {c}x @{u}")

print("\n=== region-Feld je Land (verrat, welchem Pool der Creator zugeordnet ist) ===")
for l in LAENDER:
    k = f"{l.upper()}_DAILY_RANK"
    print(f"  {l.upper()}: {dict(collections.Counter(r['region'] for r in daten[k]['rows']))}")

print("\n=== FANS_TEAM_RANK vs DAILY_RANK: neue Creator? ===")
d_all = set()
f_all = set()
for l in LAENDER:
    d_all |= {r["username"] for r in daten[f"{l.upper()}_DAILY_RANK"]["rows"]}
    f_all |= {r["username"] for r in daten[f"{l.upper()}_FANS_TEAM_RANK"]["rows"]}
print(f"  DAILY einzigartig: {len(d_all)} | FANS_TEAM einzigartig: {len(f_all)}")
print(f"  Schnittmenge: {len(d_all & f_all)} | NUR in FANS_TEAM: {len(f_all - d_all)}")
print(f"  Gesamtausbeute beide Boards: {len(d_all | f_all)}")
print("  Beispiele nur in FANS_TEAM:", sorted(f_all - d_all)[:15])
