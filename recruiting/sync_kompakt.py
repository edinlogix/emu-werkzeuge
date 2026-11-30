# Baut aus den kandidaten_sync_NN.sql eine kompakte Fassung, die ueber den
# Supabase-MCP-Connector uebertragen werden kann (weniger Zeichen = weniger
# Uebertragungsrisiko). Gleiche Semantik, gleiche ON-CONFLICT-Regel.
import re, os, sys, glob

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))

ZEILE = re.compile(
    r"^\('(?P<h>(?:[^']|'')*)','tikleap','(?P<e>[\d-]+)','(?P<z>[\d-]+)',"
    r"(?P<t>\d+),(?P<d>[\d.]+),ARRAY\[(?P<lg>[^\]]*)\]::text\[\],"
    r"ARRAY\[(?P<la>[^\]]*)\]::text\[\],'(?P<ei>\w+)',(?P<tr>\d+|NULL),"
    r"'(?P<st>\w+)',(?P<ab>NULL|'[^']*')\),?$")

rows, zuletzt = [], set()
for pfad in sorted(glob.glob(os.path.join(BASIS, "kandidaten_sync_*.sql"))):
    for z in open(pfad, encoding="utf-8"):
        z = z.strip()
        m = ZEILE.match(z)
        if not m:
            if z.startswith("('"):
                print("NICHT GEPARST:", z[:120]); sys.exit(1)
            continue
        g = m.groupdict()
        zuletzt.add(g["z"])
        lg = ",".join(x.strip().strip("'") for x in g["lg"].split(","))
        la = ",".join(x.strip().strip("'") for x in g["la"].split(","))
        dia = g["d"][:-2] if g["d"].endswith(".0") else g["d"]
        rows.append(f"('{g['h']}','{g['e']}',{g['t']},{dia},"
                    f"'{lg}','{la}','{g['ei']}',{g['tr']},'{g['st']}',{g['ab']})")

print(f"{len(rows)} Zeilen, zuletzt-Datum: {sorted(zuletzt)}")
assert len(zuletzt) == 1
Z = zuletzt.pop()

KOPF = (
    "INSERT INTO emu.kandidaten (handle,quelle,erstmals,zuletzt,tage_gesehen,"
    "dia_tag_max,ligen,laender,einstufung,tranche,status,ablehnungsgrund)\n"
    f"SELECT h,'tikleap',e::date,'{Z}'::date,t,d,string_to_array(lg,','),"
    "string_to_array(la,','),ei,tr,st,ab FROM (VALUES\n")
FUSS = ("\n) AS v(h,e,t,d,lg,la,ei,tr,st,ab)\n"
        "ON CONFLICT (handle) DO UPDATE SET\n"
        "  zuletzt=EXCLUDED.zuletzt, tage_gesehen=EXCLUDED.tage_gesehen,\n"
        "  dia_tag_max=GREATEST(coalesce(kandidaten.dia_tag_max,0),"
        "coalesce(EXCLUDED.dia_tag_max,0)),\n"
        "  ligen=EXCLUDED.ligen, laender=EXCLUDED.laender,\n"
        "  einstufung=EXCLUDED.einstufung,\n"
        "  tranche=coalesce(kandidaten.tranche,EXCLUDED.tranche);\n")

# In Bloecke zu 1200 Zeilen aufteilen
BLOCK = 300
for i in range(0, len(rows), BLOCK):
    teil = rows[i:i + BLOCK]
    nr = i // BLOCK + 1
    ziel = os.path.join(BASIS, f"sync_kompakt_{nr:02d}.sql")
    open(ziel, "w", encoding="utf-8").write(KOPF + ",\n".join(teil) + FUSS)
    print(f"  {os.path.basename(ziel)}: {len(teil)} Zeilen, "
          f"{os.path.getsize(ziel)/1024:.0f} KB")
