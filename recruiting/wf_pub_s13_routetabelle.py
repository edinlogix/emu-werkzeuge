# Schritt 13: Route/Tarif-Tabelle der Preisseite auswerten (lokale Datei, kein Abruf)
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import BASIS

h = open(os.path.join(BASIS, "wf_pub_pricing.html"), encoding="utf-8").read()
# Tabellenzeilen
zeilen = re.findall(r"<tr[^>]*>(.*?)</tr>", h, re.S)
print(f"{len(zeilen)} Tabellenzeilen gefunden\n")


def zellen(z):
    out = []
    for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", z, re.S):
        c = re.sub(r"<svg.*?</svg>", lambda m: ("JA" if ("check" in m.group(0).lower() or
                                                        "M20 6" in m.group(0) or
                                                        "m9 12" in m.group(0).lower()) else "NEIN"),
                   c, flags=re.S)
        c = re.sub(r"<[^>]+>", " ", c)
        c = re.sub(r"&#x27;|&quot;|&amp;", "'", c)
        out.append(re.sub(r"\s+", " ", c).strip())
    return out


kopf = None
for z in zeilen:
    cs = zellen(z)
    if not cs:
        continue
    if kopf is None and ("Route" in " ".join(cs) or "Community" in " ".join(cs)):
        kopf = cs
        print("KOPF:", cs)
        continue
    txt = " ".join(cs)
    if "rankings" in txt or "leaderboard" in txt.lower() or "rank_name" in txt:
        print(" ", cs)

print("\n--- Rohsuche: alle Tabellenzeilen mit 'rankings' ---")
for m in re.finditer(r"<tr[^>]*>.{0,2200}?rankings.{0,2200}?</tr>", h, re.S):
    s = re.sub(r"<svg[^>]*>.*?</svg>", "[IKON]", m.group(0), flags=re.S)
    s = re.sub(r"<[^>]+>", " | ", s)
    s = re.sub(r"(\s*\|\s*)+", " | ", s)
    print("  ", re.sub(r"\s+", " ", s)[:400])

print("\n--- Plan-Spaltennamen + Zaehlung der Icons in rankings-Zeilen ---")
for m in re.finditer(r"<tr[^>]*>(.{0,3000}?rankings.{0,3000}?)</tr>", h, re.S):
    z = m.group(1)
    pfad = re.search(r"(/webcast/rankings[^<\s\"]*)", z)
    tds = re.findall(r"<td[^>]*>(.*?)</td>", z, re.S)
    marks = []
    for td in tds[1:]:
        if re.search(r"lucide-check|M20 6 9 17l-5-5", td):
            marks.append("JA")
        elif re.search(r"lucide-x|M18 6 6 18|m6 6 12 12", td):
            marks.append("--")
        elif re.search(r"<svg", td):
            marks.append("?svg")
        else:
            marks.append(re.sub(r"<[^>]+>", "", td).strip()[:12] or ".")
    print(f"  {pfad.group(1) if pfad else '?':60s} {marks}")
