# Schritt 7: rank_name/league-Enums aus der Doku + dynamische Route /leaderboards/country/<land>/<rankName>
import os, sys, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import hole, parse, rsc, fp, BASIS

h = open(os.path.join(BASIS, "wf_pub_docs_rankings.html"), encoding="utf-8").read()
print("=== Kandidaten fuer rank_name-Enum in der Doku ===")
cand = collections.Counter(re.findall(r'"?([A-Z][A-Z_]{3,30}_RANK)"?', h))
print("  *_RANK:", dict(cand))
cand2 = collections.Counter(re.findall(r'\\?"((?:DAILY|WEEKLY|MONTHLY|HOURLY|SALE|GIFT|POPULARITY|RISING|NEW)[A-Z_]*)\\?"', h))
print("  Zeitraum-artig:", dict(cand2))
print("=== league-Kandidaten ===")
lg = collections.Counter(re.findall(r'\\?"(LEAGUE[A-Z_]*|[A-Z]+_LEAGUE|TIER[_A-Z0-9]*)\\?"', h))
print(" ", dict(lg))
for pat in ["rank_name", "rankName", "enum"]:
    for m in list(re.finditer(r'.{60}' + pat + r'.{220}', h))[:6]:
        s = m.group(0).replace("\\n", " ")
        print(f"  [{pat}] ...{s}...")

print("\n=== Enums via /leaderboards-Uebersichtsseite (RSC) ===")
g = open(os.path.join(BASIS, "wf_pub_leaderboards.html"), encoding="utf-8").read()
rg = rsc(g)
print("  *_RANK:", dict(collections.Counter(re.findall(r'"([A-Z][A-Z_]{3,30}_RANK)"', rg))))
print("  league:", dict(collections.Counter(re.findall(r'"league":"?([^",}]{0,30})', rg))))
print("  Routen-Baum:")
for m in list(re.finditer(r'\["rankName"[^\]]{0,120}\]', rg))[:5]:
    print("   ", m.group(0))
for m in list(re.finditer(r'"leagues"', rg))[:1]:
    print("    'leagues' kommt vor:", rg.count('"leagues"'), "x")
for m in list(re.finditer(r'.{80}leagues.{120}', rg))[:6]:
    print("    ...", m.group(0).replace("\n", " "))

print("\n=== Dynamische Route /leaderboards/country/ba/<segment> ===")
basis_html = open(os.path.join(BASIS, "wf_pub_ba_basis.html"), encoding="utf-8").read()
basis_rows, _ = parse(basis_html)
basis_fp = fp(basis_rows)
SEG = ["leagues", "daily", "weekly", "monthly", "hourly", "DAILY_RANK", "WEEKLY_RANK",
       "MONTHLY_RANK", "SALE_RANK", "daily_rank", "all", "rising", "gifters"]
erg = []
for s in SEG:
    r = hole(f"https://www.eulerstream.com/leaderboards/country/ba/{s}")
    if r.get("fehler"):
        print(f"  /{s:14s} FEHLER {r['fehler']}")
        continue
    rows, roh = parse(r["text"])
    is404 = bool(re.search(r'"children":"404: This page could not be found', roh))
    f = fp(rows)
    mark = "404-Seite" if is404 else ("IDENT-zur-Basis" if f == basis_fp else "ECHTE ANDERE DATEN")
    print(f"  /{s:14s} HTTP {r['code']:3d}  {r['bytes']:7d} B  n={len(rows):3d}  {mark}")
    erg.append({"segment": s, "code": r["code"], "bytes": r["bytes"], "n": len(rows),
                "ist_404_seite": is404, "fp": f, "identisch_basis": f == basis_fp,
                "top": rows[0]["username"] if rows else None})
with open(os.path.join(BASIS, "wf_pub_s7_segmente.json"), "w", encoding="utf-8") as f2:
    json.dump(erg, f2, indent=1)
