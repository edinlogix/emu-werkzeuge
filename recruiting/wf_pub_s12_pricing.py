# Schritt 12: /pricing lesen -- was kostet der Ranking-Katalog-Zugang?
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import hole, BASIS


def text(h):
    t = re.sub(r"<script.*?</script>", " ", h, flags=re.S)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    for a, b in [("&#x27;", "'"), ("&quot;", '"'), ("&amp;", "&"), ("&nbsp;", " ")]:
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t).strip()


for url, datei in [("https://www.eulerstream.com/pricing", "wf_pub_pricing.html"),
                   ("https://www.eulerstream.com/docs/api-key-usage", "wf_pub_keyusage.html")]:
    r = hole(url, datei)
    print(f"\n===== {url}  HTTP {r['code']}  {r['bytes']} B =====")
    t = text(r["text"])
    for pat in ["Ranking Catalog", "Catalog", "Catalogue", "Community", "Business", "Enterprise",
                "requests/day", "per day", "$", "USD", "add-on", "Add-on", "Add-On", "rate limit"]:
        ms = [m.group(0) for m in re.finditer(r".{110}" + re.escape(pat) + r".{170}", t)]
        if ms:
            print(f"--- {pat} ({len(ms)}x)")
            for m in ms[:3]:
                print("   ...", m.strip(), "...")
