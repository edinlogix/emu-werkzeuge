# wf_feedapi_bks2.py
# Schaerfere BKS-Messung ueber ALLE via Feed-API gefundenen Creator
# (HR-Pool + neue aus SI/DE). Kein Netzverkehr, rein lokale Auswertung.
import json, os, re
from collections import Counter

BASIS = os.path.dirname(os.path.abspath(__file__))
alle = {}
for d in ("wf_creators.json", "wf_deep_creators.json"):
    p = os.path.join(BASIS, d)
    if os.path.exists(p):
        for u, c in json.load(open(p, encoding="utf-8")).items():
            alle.setdefault(u, dict(c, quelle="HR"))
p = os.path.join(BASIS, "wf_laender.json")
if os.path.exists(p):
    for lz in json.load(open(p, encoding="utf-8"))["laeufe"]:
        for u, c in (lz.get("neu_vs_hr") or {}).items():
            alle.setdefault(u, dict(c, quelle=lz["land"]))

SR_KYR = set("јљњђћџЈЉЊЂЋЏ")
KYR_ANY = re.compile(r"[Ѐ-ӿ]")
DIA_STARK = set("ćđĆĐ")
DIA_WEICH = set("šžčŠŽČ")
FLAGGEN = ["\U0001F1E7\U0001F1E6", "\U0001F1F7\U0001F1F8",
           "\U0001F1ED\U0001F1F7", "\U0001F1F2\U0001F1EA"]
WOERTER = r"""zivot|život|ljubav|srce|dusa|duša|dusu|hvala|pozdrav|prijatelj|drug|druzenje|druženje|
volim|nevolim|vjerujem|verujem|naucio|naučio|nista|ništa|uvijek|uvek|samo\b|kakva|takva|repriz|
mama|tata|brat|seka|sestra|dijete|dite|momak|djevojk|cura\b|curo\b|ludo|luda|mala\b|malo\b|
kafan|kafa\b|rakij|pjesm|pesma|muzik|narodn|tambur|sevdah|garav|bubamar|skorpij|tapka|
uzivo|uživo|svaki dan|pratim|komsij|komšij|brate|duso|dušo|
bosna|bosanac|bosanka|srbij|srbin|srpski|sarajevo|beograd|banja luka|tuzla|mostar|novi sad|
hercegovin|crna gora|podgorica|zenica|bihac|bihać|brcko|brčko|zagreb|split|rijeka|dalmac|
slavonij|hrvatska|balkan|juzni|južni|nas\b|nasa|naša|moja\b|moje\b|dobro jutro|dobar dan|
ne mogu|hocu|hoću|neces|nećeš|jebo|majke mi|bogati|bolan|jarane|raja\b|ekipa"""
WORT_RE = re.compile("|".join(w.strip() for w in WOERTER.split("|") if w.strip()),
                     re.IGNORECASE | re.VERBOSE)
# Sprachen die aehnlich aussehen -> nicht BKS
FREMD = re.compile(r"[؀-ۿऀ-ॿ一-鿿぀-ヿ฀-๿]")

tiers = {"stark": [], "mittel": [], "schwach": [], "kein": []}
for u, c in alle.items():
    txt = f"{u} {c.get('n') or ''} {c.get('b') or ''} {c.get('t') or ''}"
    tl = txt.lower()
    hat_kyr_sr = any(ch in SR_KYR for ch in txt)
    hat_dia_s = any(ch in DIA_STARK for ch in txt)
    hat_dia_w = any(ch in DIA_WEICH for ch in txt)
    treffer = WORT_RE.findall(tl)
    hat_flagge = any(f in txt for f in FLAGGEN)
    hat_fremd = bool(FREMD.search(txt))
    rec = dict(c, u=u, wort_treffer=sorted(set(treffer))[:6])
    if hat_kyr_sr or len(set(treffer)) >= 2 or (hat_dia_s and treffer):
        tiers["stark"].append(rec)
    elif treffer or (hat_dia_s and not hat_fremd):
        tiers["mittel"].append(rec)
    elif (hat_flagge and not hat_fremd) or hat_dia_w:
        tiers["schwach"].append(rec)
    else:
        tiers["kein"].append(rec)

ges = len(alle)
print(f"Creator gesamt (alle Feed-Aufrufe, HR+SI+DE): {ges}")
print("Quellen:", Counter(c["quelle"] for c in alle.values()))
for t in ("stark", "mittel", "schwach", "kein"):
    n = len(tiers[t])
    print(f"  {t:8}: {n:>4}  ({100*n/ges:.0f}%)")
bks = tiers["stark"] + tiers["mittel"]
print(f"=> BKS-Signal (stark+mittel): {len(bks)} von {ges} = {100*len(bks)/ges:.0f}%")
print(f"=> nach Quelle:", Counter(r["quelle"] for r in bks))

bks.sort(key=lambda r: -(r.get("f") or 0))
print("\n-- Top 30 BKS-Creator (Follower) --")
for r in bks[:30]:
    print(f" {r['u']:<26} f={r.get('f')!s:>7} live={r.get('v')!s:>5} q={r['quelle']:<2} "
          f"| {(r.get('n') or '')[:20]:<20} | {','.join(r['wort_treffer'])[:34]}")
print("\n-- 'kein Signal' Stichprobe (Kontrolle) --")
for r in tiers["kein"][:15]:
    print(f" {r['u']:<26} q={r['quelle']:<2} | {(r.get('n') or '')[:20]:<20} | {(r.get('b') or '')[:38]}")

json.dump({"gesamt": ges, "tiers": {k: [x["u"] for x in v] for k, v in tiers.items()},
           "bks_details": bks},
          open(os.path.join(BASIS, "wf_bks2.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
