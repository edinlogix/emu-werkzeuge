# Schritt 6: Docs-Text zu Rankings genauer lesen (nur lokal gespeicherte Datei, kein neuer Abruf)
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import BASIS

h = open(os.path.join(BASIS, "wf_pub_docs_rankings.html"), encoding="utf-8").read()
t = re.sub(r"<script.*?</script>", " ", h, flags=re.S)
t = re.sub(r"<style.*?</style>", " ", t, flags=re.S)
t = re.sub(r"<[^>]+>", " ", t)
for a, b in [("&#x27;", "'"), ("&quot;", '"'), ("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&#123;", "{"), ("&#125;", "}")]:
    t = t.replace(a, b)
t = re.sub(r"[ \t]+", " ", t)
i = t.find("Endpoints GET /webcast/rankings")
print("--- Docs-Fliesstext ab 'Endpoints' ---")
print(t[i:i + 6000] if i > 0 else t[-6000:])

print("\n\n--- Alle /webcast/... Pfade im HTML ---")
pf = sorted(set(re.findall(r"/webcast/[A-Za-z0-9_{}/\-\.]+", h)))
for p in pf:
    print("  ", p)

print("\n--- Tarif-/Plan-Hinweise ---")
for pat in ["catalogue", "catalog", "paid plan", "Community", "Business", "Enterprise",
            "Ranking Catalog", "requires", "add-on", "addon", "free plan"]:
    for m in list(re.finditer(r".{120}" + re.escape(pat) + r".{160}", t))[:3]:
        print(f"  [{pat}] ...{m.group(0).strip()}...")
