# Schritt 3: sitemap.xml + /leaderboards (Uebersicht) + Suche nach weiteren Listentypen
import os, sys, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import hole, parse, rsc, fp, BASIS

print("=== sitemap.xml ===")
s = hole("https://www.eulerstream.com/sitemap.xml", "wf_pub_sitemap.xml")
print(f"HTTP {s['code']}  {s['bytes']} B  ctype={s['ctype']}")
locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", s["text"])
print(f"URLs im Sitemap: {len(locs)}")
if not locs:
    print(" Auszug:", s["text"][:600])
# evtl. Sitemap-Index
subs = re.findall(r"<sitemap>.*?<loc>\s*([^<\s]+)", s["text"], re.S)
if subs:
    print("Sitemap-Index mit Unterkarten:", subs)
    for u in subs[:6]:
        ss = hole(u)
        ll = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", ss["text"])
        print(f"  {u} -> HTTP {ss['code']} {ss['bytes']} B, {len(ll)} URLs")
        locs += ll

gruppen = collections.Counter()
for u in locs:
    p = re.sub(r"^https?://[^/]+", "", u)
    teile = [t for t in p.split("/") if t]
    gruppen["/" + "/".join(teile[:2]) if len(teile) > 1 else "/" + (teile[0] if teile else "")] += 1
print("\nPfadgruppen im Sitemap:")
for k, v in sorted(gruppen.items(), key=lambda x: -x[1]):
    print(f"  {v:5d}  {k}")
lb = sorted(u for u in locs if "/leaderboard" in u)
print(f"\n/leaderboards-URLs im Sitemap: {len(lb)}")
for u in lb[:120]:
    print("   ", u)
with open(os.path.join(BASIS, "wf_pub_sitemap_urls.json"), "w", encoding="utf-8") as f:
    json.dump({"alle": locs, "leaderboards": lb}, f, indent=1)

print("\n=== /leaderboards (Uebersicht) ===")
g = hole("https://www.eulerstream.com/leaderboards", "wf_pub_leaderboards.html")
print(f"HTTP {g['code']}  {g['bytes']} B")
rows, roh = parse(g["text"])
print(f"Eintraege extrahiert: {len(rows)}")
if rows:
    for r in rows[:5]:
        print(f"   {r['rang']:3d} @{r['username']} {r['diamanten']} {r['region']}")
hrefs = sorted(set(re.findall(r'"(/[a-zA-Z0-9_\-/\.]{1,70})"', roh)))
lbh = [h for h in hrefs if "leaderboard" in h]
print(f"leaderboard-Links auf der Uebersicht: {len(lbh)}")
nichtcountry = [h for h in lbh if not h.startswith("/leaderboards/country/")]
print(" nicht-country:", nichtcountry)
for k in ["rankName", "total", "resetsAt", "league", "truncated", "isLatest"]:
    v = re.findall(r'"%s":"?([^",}]{0,40})' % k, roh)
    if v:
        print(f"  {k}: {collections.Counter(v)}")
