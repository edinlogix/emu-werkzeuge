# Schritt 15: /agencies (Agentur-Register, nicht im Sitemap) + Doku zu /webcast/rankings
import os, sys, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import hole, parse, rsc, BASIS

r = hole("https://www.eulerstream.com/agencies", "wf_pub_agencies.html")
print(f"/agencies HTTP {r['code']}  {r['bytes']} B")
roh = rsc(r["text"])
print(f"RSC {len(roh)} B")
# Agentur-Objekte suchen
for pat in [r'\{"[^"]{0,20}(?:agency|Agency)[^"]{0,20}":', r'"agencyName"', r'"agencies"',
            r'"creatorCount"', r'"totalDiamonds"', r'"name":"[^"]{2,40}","']:
    n = len(re.findall(pat, roh))
    if n:
        print(f"  Muster {pat}: {n}x")
print("\n--- Schluesselnamen im RSC (Top 40) ---")
keys = collections.Counter(re.findall(r'"([a-zA-Z_][a-zA-Z0-9_]{2,24})":', roh))
for k, v in keys.most_common(40):
    print(f"   {v:4d} {k}")
print("\n--- Textauszug ---")
t = re.sub(r"<script.*?</script>", " ", r["text"], flags=re.S)
t = re.sub(r"<[^>]+>", " ", t)
t = re.sub(r"\s+", " ", t)
print(t[:2500])

print("\n\n=== Doku /docs/api/tiktok-live (Retrieve Webcast rankings) ===")
d = hole("https://www.eulerstream.com/docs/api/tiktok-live", "wf_pub_docs_ttlive.html")
print(f"HTTP {d['code']} {d['bytes']} B")
t2 = re.sub(r"<script.*?</script>", " ", d["text"], flags=re.S)
t2 = re.sub(r"<style.*?</style>", " ", t2, flags=re.S)
t2 = re.sub(r"<[^>]+>", " ", t2)
for a, b in [("&#x27;", "'"), ("&quot;", '"'), ("&amp;", "&")]:
    t2 = t2.replace(a, b)
t2 = re.sub(r"\s+", " ", t2)
i = t2.find("Retrieve Webcast rankings GET /webcast/rankings")
if i < 0:
    i = t2.find("/webcast/rankings")
print(t2[i:i + 2600])
