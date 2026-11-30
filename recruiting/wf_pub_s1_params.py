# Schritt 1: robots.txt + Basisabruf BA + Query-Parameter-Varianten
import json, os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import hole, parse, fp, BASIS

print("=== robots.txt ===")
r = hole("https://www.eulerstream.com/robots.txt", "wf_pub_robots.txt")
print(f"HTTP {r['code']}  {r['bytes']} B")
print(r["text"][:900])

print("\n=== Basis BA ===")
b = hole("https://www.eulerstream.com/leaderboards/country/ba", "wf_pub_ba_basis.html")
rows, roh = parse(b["text"])
print(f"HTTP {b['code']}  {b['bytes']} B  {b['ms']} ms  cache={b['cache']!r} age={b['age']!r} date={b['date']!r}")
print(f"Eintraege: {len(rows)}  FP={fp(rows)}")
if rows:
    print(f"Platz1: @{rows[0]['username']} {rows[0]['diamanten']} | Platz20: @{rows[-1]['username']} {rows[-1]['diamanten']}")
basis_fp = fp(rows)
basis_n = len(rows)

# Hinweise im RSC-Text suchen
print("\n=== Signalwoerter im RSC-Blob ===")
for wort in ["total", "Sign in", "sign in", "hasMore", "page", "offset", "limit", "cursor",
             "next update", "nextUpdate", "updatedAt", "resets", "reset", "UTC", "timespan",
             "period", "league", "day", "week", "month", "searchParams", "revalidate"]:
    n = roh.count(wort)
    if n:
        print(f"  {wort!r}: {n}x")

print("\n--- Kontexte 'total' ---")
for m in list(re.finditer(r'.{70}total.{90}', roh))[:8]:
    print("   ", m.group(0).replace("\n", " "))
print("--- Kontexte 'reset|update' ---")
for m in list(re.finditer(r'.{80}(?:next update|nextUpdate|resets in|Resets|updated)[^"]{0,90}', roh, re.I))[:10]:
    print("   ", m.group(0).replace("\n", " "))

VARIANTEN = [
    "?page=2", "?page=1", "?offset=20", "?limit=50", "?limit=100",
    "?page=2&limit=50", "?date=2026-08-18", "?timespan=week", "?period=monthly",
    "?league=1", "?sort=followers", "?count=100", "?take=100", "?skip=20",
    "?p=2", "?rank=21", "?full=1", "?all=1", "?region=BA&limit=50",
]
print("\n=== Query-Varianten (Basis: %d Eintraege, FP %s) ===" % (basis_n, basis_fp))
erg = []
for q in VARIANTEN:
    u = "https://www.eulerstream.com/leaderboards/country/ba" + q
    rr = hole(u)
    if rr.get("fehler"):
        print(f"  {q:26s} FEHLER {rr['fehler']}")
        erg.append({"q": q, "code": None, "fehler": rr["fehler"]})
        continue
    rw, _ = parse(rr["text"])
    f = fp(rw)
    gleich = "IDENTISCH" if f == basis_fp else "ANDERS"
    print(f"  {q:26s} HTTP {rr['code']}  {rr['bytes']:7d} B  n={len(rw):3d}  {gleich}")
    erg.append({"q": q, "code": rr["code"], "bytes": rr["bytes"], "n": len(rw),
                "fp": f, "identisch": f == basis_fp,
                "top": rw[0]["username"] if rw else None})

with open(os.path.join(BASIS, "wf_pub_s1_params.json"), "w", encoding="utf-8") as f:
    json.dump({"basis": {"n": basis_n, "fp": basis_fp, "bytes": b["bytes"]}, "varianten": erg},
              f, ensure_ascii=False, indent=1)
print("\ngespeichert: wf_pub_s1_params.json")
