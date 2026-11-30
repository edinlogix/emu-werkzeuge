# Schritt 18: Ausbeute-Rechnung. Wie viele einzigartige Creator liefert ein Tageslauf?
import os, sys, json, glob, collections, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import BASIS

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
LAENDER = ["BA", "RS", "HR", "SI", "MK", "AL", "BG", "GR"]
snap = json.load(open(os.path.join(BASIS, "wf_pub_snap_T2.json"), encoding="utf-8"))

daily, fans = {}, {}
for L in LAENDER:
    daily[L] = [r["username"] for r in snap[f"{L}_DAILY_RANK"]["rows"]]
    fans[L] = [r["username"] for r in snap[f"{L}_FANS_TEAM_RANK"]["rows"]]

d_u = set(itertools.chain(*daily.values()))
f_u = set(itertools.chain(*fans.values()))
print("=== Ein Tageslauf, 8 BK-Laender ===")
print(f" Nur DAILY_RANK      : {sum(len(v) for v in daily.values()):3d} Zeilen -> {len(d_u):3d} einzigartig  (16 URLs? nein: 8)")
print(f" Nur FANS_TEAM_RANK  : {sum(len(v) for v in fans.values()):3d} Zeilen -> {len(f_u):3d} einzigartig")
print(f" Beide Boards        : {sum(len(v) for v in daily.values())+sum(len(v) for v in fans.values()):3d} Zeilen -> {len(d_u | f_u):3d} einzigartig")
print(f" Zusatznutzen FANS_TEAM: +{len(f_u - d_u)} Creator ({len(f_u-d_u)/max(len(d_u),1)*100:.0f}% mehr)")

print("\n=== Grenznutzen je Land (DAILY, Reihenfolge BA,RS,HR,BG,MK,SI,AL,GR) ===")
ORD = ["BA", "RS", "HR", "BG", "MK", "SI", "AL", "GR"]
kum = set()
for L in ORD:
    vor = len(kum)
    kum |= set(daily[L])
    print(f"  +{L}: {len(daily[L]):2d} Zeilen -> kumuliert {len(kum):3d} (Zuwachs {len(kum)-vor:2d})")
print("\n=== Grenznutzen je Land (FANS_TEAM) ===")
kum2 = set()
for L in ORD:
    vor = len(kum2)
    kum2 |= set(fans[L])
    print(f"  +{L}: {len(fans[L]):2d} Zeilen -> kumuliert {len(kum2):3d} (Zuwachs {len(kum2)-vor:2d})")

print("\n=== Vormittagslauf (Basis-URL, gemischte Boards) vs heute beide Boards ===")
alt = set()
for L in LAENDER:
    fs = sorted(glob.glob(os.path.join(BASIS, "rankings", f"euler_{L}_*.json")))
    if fs:
        alt |= {r["username"] for r in json.load(open(fs[-1], encoding="utf-8")).get("eintraege", [])}
neu = d_u | f_u
print(f"  Vormittag (8 URLs, gemischt): {len(alt)} einzigartig")
print(f"  Heute (16 URLs, saubere Boards): {len(neu)} einzigartig")
print(f"  Vereinigung: {len(alt | neu)}  | im Vormittag verpasst: {len(neu - alt)} | nur im Vormittag: {len(alt - neu)}")

print("\n=== Frischezustand je Board (resetsAt) ===")
HEUTE = "2026-08-19"
for L in LAENDER:
    for b in ["DAILY_RANK", "FANS_TEAM_RANK"]:
        s = snap[f"{L}_{b}"]
        ra = s.get("resetsAt", "-")
        alt_tage = "?" if ra in ("-", None) else ("AKTUELL" if ra[:10] == HEUTE else f"{(int(HEUTE[8:10])-int(ra[8:10]))} Tag(e) alt")
        print(f"  {L}/{b:14s} n={s['n']:3d} resetsAt={ra:26s} {alt_tage}")
