# Baut kompakte SQL fuer den Supabase-Sync des Liga-Sweeps:
#   1. Bestands-Upsert aller heute gesehenen Handles (aus kandidaten_sync_*.sql,
#      aber im platzsparenden VALUES+SELECT-Format)
#   2. Status-Updates fuer die heute in Backstage geprueften Handles
# Ausgabe: sweep_sql_NN.sql, je Datei EIN Statement in EINER Zeile.
import glob, os, re, collections

BASIS = os.path.dirname(os.path.abspath(__file__))
HEUTE = "2026-08-31"          # Tag des Sweeps (Prüfung lief in die Nacht)

# ---- 1. Bestands-Upsert kompakt neu bauen -------------------------------
zeilen = []
for pfad in sorted(glob.glob(os.path.join(BASIS, "kandidaten_sync_*.sql"))):
    if ".oneline." in pfad:
        continue
    s = open(pfad, encoding="utf-8").read()
    for m in re.finditer(
            r"\('((?:[^']|'')*)','tikleap','([\d-]+)','([\d-]+)',(\d+),"
            r"([\d.]+|NULL),(ARRAY\[[^\]]*\]::text\[\]|NULL),"
            r"(ARRAY\[[^\]]*\]::text\[\]|NULL),'(\w+)',(\d+|NULL),", s):
        handle, erst, zul, tage, dia, ligen, laender, einst, tr = m.groups()
        def arr(a):
            if a == "NULL":
                return "''"
            return "'" + ",".join(re.findall(r"'((?:[^']|'')*)'", a)) + "'"
        dia = "NULL" if dia == "NULL" else str(int(float(dia)))
        zeilen.append(f"('{handle}','{erst}',{tage},{dia},{arr(ligen)},"
                      f"{arr(laender)},'{einst}',{tr})")

# Doppelte Handles (kommen in mehreren Dateien nicht vor, aber sicher ist sicher)
gesehen, eindeutig = set(), []
for z in zeilen:
    h = z.split("','")[0][2:]
    if h not in gesehen:
        gesehen.add(h)
        eindeutig.append(z)
zeilen = eindeutig

KOPF = ("INSERT INTO emu.kandidaten (handle,quelle,erstmals,zuletzt,tage_gesehen,"
        "dia_tag_max,ligen,laender,einstufung,tranche,status) SELECT t.h,'tikleap',"
        f"t.e::date,'{HEUTE}'::date,t.tg,t.d,"
        "CASE WHEN t.l='' THEN NULL ELSE string_to_array(t.l,',') END,"
        "CASE WHEN t.la='' THEN NULL ELSE string_to_array(t.la,',') END,"
        "t.ei,t.tr,'neu' FROM (VALUES ")
FUSS = (") AS t(h,e,tg,d,l,la,ei,tr) ON CONFLICT (handle) DO UPDATE SET "
        f"zuletzt='{HEUTE}'::date, tage_gesehen=EXCLUDED.tage_gesehen, "
        "dia_tag_max=GREATEST(coalesce(kandidaten.dia_tag_max,0),"
        "coalesce(EXCLUDED.dia_tag_max,0)), ligen=EXCLUDED.ligen, "
        "laender=EXCLUDED.laender, einstufung=EXCLUDED.einstufung, "
        "tranche=coalesce(kandidaten.tranche,EXCLUDED.tranche);")

for alt in glob.glob(os.path.join(BASIS, "sweep_sql_*.sql")):
    os.remove(alt)

BATCH = 300
n = 0
for i in range(0, len(zeilen), BATCH):
    n += 1
    with open(os.path.join(BASIS, f"sweep_sql_{n:02d}.sql"), "w", encoding="utf-8") as f:
        f.write(KOPF + ",".join(zeilen[i:i + BATCH]) + FUSS)
print(f"{len(zeilen)} Bestandszeilen -> {n} Datei(en)")

# ---- 2. Status-Updates -------------------------------------------------
def liste(pfad):
    if not os.path.exists(pfad):
        return []
    return [z.strip() for z in open(pfad, encoding="utf-8")
            if z.strip() and not z.startswith("#")]

einladbar = {}
for z in liste(os.path.join(BASIS, "sweep_einladbar.txt")):
    teile = z.split(";")
    einladbar[teile[0]] = teile[1] if len(teile) > 1 else None

# Nur die heute geprueften Ablehnungen: alle Handles aus dem Sweep, die in
# nicht_einladbar.txt stehen UND heute erstmals dort gelandet sind, lassen sich
# nicht sauber trennen -> wir nehmen die Handles der heutigen Tranchen.
geprueft_heute = set(einladbar)
nein = {}
for z in liste(os.path.join(BASIS, "nicht_einladbar.txt")):
    teile = re.split(r"[;\t]", z, maxsplit=1)
    nein[teile[0].strip()] = (teile[1].strip() if len(teile) > 1 else "")

# Handles der heutigen Prüfung = die 570 aus tranche 106-124 (aus dem Bestand
# über die Tranchennummer erkennbar)
import json
bestand = json.load(open(os.path.join(BASIS, "tikleap_bestand.json"), encoding="utf-8"))
heute_tranchen = {h for h, b in bestand.items()
                  if (b.get("tranche") or 0) >= 106}
abgelehnt_heute = {h: g for h, g in nein.items() if h in heute_tranchen}

def sq(s):
    return "'" + str(s).replace("'", "''") + "'"

stmts = []
# einladbar
ohne_notiz = [h for h, o in einladbar.items() if not o]
if ohne_notiz:
    stmts.append("UPDATE emu.kandidaten SET status='einladbar',einstufung='regular' "
                 f"WHERE handle IN ({','.join(sq(h) for h in ohne_notiz)}) AND status='neu';")
for h, o in einladbar.items():
    if o:
        stmts.append("UPDATE emu.kandidaten SET status='einladbar',einstufung='regular',"
                     f"notiz={sq('Backstage-Handle: ' + o)} "
                     f"WHERE handle={sq(h)} AND status='neu';")
# nicht einladbar, nach Grund gruppiert
nach_grund = collections.defaultdict(list)
for h, g in abgelehnt_heute.items():
    nach_grund[g or "anderer_grund"].append(h)
for g, hs in sorted(nach_grund.items()):
    stmts.append("UPDATE emu.kandidaten SET status='nicht_einladbar',"
                 f"ablehnungsgrund={sq(g)} "
                 f"WHERE handle IN ({','.join(sq(h) for h in sorted(hs))}) AND status='neu';")

with open(os.path.join(BASIS, "sweep_status.sql"), "w", encoding="utf-8") as f:
    f.write(" ".join(stmts))
print(f"{len(einladbar)} einladbar, {len(abgelehnt_heute)} abgelehnt "
      f"-> sweep_status.sql ({len(stmts)} Statements)")
for g, hs in sorted(nach_grund.items()):
    print(f"   {g}: {len(hs)}")
