# Schritt 14: Tarif-Matrix korrekt auslesen.
# Haken-Icon: Pfad enthaelt "17.4571 9.45711" (Kreis mit Haken) -> enthalten
# Leerer Kreis (text-foreground/25) -> nicht enthalten
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf_pub_probe import BASIS

h = open(os.path.join(BASIS, "wf_pub_pricing.html"), encoding="utf-8").read()
zeilen = re.findall(r"<tr[^>]*>(.*?)</tr>", h, re.S)
SPALTEN = ["Community", "Business", "Webcast Premium", "Enterprise"]
tab = []
for z in zeilen:
    tds = re.findall(r"<td[^>]*>.*?</td>", z, re.S)
    if len(tds) < 6:
        continue
    name = re.sub(r"<[^>]+>", "", tds[0]).strip()
    pfad = re.sub(r"<[^>]+>", "", tds[1]).strip()
    marks = []
    for td in tds[2:6]:
        if "17.4571 9.45711" in td:
            marks.append("JA")
        elif "M12 22C6.47715" in td:
            marks.append("--")
        else:
            marks.append("?")
    tab.append((name, pfad, marks))

print(f"{len(tab)} Routenzeilen\n")
print(f"{'Route':44s} {'Pfad':66s} " + " ".join(f"{s[:10]:>10s}" for s in SPALTEN))
for name, pfad, marks in tab:
    stern = " <<<" if "ranking" in pfad.lower() else ""
    print(f"{name[:43]:44s} {pfad[:65]:66s} " + " ".join(f"{m:>10s}" for m in marks) + stern)

json.dump([{"route": n, "pfad": p, **dict(zip(SPALTEN, m))} for n, p, m in tab],
          open(os.path.join(BASIS, "wf_pub_s14_tarife.json"), "w", encoding="utf-8"),
          indent=1, ensure_ascii=False)

print("\n=== Nur Rankings-Routen ===")
for n, p, m in tab:
    if "ranking" in p.lower():
        print(f"  {p}")
        print(f"     " + ", ".join(f"{s}={mm}" for s, mm in zip(SPALTEN, m)))
