# wf_feedapi_auswert.py
# Wertet die gesammelten Creator aus wf_creators.json + wf_deep_creators.json aus:
# Union, BKS-Klassifikation (bks_filter), Follower/Zuschauer-Verteilung.
import json, os, sys
BASIS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASIS)
from bks_filter import bks_score

alle = {}
for datei in ("wf_creators.json", "wf_deep_creators.json"):
    p = os.path.join(BASIS, datei)
    if os.path.exists(p):
        for u, c in json.load(open(p, encoding="utf-8")).items():
            alle.setdefault(u, c)

bks, rest = [], []
for u, c in alle.items():
    ist, land, konf = bks_score(u, c.get("n") or "", c.get("b") or "", None)
    # Titel des Streams zusaetzlich pruefen (oft BKS-Text)
    if not ist:
        ist2, land2, konf2 = bks_score("", "", c.get("t") or "", None)
        if ist2:
            ist, land, konf = ist2, land2, max(1, konf2 - 1)
    rec = dict(c, u=u, land=land, konf=konf)
    (bks if ist else rest).append(rec)

bks.sort(key=lambda r: -(r.get("f") or 0))
print(f"Creator gesamt (Union aller Feed-Aufrufe): {len(alle)}")
print(f"davon BKS-verdaechtig: {len(bks)}  ({100*len(bks)/max(1,len(alle)):.0f}%)")
from collections import Counter
print("Laendertipp:", Counter(r["land"] for r in bks))
print("Konfidenz:", Counter(r["konf"] for r in bks))
print("\n-- Top BKS-Treffer nach Follower --")
for r in bks[:25]:
    print(f" {r['u']:<24} f={r.get('f')!s:>8} live={r.get('v')!s:>5} {r['land']}/{r['konf']} "
          f"| {(r.get('n') or '')[:22]:<22} | {(r.get('b') or '')[:45]}")
print("\n-- Stichprobe Nicht-BKS (Kontrolle) --")
for r in rest[:12]:
    print(f" {r['u']:<24} f={r.get('f')!s:>8} | {(r.get('n') or '')[:22]:<22} | {(r.get('b') or '')[:40]}")

json.dump({"gesamt": len(alle), "bks": bks}, open(os.path.join(BASIS, "wf_bks.json"), "w",
          encoding="utf-8"), ensure_ascii=False, indent=1)
