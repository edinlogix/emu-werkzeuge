# Baut aus den kandidaten_sync_*.sql eine kompaktere, inhaltlich gleiche Fassung.
import re, os, sys, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))

ZEILE = re.compile(
    r"^\('((?:[^']|'')*)','tikleap','(\d{4}-\d\d-\d\d)','(\d{4}-\d\d-\d\d)',(\d+),([\d.]+),"
    r"ARRAY\[([^\]]*)\]::text\[\],ARRAY\[([^\]]*)\]::text\[\],'(\w+)',(\d+|NULL),'(\w+)',(NULL|'[\w]+')\),?$")

KOPF = ("INSERT INTO emu.kandidaten (handle,quelle,erstmals,zuletzt,tage_gesehen,dia_tag_max,"
        "ligen,laender,einstufung,tranche,status,ablehnungsgrund)\n"
        "SELECT h,'tikleap',e::date,z::date,tg,dia,string_to_array(li,','),string_to_array(la,','),"
        "ei,tr::int,st,ag FROM (VALUES\n")
FUSS = ("\n) AS t(h,e,z,tg,dia,li,la,ei,tr,st,ag)\n"
        "ON CONFLICT (handle) DO UPDATE SET\n"
        "  zuletzt=EXCLUDED.zuletzt, tage_gesehen=EXCLUDED.tage_gesehen,\n"
        "  dia_tag_max=GREATEST(coalesce(kandidaten.dia_tag_max,0),coalesce(EXCLUDED.dia_tag_max,0)),\n"
        "  ligen=EXCLUDED.ligen, laender=EXCLUDED.laender, einstufung=EXCLUDED.einstufung,\n"
        "  tranche=coalesce(kandidaten.tranche,EXCLUDED.tranche);")

for p in sorted(glob.glob(os.path.join(BASIS, "kandidaten_sync_*.sql"))):
    nr = os.path.basename(p).split("_")[-1].split(".")[0]
    if nr == "01":
        continue
    zeilen, fehler = [], 0
    for z in open(p, encoding="utf-8"):
        z = z.rstrip("\n")
        m = ZEILE.match(z)
        if not m:
            if z.startswith("('"):
                fehler += 1; print("  UNGEPARST:", z[:90])
            continue
        h, e, zl, tg, dia, li, la, ei, tr, st, ag = m.groups()
        li = li.replace("'", "").replace(",", ",")
        la = la.replace("'", "")
        dia = dia.rstrip("0").rstrip(".") or "0"
        zeilen.append(f"('{h}','{e}','{zl}',{tg},{dia},'{li}','{la}','{ei}',{tr},'{st}',{ag})")
    if fehler:
        print(f"{p}: {fehler} Zeilen nicht geparst – ABBRUCH"); sys.exit(1)
    ziel = os.path.join(BASIS, f"sync_kompakt_{nr}.sql")
    open(ziel, "w", encoding="utf-8").write(KOPF + ",\n".join(zeilen) + FUSS)
    alt = os.path.getsize(p); neu = os.path.getsize(ziel)
    print(f"{nr}: {len(zeilen)} Zeilen, {alt} -> {neu} Bytes")
