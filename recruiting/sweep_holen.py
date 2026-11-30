# Liga-Sweep: die 9 Serbien-Ligen als Roh-HTML nach tikleap_exporte holen.
# Menschliches Tempo (6-9 s Pause), genau ein Abruf pro Liga.
import os, re, sys, time, random, urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(BASIS, "tikleap_exporte")
os.makedirs(ZIEL, exist_ok=True)

LIGEN = ["d1", "d2", "d3", "d5", "c1", "c2", "c3", "c4", "c5"]
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36")

for i, liga in enumerate(LIGEN):
    url = f"https://www.tikleap.com/country/rs/league/{liga}"
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
    })
    with urllib.request.urlopen(req, timeout=45) as r:
        h = r.read().decode("utf-8", errors="replace")
    treffer = re.findall(
        r'<a[^>]+class="[^"]*ranklist-table-row[^"]*"[^>]+href="[^"]*?/profile/([\w\.\-]{2,30})"',
        h, re.I)
    pfad = os.path.join(ZIEL, f"League {liga.upper()} TikTok Serbia.html")
    with open(pfad, "w", encoding="utf-8") as f:
        f.write(h)
    print(f"{liga.upper()}: {len(treffer)} Zeilen -> {os.path.basename(pfad)}")
    with open(os.path.join(BASIS, f"sweep_handles_{liga}.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(treffer) + "\n")
    if i < len(LIGEN) - 1:
        time.sleep(random.uniform(6, 9))
print("fertig")
