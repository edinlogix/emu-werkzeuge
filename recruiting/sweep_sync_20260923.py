# Liga-Sweep 23.09.2026: baut kompakte Upserts fuer emu.kandidaten aus
# Dauerbestand + Backstage-Ergebnis (sweep_pruef_20260923/codes.tsv).
# Enthalten: alle in den Sync-Dateien vom 22.09. und 23.09. gesehenen Handles
# (Sichtungsdaten) plus die 803 geprueften Tranchen-Handles (Status).
# Status/Ablehnungsgrund werden nur bei status='neu' gesetzt (App-Felder bleiben).
import json, os, re, glob, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))

CODE = {"E": ("einladbar", None), "P": ("premium_ohne_kontingent", None),
        "R": ("nicht_einladbar", "region"), "N": ("nicht_einladbar", "nicht_gefunden"),
        "A": ("nicht_einladbar", "andere_agentur"), "M": ("nicht_einladbar", "mehrere_konten"),
        "K": ("nicht_einladbar", "konto_risiko"), "L": ("nicht_einladbar", "einladung_laeuft"),
        "V": ("nicht_einladbar", "live_leistung"), "F": ("nicht_einladbar", "profil_anforderungen"),
        "H": ("nicht_einladbar", "eignung_pausiert")}

res = {}
for z in open(os.path.join(BASIS, "sweep_pruef_20260923", "codes.tsv"), encoding="utf-8"):
    p = z.rstrip("\n").split("\t")
    if len(p) == 2:
        res[p[0]] = p[1]

bestand = json.load(open(os.path.join(BASIS, "tikleap_bestand.json"), encoding="utf-8"))
bk = {k.lower(): v for k, v in bestand.items()}

ZH = re.compile(r"^\('((?:[^']|'')*)','tikleap'.*,'(\w+)',(NULL|'\w+')\),?$")
sync = {}
for p in sorted(glob.glob(os.path.join(BASIS, "sync_20260922", "kandidaten_sync_*.sql"))) + \
         sorted(glob.glob(os.path.join(BASIS, "kandidaten_sync_*.sql"))):
    for z in open(p, encoding="utf-8"):
        m = ZH.match(z.strip())
        if m:
            sync[m.group(1).replace("''", "'")] = (m.group(2), None if m.group(3) == "NULL" else m.group(3).strip("'"))

handles = sorted(set(sync) | set(res))
REG = {"D3", "D4", "D5"}
def einst(l):
    l = set(l or [])
    return "regular" if l & REG else ("zu_gross" if "A1" in l else "premium")
def q(s):
    return "NULL" if s is None else "'" + str(s).replace("'", "''") + "'"

rows, fehlt = [], []
for h in handles:
    b = bk.get(h.lower())
    if not b:
        fehlt.append(h); continue
    if h in res:
        st, ab = CODE[res[h]]
        gp = "1"
    else:
        st, ab = sync[h]
        gp = "0"
    ei = "premium" if (h in res and res[h] == "P") else einst(b.get("ligen"))
    if h in res and res[h] == "E":
        ei = "regular"
    dia = b.get("dia_tag_max")
    dia = "NULL" if dia is None else ("%g" % dia)
    rows.append("(%s,'%s','%s',%d,%s,'%s','%s','%s',%s,'%s',%s,%s)" % (
        q(h), b.get("erstmals"), b.get("zuletzt"), len(b.get("tage_gesehen") or []), dia,
        ",".join(b.get("ligen") or []), ",".join(b.get("laender") or []), ei,
        b.get("tranche") or "NULL", st, q(ab), gp))

print("Handles:", len(handles), "Zeilen:", len(rows), "ohne Bestand:", fehlt)

KOPF = ("INSERT INTO emu.kandidaten AS k (handle,quelle,erstmals,zuletzt,tage_gesehen,dia_tag_max,"
        "ligen,laender,einstufung,tranche,status,ablehnungsgrund,geprueft_am)\n"
        "SELECT h,'tikleap',e::date,z::date,tg,dia,string_to_array(lg,','),string_to_array(la,','),"
        "ei,tr,st,ab,CASE WHEN gp=1 THEN now() END FROM (VALUES\n")
FUSS = ("\n) AS v(h,e,z,tg,dia,lg,la,ei,tr,st,ab,gp)\n"
        "ON CONFLICT (handle) DO UPDATE SET\n"
        " zuletzt=GREATEST(k.zuletzt,EXCLUDED.zuletzt), tage_gesehen=GREATEST(coalesce(k.tage_gesehen,0),EXCLUDED.tage_gesehen),\n"
        " dia_tag_max=GREATEST(coalesce(k.dia_tag_max,0),coalesce(EXCLUDED.dia_tag_max,0)),\n"
        " ligen=EXCLUDED.ligen, laender=EXCLUDED.laender,\n"
        " tranche=coalesce(k.tranche,EXCLUDED.tranche),\n"
        " einstufung=CASE WHEN k.status='neu' AND EXCLUDED.geprueft_am IS NOT NULL THEN EXCLUDED.einstufung ELSE k.einstufung END,\n"
        " ablehnungsgrund=CASE WHEN k.status='neu' AND EXCLUDED.geprueft_am IS NOT NULL THEN EXCLUDED.ablehnungsgrund ELSE k.ablehnungsgrund END,\n"
        " geprueft_am=CASE WHEN k.status='neu' AND EXCLUDED.geprueft_am IS NOT NULL THEN EXCLUDED.geprueft_am ELSE k.geprueft_am END,\n"
        " status=CASE WHEN k.status='neu' AND EXCLUDED.geprueft_am IS NOT NULL THEN EXCLUDED.status ELSE k.status END;\n")

for alt in glob.glob(os.path.join(BASIS, "sweep_sync_20260923_*.sql")):
    os.remove(alt)
B = 330
for i in range(0, len(rows), B):
    pfad = os.path.join(BASIS, "sweep_sync_20260923_%02d.sql" % (i // B + 1))
    open(pfad, "w", encoding="utf-8").write(KOPF + ",\n".join(rows[i:i + B]) + FUSS)
    print(os.path.basename(pfad), len(rows[i:i + B]), "Zeilen", os.path.getsize(pfad) // 1024, "KB")
