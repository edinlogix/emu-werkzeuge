# Schritt 2: Struktur der BA-Seite auswerten (resetsAt, rankName, league, interne Links)
import os, sys, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import rsc, BASIS

html = open(os.path.join(BASIS, "wf_pub_ba_basis.html"), encoding="utf-8").read()
roh = rsc(html)
print(f"HTML {len(html)} B -> RSC-Blob {len(roh)} B")

print("\n=== resetsAt / Metablock ===")
for m in re.finditer(r'"total":\d+.{0,300}', roh):
    print(" ", m.group(0)[:330])

print("\n=== rankName-Werte ===")
print(" ", collections.Counter(re.findall(r'"rankName":"([^"]*)"', roh)))
print("=== league-Werte ===")
print(" ", collections.Counter(re.findall(r'"league":"?([^",]*)"?', roh)))
print("=== rankType / type / interval ===")
for k in ["rankType", "interval", "granularity", "timeframe", "scope", "periodType"]:
    v = re.findall(r'"%s":"?([^",]{0,30})' % k, roh)
    if v:
        print(f"  {k}: {collections.Counter(v)}")

print("\n=== Alle Felder eines Creator-Objekts (erstes) ===")
m = re.search(r'\{"rank":1,.*?\}(?=,\{"rank":2)', roh)
if m:
    print(" ", m.group(0)[:800])

print("\n=== interne Links (href) ===")
hrefs = set(re.findall(r'"(/[a-zA-Z0-9_\-/\[\]\.]{1,60})"', roh))
lb = sorted(h for h in hrefs if "leaderboard" in h.lower())
print(f" leaderboard-artige: {len(lb)}")
for h in lb:
    print("   ", h)
andere = sorted(h for h in hrefs if "leaderboard" not in h.lower())
print(f" andere Pfade ({len(andere)}), Auszug:")
for h in andere[:80]:
    print("   ", h)

print("\n=== Laender-/Regionslisten im Blob ===")
regs = collections.Counter(re.findall(r'"region":"([A-Z]{2})"', roh))
print(" region-Werte:", dict(regs))
codes = re.findall(r'"(?:code|countryCode|country)":"([a-z]{2})"', roh)
print(" country-codes:", collections.Counter(codes))

print("\n=== 'Sign in'-Gate ===")
for m in list(re.finditer(r'.{60}[Ss]ign in.{90}', roh))[:6]:
    print("   ", m.group(0).replace("\n", " "))
for m in list(re.finditer(r'.{60}full rankings.{60}', roh, re.I))[:6]:
    print("   ", m.group(0).replace("\n", " "))
