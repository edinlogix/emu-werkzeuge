# Sweep 12.10.2026 Nachtrag 2 (Task, 17:46): Backstage-Ergebnis der Tranchen 485-498
# aus dem Scratchpad verbuchen und SQL fuer Supabase bauen.
import os, sys, glob, re
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = os.path.dirname(os.path.abspath(__file__))
S = sys.argv[1]  # Ordner mit NNN.txt (handle|status|art|name)

GRUND = {
    "Unsupported region": "region",
    "In another Creator Network": "andere_agentur",
    "Multiple account risk": "mehrere_konten",
    "Invitation in progress": "einladung_laeuft",
    "Account risk requirements not met": "konto_risiko",
    "LIVE performance requirements not met": "live_leistung",
    "Not found": "nicht_gefunden",
    "Profile requirements not met": "profil_anforderungen",
    "Eligibility on hold": "eignung_pausiert",
}

tranchen = {}
for p in sorted(glob.glob(os.path.join(B, "tranchen", "tranche_*.txt"))):
    nr = re.search(r"(\d+)", os.path.basename(p)).group(1)
    tranchen[nr] = [z.strip() for z in open(p, encoding="utf-8") if z.strip() and not z.startswith("#")]

ergebnis = {}  # lower handle -> (handle, nr, status, einstufung, grund, name)
for p in sorted(glob.glob(os.path.join(S, "*.txt"))):
    nr = os.path.basename(p)[:-4]
    for z in open(p, encoding="utf-8"):
        z = z.rstrip("\r\n")
        if not z: continue
        handle, status, art, name = z.split("|", 3)
        if status == "Available" and art == "Regular":
            e = ("einladbar", "regular", None)
        elif status == "Available" and art == "Premium":
            e = ("premium_ohne_kontingent", "premium", None)
        elif status in GRUND:
            e = ("nicht_einladbar", None, GRUND[status])
        else:
            e = ("nicht_einladbar", None, "anderer_grund"); print("UNBEKANNT:", handle, status, art)
        ergebnis[handle.lower()] = (handle, nr) + e + (name or None,)

geprueft, nicht, fehlt = [], [], []
pro_tranche = {}
for nr, hs in tranchen.items():
    c = Counter()
    for h in hs:
        r = ergebnis.get(h.lower())
        if not r or r[1] != nr:
            fehlt.append((nr, h)); continue
        geprueft.append(h); c[r[2]] += 1
        if r[2] == "premium_ohne_kontingent": nicht.append(f"{h};premium_ohne_kontingent")
        elif r[2] == "nicht_einladbar": nicht.append(f"{h};{r[4]}")
    pro_tranche[nr] = dict(c)
print("Tranchen-Handles:", sum(len(v) for v in tranchen.values()), "| zugeordnet:", len(geprueft), "| fehlt:", fehlt)
for nr, c in pro_tranche.items(): print(nr, c)
if fehlt: sys.exit(1)

if "--schreiben" in sys.argv:
    with open(os.path.join(B, "geprueft.txt"), "a", encoding="utf-8", newline="") as f:
        f.write("".join(h + "\r\n" for h in geprueft))
    with open(os.path.join(B, "nicht_einladbar.txt"), "a", encoding="utf-8", newline="") as f:
        f.write("".join(z + "\r\n" for z in nicht))
    print("Listen fortgeschrieben.")

def q(s): return "NULL" if s is None else "'" + s.replace("'", "''") + "'"
werte = []
for h in geprueft:
    r = ergebnis[h.lower()]
    werte.append(f"({q(h)},{q(r[2])},{q(r[3])},{q(r[4])},{q(r[5])})")
sql = ("select set_config('emu.akteur', 'task:emu-liga-sweep', true);\n"
       "UPDATE emu.kandidaten k SET status=v.st, einstufung=coalesce(v.ei,k.einstufung),\n"
       " ablehnungsgrund=v.ab, geprueft_am=now(),\n"
       " anzeigename=CASE WHEN coalesce(k.anzeigename,'')='' THEN v.nm ELSE k.anzeigename END\n"
       "FROM (VALUES\n" + ",\n".join(werte) + "\n) AS v(h,st,ei,ab,nm)\n"
       "WHERE k.handle=v.h AND k.status='neu';\n")
open(os.path.join(B, "tranche_status_sync_20261012b.sql"), "w", encoding="utf-8").write(sql)
print(Counter(r[2] for r in ergebnis.values()))
print(Counter(r[4] for r in ergebnis.values() if r[4]))
