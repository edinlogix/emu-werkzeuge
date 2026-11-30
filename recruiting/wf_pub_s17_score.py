# Schritt 17: Wie beschriftet die Seite den score? Diamanten vs Punkte je Board.
import os, sys, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import hole, parse, BASIS

for url in ["https://www.eulerstream.com/leaderboards/country/ba/DAILY_RANK",
            "https://www.eulerstream.com/leaderboards/country/ba/FANS_TEAM_RANK",
            "https://www.eulerstream.com/leaderboards/country/si",
            "https://www.eulerstream.com/leaderboards/country/mk"]:
    r = hole(url)
    h = r["text"]
    z = collections.Counter()
    for w in ["Diamonds", "Points", "Diamanten", "Punkte", "Coins", "Score"]:
        z[w] = len(re.findall(r">\s*[\d\.,KM]+\s*" + w, h)) or h.count(">" + w) or h.count(w)
    rows, _ = parse(h)
    # sichtbarer Text um den ersten Score
    m = re.search(r"([\d\.,]+[KM]?)\s*(Diamonds|Points)\b", re.sub(r"<[^>]+>", " ", h))
    print(f"{url[42:]:42s} n={len(rows):3d}  Beschriftung={m.group(0) if m else '?':16s}  "
          f"Zaehlung={{k:v for k,v in z.items() if v}}".replace("{k:v for k,v in z.items() if v}",
                                                               str({k: v for k, v in z.items() if v})))
