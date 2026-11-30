import json, os, re, glob

BASE = r"C:\Apps\YR2T2\emu-recruiting"

def strip(h):
    return h.strip("._")

orig = {}   # skript-handle -> set(original)

# 1) heutige Extraktionen
for f in glob.glob(os.path.join(BASE, "sweep_*.json")):
    for r in json.load(open(f, encoding="utf-8")):
        h = r["h"]
        orig.setdefault(strip(h), set()).add(h)

# 2) alle archivierten Exporte
pat = re.compile(r'/profile/([^"]+)"')
for f in glob.glob(os.path.join(BASE, "tikleap_exporte", "verarbeitet", "*.html")):
    try:
        txt = open(f, encoding="utf-8", errors="ignore").read()
    except Exception:
        continue
    for h in pat.findall(txt):
        orig.setdefault(strip(h), set()).add(h)

out = {}
unresolved = []
for nn in range(89, 107):
    p = os.path.join(BASE, "tranchen", "tranche_%d.txt" % nn)
    if not os.path.exists(p):
        continue
    rows = []
    for line in open(p, encoding="utf-8"):
        h = line.strip()
        if not h:
            continue
        cand = orig.get(h, set())
        if h in cand or not cand:
            o = h
            if not cand:
                unresolved.append((nn, h))
        else:
            o = sorted(cand)[0]
        rows.append({"skript": h, "orig": o})
    out["tranche_%d" % nn] = rows

json.dump(out, open(os.path.join(BASE, "sweep_tranchen_orig.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

for nn, rows in out.items():
    diffs = [r for r in rows if r["skript"] != r["orig"]]
    print("%s: %d Handles, %d abweichend" % (nn, len(rows), len(diffs)))
    for r in diffs:
        print("    %s -> %s" % (r["skript"], r["orig"]))
if unresolved:
    print("\nNICHT AUFLOESBAR (Skript-Schreibweise verwendet):")
    for nn, h in unresolved:
        print("  tranche_%d  %s" % (nn, h))
