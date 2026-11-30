# Schritt 5: ME/XK-Leerseiten pruefen, 200er-Kandidaten inspizieren, Docs-Rankings lesen
import os, sys, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import hole, parse, rsc, BASIS

print("=== ME-Seite: was steht drin? ===")
m = hole("https://www.eulerstream.com/leaderboards/country/me", "wf_pub_me.html")
roh = rsc(m["text"])
print(f"HTTP {m['code']} {m['bytes']} B, RSC {len(roh)} B")
for k in ["total", "rankName", "resetsAt", "truncated", "isLatest", "region", "rankings", "entries"]:
    v = re.findall(r'"%s":"?([^",}\]]{0,40})' % k, roh)
    if v:
        print(f"  {k}: {collections.Counter(v)}")
for pat in ["No ", "no data", "empty", "not found", "Montenegro", "headingLines", "tagline"]:
    for mm in list(re.finditer(r".{40}" + re.escape(pat) + r".{80}", roh))[:2]:
        print(f"  [{pat}] ", mm.group(0).replace("\n", " "))

print("\n=== /leaderboards/country/ba/emilianorantza (HTTP 200?) ===")
c = hole("https://www.eulerstream.com/leaderboards/country/ba/emilianorantza", "wf_pub_catchall.html")
rc = rsc(c["text"])
print(f"HTTP {c['code']} {c['bytes']} B, RSC {len(rc)} B")
print("  '404'/'not found' im Text:", bool(re.search(r"404|not found|couldn.t find", rc, re.I)))
for mm in list(re.finditer(r".{50}(?:404|not found|doesn't exist|couldn't find).{80}", rc, re.I))[:4]:
    print("   ", mm.group(0).replace("\n", " "))
print("  Vorkommen 'emilianorantza':", rc.count("emilianorantza"))
for mm in list(re.finditer(r".{60}emilianorantza.{60}", rc))[:3]:
    print("   ", mm.group(0).replace("\n", " "))

print("\n=== Docs: /docs/api/tiktok-live-rankings/leaderboards ===")
d = hole("https://www.eulerstream.com/docs/api/tiktok-live-rankings/leaderboards",
         "wf_pub_docs_rankings.html")
print(f"HTTP {d['code']} {d['bytes']} B")
t = re.sub(r"<script.*?</script>", " ", d["text"], flags=re.S)
t = re.sub(r"<style.*?</style>", " ", t, flags=re.S)
t = re.sub(r"<[^>]+>", " ", t)
t = re.sub(r"&#x27;", "'", t)
t = re.sub(r"&quot;", '"', t)
t = re.sub(r"\s+", " ", t).strip()
print(t[:4000])
