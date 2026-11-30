import urllib.request, time, os, sys, random
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
ROH   = os.path.join(BASIS, "sweep_roh_20260921")
ZIEL  = os.path.join(BASIS, "tikleap_exporte")
LIGEN = ["d1","d2","d3","d5","c1","c2","c3","c4","c5"]   # D4 bewusst ausgeschlossen
HDR = {"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
       "Accept-Language":"de-DE,de;q=0.9,en;q=0.8"}
sys.path.insert(0, BASIS)
from sweep_roh_zu_html import konvertiere

for i, liga in enumerate(LIGEN):
    url = f"https://www.tikleap.com/country/rs/league/{liga}"
    h = urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=40).read().decode("utf-8","replace")
    roh = os.path.join(ROH, f"{liga}.html")
    open(roh, "w", encoding="utf-8").write(h)
    ziel = os.path.join(ZIEL, f"League {liga.upper()} TikTok Serbia.html")
    n = konvertiere(roh, ziel)
    print(f"{liga.upper()}: {len(h)} Zeichen roh -> {n} Creator")
    if i < len(LIGEN)-1:
        time.sleep(random.uniform(5,10))
