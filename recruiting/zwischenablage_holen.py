# EMU Recruiting – Tikleap-Liste direkt aus der Zwischenablage uebernehmen
#
# Kein Notepad, kein Dateiname-Gefummel: In Tikleap Strg+A / Strg+C druecken,
# dann dieses Skript starten. Es fragt Land und Liga ab, legt die Datei im
# richtigen Ordner ab und startet gleich die Auswertung.

import subprocess, sys, os, re

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
EXPORTE = os.path.join(BASIS, "tikleap_exporte")

LAENDER = {
    "1": ("bosnia", "Bosnien & Herzegowina"),
    "2": ("serbia", "Serbien"),
    "3": ("croatia", "Kroatien"),
    "4": ("slovenia", "Slowenien"),
    "5": ("macedonia", "Nordmazedonien"),
    "6": ("albania", "Albanien"),
    "7": ("montenegro", "Montenegro"),
    "8": ("bulgaria", "Bulgarien"),
    "9": ("greece", "Griechenland"),
}


def zwischenablage():
    """Text aus der Windows-Zwischenablage holen (ueber PowerShell)."""
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Add-Type -AssemblyName System.Windows.Forms;"
             "[System.Windows.Forms.Clipboard]::GetText()"],
            capture_output=True, timeout=30)
        return r.stdout.decode("utf-8", errors="replace")
    except Exception as e:
        print(f"Zwischenablage konnte nicht gelesen werden: {type(e).__name__}")
        return ""


def main():
    os.makedirs(EXPORTE, exist_ok=True)
    text = zwischenablage()
    zeilen = [z for z in text.splitlines() if z.strip()]

    print("=" * 58)
    print("  Tikleap-Liste aus der Zwischenablage uebernehmen")
    print("=" * 58)
    print()

    if len(zeilen) < 5:
        print(f"In der Zwischenablage stehen nur {len(zeilen)} Zeilen – das sieht")
        print("nicht nach einer Liga-Liste aus.\n")
        print("So geht's:")
        print("  1. In Tikleap die Liga oeffnen (D3, D4 oder D5)")
        print("  2. Ganz nach unten scrollen, bis alle Zeilen geladen sind")
        print("  3. Strg+A  (alles markieren), dann  Strg+C  (kopieren)")
        print("  4. Diese Datei nochmal doppelklicken")
        return 1

    # Plausibilitaet: enthaelt der Text ueberhaupt Raenge und Betraege?
    raenge = sum(1 for z in zeilen if re.fullmatch(r'\s*\d{1,3}\s*', z))
    betraege = sum(1 for z in zeilen if re.search(r'[€$]\s?[\d.,]+', z))
    print(f"Zwischenablage: {len(zeilen)} Zeilen "
          f"({raenge} moegliche Raenge, {betraege} Betraege erkannt)")
    if raenge < 3 and betraege < 3:
        print("\nWarnung: keine Rang-/Betragsmuster gefunden. Ist das wirklich")
        print("eine Tikleap-Liga-Liste? Ich speichere sie trotzdem – die")
        print("Auswertung sagt dir dann, ob sie brauchbar ist.\n")

    print("\nWelches Land?")
    for k, (_, name) in LAENDER.items():
        print(f"  {k} = {name}")
    wahl = input("\nZahl eingeben: ").strip()
    if wahl not in LAENDER:
        print("Ungueltige Eingabe – abgebrochen.")
        return 1
    land_datei, land_name = LAENDER[wahl]

    liga = input("Welche Liga? (z. B. D5, D4, C3): ").strip().upper()
    if not re.fullmatch(r'[ABCD][1-5]', liga):
        print("Liga muss z. B. D5 oder C3 sein – abgebrochen.")
        return 1

    ziel = os.path.join(EXPORTE, f"{land_datei}_{liga}.txt")
    with open(ziel, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"\nGespeichert: {os.path.basename(ziel)}  ({land_name}, Liga {liga})")

    # Direkt auswerten
    print("\n" + "=" * 58)
    r = subprocess.run([sys.executable, os.path.join(BASIS, "tikleap_import.py")],
                       cwd=BASIS)
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
