# Schritt 4: Gibt es oeffentliche Creator-Detailseiten? + ME-Test + Docs-Seite Rankings
import os, sys, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import hole, parse, rsc, BASIS

HANDLE = "emilianorantza"
NID = "6753663640065000454"

print("=== ME (Montenegro) ===")
for land in ["me", "xk"]:
    r = hole(f"https://www.eulerstream.com/leaderboards/country/{land}")
    if r.get("fehler"):
        print(f"  /{land}: FEHLER {r['fehler']}")
        continue
    rows, _ = parse(r["text"])
    print(f"  /leaderboards/country/{land}: HTTP {r['code']}  {r['bytes']} B  n={len(rows)}  final={r.get('final')}")

print("\n=== Kandidaten fuer Creator-Detailseiten (erwartet meist 404) ===")
KAND = [
    f"/user/{HANDLE}", f"/users/{HANDLE}", f"/creator/{HANDLE}", f"/creators/{HANDLE}",
    f"/profile/{HANDLE}", f"/@{HANDLE}", f"/live/{HANDLE}", f"/streamer/{HANDLE}",
    f"/user/{NID}", f"/leaderboards/user/{HANDLE}", f"/leaderboards/creator/{HANDLE}",
    f"/leaderboards/country/ba/{HANDLE}", f"/tools/find-tiktok-user-id?username={HANDLE}",
]
erg = []
for p in KAND:
    r = hole("https://www.eulerstream.com" + p)
    if r.get("fehler"):
        print(f"  {p:48s} FEHLER {r['fehler']}")
        erg.append({"pfad": p, "fehler": r["fehler"]})
        continue
    rows, roh = parse(r["text"])
    treffer = HANDLE in roh
    print(f"  {p:48s} HTTP {r['code']:3d}  {r['bytes']:7d} B  n={len(rows):3d}  handle_im_text={treffer}")
    erg.append({"pfad": p, "code": r["code"], "bytes": r["bytes"], "n": len(rows),
                "handle_im_text": treffer, "final": r.get("final")})

with open(os.path.join(BASIS, "wf_pub_s4_profile.json"), "w", encoding="utf-8") as f:
    json.dump(erg, f, indent=1)

print("\n=== Docs: Rankings-Endpunkt (oeffentliche Doku, /docs/... ist erlaubt) ===")
d = hole("https://www.eulerstream.com/docs/api/tiktok-live-rankings/leaderboards",
         "wf_pub_docs_rankings.html")
print(f"HTTP {d['code']}  {d['bytes']} B")
txt = re.sub(r"<[^>]+>", " ", d["text"])
txt = re.sub(r"\s+", " ", txt)
print(txt[:3500])
