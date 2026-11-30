# EMU Radar 24/7 – Taktgeber
# Wird stuendlich vom Windows-Taskplaner aufgerufen und entscheidet selbst,
# was zu tun ist:
#   1. Ist die aktuelle Stunde im Zeitplan? -> Feeds scannen (live_scan.py)
#   2. Neue Funde ohne Profildaten? -> anreichern (enrich_profiles.py)
#   3. Radar-HTML neu bauen (build_radar.py)
#   4. Verbrauch in radar_log.csv protokollieren; Monats-Budget-Bremse
#
# Manueller Aufruf: python radar_zyklus.py [--jetzt]  (--jetzt ignoriert den Zeitplan)

import json, os, sys, glob, subprocess, datetime, csv

BASIS = os.path.dirname(os.path.abspath(__file__))
PYTHON = sys.executable.replace("pythonw.exe", "python.exe")
KONFIG = json.load(open(os.path.join(BASIS, "radar_config.json"), encoding="utf-8"))
LOG = os.path.join(BASIS, "radar_log.csv")
JETZT = datetime.datetime.now()
ERZWINGEN = "--jetzt" in sys.argv


def log_zeile(art, detail, mb):
    neu = not os.path.exists(LOG)
    with open(LOG, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        if neu:
            w.writerow(["zeit", "art", "detail", "mb"])
        w.writerow([JETZT.isoformat(timespec="seconds"), art, detail, f"{mb:.2f}"])


def monatsverbrauch_mb():
    if not os.path.exists(LOG):
        return 0.0
    summe = 0.0
    monat = JETZT.strftime("%Y-%m")
    for zeile in csv.DictReader(open(LOG, encoding="utf-8"), delimiter=";"):
        if zeile["zeit"].startswith(monat):
            try:
                summe += float(zeile["mb"])
            except ValueError:
                pass
    return summe


# ---- 1. Welche Feeds sind jetzt dran? ----
stunde = JETZT.hour
feeds = []
if ERZWINGEN or stunde in KONFIG["balkan_stunden"]:
    feeds += KONFIG["balkan_feeds"]
if ERZWINGEN or stunde in KONFIG["westen_stunden"]:
    feeds += KONFIG["westen_feeds"]

if not feeds:
    print(f"{JETZT:%H:%M} – keine Scans geplant fuer Stunde {stunde}.")
    sys.exit(0)

# ---- Budget-Bremse ----
verbraucht = monatsverbrauch_mb()
if verbraucht >= KONFIG["monats_budget_mb"]:
    log_zeile("uebersprungen", f"Budget erreicht ({verbraucht:.0f} MB)", 0)
    print(f"Monats-Budget erreicht ({verbraucht:.0f} MB) – Scan uebersprungen.")
    sys.exit(0)

# ---- 2. Scannen ----
zyklus_mb = 0.0
for land in feeds:
    try:
        r = subprocess.run(
            [PYTHON, os.path.join(BASIS, "live_scan.py"), land, str(KONFIG["scrolls"])],
            capture_output=True, timeout=240, cwd=BASIS)
        aus = r.stdout.decode("utf-8", errors="replace").strip().splitlines()
        erg = json.loads(aus[-1]) if aus else {}
        mb = float(erg.get("mb", 0))
        zyklus_mb += mb
        log_zeile("scan", f"{land}:{erg.get('anzahl', '?')}", mb)
        print(f"  {land}: {erg.get('anzahl', '?')} live, {mb} MB")
    except Exception as e:
        log_zeile("fehler", f"{land}:{type(e).__name__}", 0)
        print(f"  {land}: FEHLER {type(e).__name__}")

# ---- 3. Neue Profile anreichern ----
try:
    r = subprocess.run([PYTHON, os.path.join(BASIS, "enrich_profiles.py")],
                       capture_output=True, timeout=900, cwd=BASIS)
    letzte = r.stdout.decode("utf-8", errors="replace").strip().splitlines()
    log_zeile("anreicherung", letzte[-1][:120] if letzte else "?", 0)
except Exception as e:
    log_zeile("fehler", f"anreicherung:{type(e).__name__}", 0)

# ---- 4. Radar neu bauen ----
try:
    subprocess.run([PYTHON, os.path.join(BASIS, "build_radar.py"), KONFIG["radar_ziel"]],
                   capture_output=True, timeout=120, cwd=BASIS)
    log_zeile("radar", "neu gebaut", 0)
except Exception as e:
    log_zeile("fehler", f"radar:{type(e).__name__}", 0)

print(f"Zyklus fertig: {zyklus_mb:.1f} MB, Monat gesamt {verbraucht + zyklus_mb:.0f} MB "
      f"von {KONFIG['monats_budget_mb']} MB.")
