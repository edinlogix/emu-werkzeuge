# Schritt 11: Welches Board liefert die BASIS-URL /leaderboards/country/<cc> wirklich?
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import hole, parse, rsc, fp, BASIS

for cc in ["ba", "mk", "si", "hr", "al"]:
    for suf in ["", "/DAILY_RANK", "/FANS_TEAM_RANK"]:
        r = hole(f"https://www.eulerstream.com/leaderboards/country/{cc}{suf}")
        roh = rsc(r["text"])
        rows, _ = parse(r["text"])
        # Metablock roh anzeigen: alles zwischen "total": und "headingLines"
        m = re.search(r'"total":\d+.{0,200}?"truncated":\w+', roh)
        sel = re.search(r'"selectedRegion":"(\w*)"', roh)
        rn = re.search(r'"rankName":"([^"]*)"', roh)
        ra = re.search(r'"resetsAt":"?([^",]*)"?', roh)
        print(f"{cc}{suf or ' (BASIS)':16s} n={len(rows):3d} "
              f"rankName={rn.group(1) if rn else '-':16s} "
              f"resetsAt={ra.group(1) if ra else '-':26s} "
              f"selRegion={sel.group(1) if sel else '-':3s} "
              f"top=@{rows[0]['username'] if rows else '-'} {rows[0]['diamanten'] if rows else ''}")
    print()
