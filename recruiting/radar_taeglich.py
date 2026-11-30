# EMU Radar – taeglicher Lauf (saubere Quelle)
# 1. Diamanten-Ranglisten aller BK-Laender von eulerstream.com holen
# 2. Radar-HTML neu bauen
# Kein TikTok-Zugriff, kein Proxy, kein Login.
#
# Wird vom Windows-Taskplaner aufgerufen ("EMU Radar Taeglich").
# Manuell: python radar_taeglich.py

import subprocess, sys, os, datetime, csv, json

BASIS = os.path.dirname(os.path.abspath(__file__))
PYTHON = sys.executable.replace("pythonw.exe", "python.exe")
KONFIG = json.load(open(os.path.join(BASIS, "radar_config.json"), encoding="utf-8"))
LOG = os.path.join(BASIS, "radar_log.csv")
JETZT = datetime.datetime.now()


# Der Taskplaner startet ohne Fenster (pythonw.exe) – ohne Protokoll waere ein
# Fehlschlag nicht nachvollziehbar. Deshalb alles zusaetzlich in eine Datei.
class Mitschrift:
    """Schreibt gleichzeitig auf die Konsole (falls vorhanden) und in die Datei."""

    def __init__(self, pfad):
        self.datei = open(pfad, "a", encoding="utf-8", errors="replace")
        self.konsole = sys.__stdout__

    def write(self, text):
        self.datei.write(text)
        self.datei.flush()
        try:
            if self.konsole:
                self.konsole.write(text)
        except (ValueError, OSError):
            pass

    def flush(self):
        try:
            self.datei.flush()
        except ValueError:
            pass


# Protokoll aktivieren (ab 200 KB wird die alte Datei beiseitegelegt)
PROTOKOLL = os.path.join(BASIS, "radar_taeglich.log")
if os.path.exists(PROTOKOLL) and os.path.getsize(PROTOKOLL) > 200_000:
    os.replace(PROTOKOLL, PROTOKOLL + ".alt")
sys.stdout = sys.stderr = Mitschrift(PROTOKOLL)
trenner = "=" * 60
print(f"\n{trenner}\n{JETZT:%d.%m.%Y %H:%M} – taeglicher Lauf gestartet\n{trenner}")


def log_zeile(art, detail):
    neu = not os.path.exists(LOG)
    with open(LOG, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        if neu:
            w.writerow(["zeit", "art", "detail", "mb"])
        w.writerow([JETZT.isoformat(timespec="seconds"), art, detail, "0.00"])


def lauf(skript, *args, timeout=600):
    r = subprocess.run([PYTHON, os.path.join(BASIS, skript), *args],
                       capture_output=True, timeout=timeout, cwd=BASIS)
    return r.stdout.decode("utf-8", errors="replace").strip()


# ---- 1. Ranglisten ----
try:
    aus = lauf("euler_ranking.py")
    print(aus)
    letzte = aus.splitlines()[-1] if aus else "?"
    log_zeile("ranglisten", letzte[:120])
except Exception as e:
    log_zeile("fehler", f"ranglisten:{type(e).__name__}")
    print("Ranglisten FEHLER:", type(e).__name__)

# ---- Plausibilitaet: leere Laender melden ----
try:
    alle = json.load(open(os.path.join(BASIS, "rankings", "aktuell.json"), encoding="utf-8"))
    leer = [land for land, e in alle.items() if not e.get("eintraege")]
    if leer:
        log_zeile("warnung", "ohne Eintraege: " + ",".join(leer))
        print("Hinweis: keine Daten fuer", ", ".join(leer))
except Exception:
    pass

# ---- 2. Radar neu bauen ----
try:
    aus = lauf("build_radar.py", KONFIG["radar_ziel"], timeout=180)
    print(aus)
    log_zeile("radar", "neu gebaut")
except Exception as e:
    log_zeile("fehler", f"radar:{type(e).__name__}")
    print("Radar FEHLER:", type(e).__name__)
