# Schritt 16: Aktualisierungstakt. BA+RS DAILY_RANK alle ~5 Minuten, 5 Runden.
# Erkennt, ob und wann sich Diamantenwerte innerhalb des Tages aendern.
import os, sys, re, json, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import hole, parse, rsc, fp, BASIS

RUNDEN, ABSTAND = 5, 300
LAENDER = ["ba", "rs"]
log = []
for i in range(RUNDEN):
    if i:
        time.sleep(ABSTAND)
    for cc in LAENDER:
        r = hole(f"https://www.eulerstream.com/leaderboards/country/{cc}/DAILY_RANK")
        if r.get("fehler"):
            log.append({"runde": i, "land": cc, "fehler": r["fehler"]})
            print(f"R{i} {cc}: FEHLER {r['fehler']}", flush=True)
            continue
        roh = rsc(r["text"])
        rows, _ = parse(r["text"])
        ra = re.search(r'"resetsAt":"?([^",]*)"?', roh)
        e = {"runde": i,
             "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
             "land": cc.upper(), "n": len(rows), "fp": fp(rows), "bytes": r["bytes"],
             "resetsAt": ra.group(1) if ra else None,
             "summe_diamanten": sum(x["diamanten"] for x in rows),
             "top": (rows[0]["username"], rows[0]["diamanten"]) if rows else None,
             "platz20": (rows[-1]["username"], rows[-1]["diamanten"]) if rows else None,
             "handles": [x["username"] for x in rows]}
        log.append(e)
        print(f"R{i} {e['utc']} {e['land']}: n={e['n']} FP={e['fp']} "
              f"Summe={e['summe_diamanten']:,} top={e['top']} p20={e['platz20']}", flush=True)
    json.dump(log, open(os.path.join(BASIS, "wf_pub_s16_takt.json"), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)

print("\n=== Auswertung ===", flush=True)
for cc in ["BA", "RS"]:
    reihe = [e for e in log if e.get("land") == cc and "fp" in e]
    print(f"{cc}: {len(reihe)} Messungen, verschiedene Fingerprints: "
          f"{len({e['fp'] for e in reihe})}")
    for a, b in zip(reihe, reihe[1:]):
        gl = a["fp"] == b["fp"]
        dif = b["summe_diamanten"] - a["summe_diamanten"]
        neu = set(b["handles"]) - set(a["handles"])
        print(f"   {a['utc'][11:19]} -> {b['utc'][11:19]}: "
              f"{'unveraendert' if gl else 'GEAENDERT'} dSumme={dif:+,} neue Handles={sorted(neu)}")
