# Löscht nach dem Liga-Sweep die eingespielten kandidaten_sync_*.sql im eigenen Ordner.
# Ersetzt seit 29.10.2026 den Befehl `rm -f kandidaten_sync_*.sql`, der in geplanten Läufen
# trotz Freigabe an einer Rückfrage hing (26.10. und 28.10.).
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ordner = Path(__file__).resolve().parent
dateien = sorted(ordner.glob("kandidaten_sync_*.sql"))
for d in dateien:
    d.unlink()
print(f"{len(dateien)} Sync-Dateien gelöscht")
