# Schritt 19: Welche Felder tragen die Creator-Objekte wirklich? (lokale HTMLs, kein Abruf)
import os, sys, re, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import rsc, BASIS

felder = collections.Counter()
beispiele = {}
n_obj = 0
for f in glob.glob(os.path.join(BASIS, "wf_pub_*.html")) + [os.path.join(BASIS, "wf_euler_ba.html")]:
    roh = rsc(open(f, encoding="utf-8").read())
    for m in re.finditer(r'\{"rank":\d+,.{0,900}?"followerCount":\d+\}', roh):
        s = m.group(0)
        n_obj += 1
        ks = re.findall(r'"([a-zA-Z_][a-zA-Z0-9_]*)":', s)
        felder.update(set(ks))
        for k in ks:
            mm = re.search(r'"%s":\s*("[^"]{0,70}"|-?[\d\.]+|\w+)' % re.escape(k), s)
            beispiele.setdefault(k, mm.group(1) if mm else "(?)")

print(f"{n_obj} Creator-Objekte aus {len(glob.glob(os.path.join(BASIS,'wf_pub_*.html')))+1} HTML-Dateien\n")
print(f"{'Feld':22s} {'Vorkommen':>10s}  Beispiel")
for k, v in felder.most_common():
    print(f"{k:22s} {v:10d}  {beispiele[k][:70]}")
print(f"\nFelder, die in JEDEM Objekt stehen: "
      f"{sorted(k for k, v in felder.items() if v == n_obj)}")
print(f"Felder, die NICHT ueberall stehen: "
      f"{ {k: v for k, v in felder.items() if v != n_obj} }")

print("\n=== scoreDescription vs score, USD-Umrechnung ===")
roh = rsc(open(os.path.join(BASIS, "wf_pub_ba_basis.html"), encoding="utf-8").read())
for m in list(re.finditer(r'"uniqueId":"([\w\.\-]+)".{0,200}?"score":(\d+),"scoreDescription":"([^"]*)"', roh))[:6]:
    u, s, sd = m.groups()
    print(f"  @{u:22s} score={s:>8s} scoreDescription={sd:>8s} -> USD*0.005={int(s)*0.005:8.2f}")
print("  (USD-Spalte der Seite = score * 0.005, also ableitbar, kein eigenes Feld)")
