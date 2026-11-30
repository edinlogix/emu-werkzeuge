# -*- coding: utf-8 -*-
"""
Beweis-Sichtung: durchsucht die fertigen Transkripte nach rechtlich relevanten
Mustern und schreibt einen Trefferbericht.

Aufruf:  PYTHONUTF8=1 py -3 beweise_sichten.py

Liest:   Aljo_Beweise/02_Transkripte/*.txt
Schreibt: Aljo_Beweise/04_Auswertung/Sichtung_<Datum>.md
          Aljo_Beweise/04_Auswertung/Pruefsummen.txt  (SHA-256 der Originale)

Die Kategorien stammen aus der Auswertung vom 16.09.2026. Neue Muster hier
ergaenzen, nicht im Chat nachtippen.
"""
import os, re, glob, hashlib, datetime as dt

BASIS = r"C:\Users\ES-SmartCargo\OneDrive - Logix GmbH\Desktop\EMU Live Agentur\Claude\Aljo_Beweise"
TRANS = os.path.join(BASIS, "02_Transkripte")
ORIG = os.path.join(BASIS, "01_Originale")
ZIEL = os.path.join(BASIS, "04_Auswertung")

# (Kategorie, Gewicht, Muster, Ausschlussmuster)
# Gewicht 3 = traegt eine Anzeige, 2 = stuetzend, 1 = nur Kontext
KATALOG = [
    ("Drohung mit Intimbildern / sexuelle Noetigung", 3,
     r"gole? slike|slike gole|nag[ae] slik|intimne|snimak.{0,20}objav",
     None),
    ("Doxxing: Nummer oder Adresse verbreiten", 3,
     r"\+ ?4[0-9]|piš[ie]t[ae] ovaj broj|broj.{0,30}javno|adresu.{0,20}javno|zovite ga na",
     None),
    ("Aufruf zur Kampagne / koordinierte Verbreitung", 3,
     r"pi[šs][ie]t[ae].{0,40}(prevar|komentar)|svi.{0,20}pi[šs]|u ?komentare|po live-?ovima|u[šs]li smo u rat",
     None),
    ("Betrugsvorwurf gegen EMU (Kreditgefaehrdung)", 3,
     r"(emu ?live|emulive|emo ?live|agencija).{0,30}prevar|prevar.{0,30}(emu|agencij)|lopov|prevaranti",
     None),
    ("Sexuelle Verleumdung / Menschenhandel-Vorwurf", 3,
     r"kurv|prostitu|guzila|prodavala.{0,20}(cure|djevojk)|prodaje.{0,15}(mic|žen|zen)",
     None),
    ("Abwerbung eigener Creator", 2,
     r"iza[đdj]e[šs] iz (njihove|te) agencij|pre[đdj]i kod mene|otvaram.{0,20}agencij|moja agencija",
     None),
    # ACHTUNG: Schlagwortsuche findet KEINE impliziten Drohungen. Die Doboj-Stelle
    # (06.09.) enthielt kein einziges Gewaltwort und wurde erst durch Edins Hinweis
    # gefunden. Muster unten nach jedem neuen Fund erweitern - sie ersetzen das
    # Anhoeren nicht.
    ("Gewaltdrohung", 3,
     r"ubi[ćct]u|zaklat|zakolj|no[žz]em|pucat [ćc]u|na[ćc]i [ćc]u te|do[ćc]i [ćc]u|razbi[ćct]|prebi[ćct]|metak"
     r"|viljušk|u o[čc]i|šamar|za vrat|vrat nazad",
     r"ljubi|zaljubi|poljubi|gubi|ubi[ćc]u se"),
    ("Aufenthaltsverbot / Gebietsdrohung", 3,
     r"embarg|ne mo[žz]ete u[ćc]i|ne smijete (u|do[ćc]i)|zabranjen.{0,15}ulaz|mora kroz doboj",
     None),
    ("Verwuenschung / Krankheit", 2,
     # \braka\b ist noetig: "maraka" (Waehrung) enthaelt sonst "raka" -> 12 Fehltreffer
     r"\brak\b|\brak[au]\b|\brakom\b|crk(ao|la|ni)|da bog da|umro dabog",
     r"maraka|karaka|savaraka"),
    ("Namentliche Nennung EMU / Personen", 1,
     r"\b(emu ?live|emulive|emo ?live|edes|mic[aeu]|haubic|naida|lady ?wipe)\b",
     None),
]


def zeilen_lesen(pfad):
    with open(pfad, encoding="utf-8") as f:
        for z in f:
            z = z.rstrip("\n")
            if z.startswith("["):
                zeit, _, text = z.partition("] ")
                yield zeit.lstrip("["), text


def pruefsummen():
    zeilen = []
    for p in sorted(glob.glob(os.path.join(ORIG, "*"))):
        if os.path.isfile(p):
            h = hashlib.sha256()
            with open(p, "rb") as f:
                for block in iter(lambda: f.read(1 << 20), b""):
                    h.update(block)
            zeilen.append(f"{h.hexdigest()}  {os.path.basename(p)}")
    ziel = os.path.join(ZIEL, "Pruefsummen.txt")
    with open(ziel, "w", encoding="utf-8") as f:
        f.write(f"SHA-256 der Originaldateien, erstellt {dt.datetime.now():%Y-%m-%d %H:%M}\n")
        f.write("Zweck: Nachweis, dass die vorgelegten Dateien seit der Sicherung unveraendert sind.\n\n")
        f.write("\n".join(zeilen) + "\n")
    return len(zeilen), ziel


def main():
    os.makedirs(ZIEL, exist_ok=True)
    dateien = sorted(glob.glob(os.path.join(TRANS, "*.txt")))
    if not dateien:
        print(f"Keine Transkripte in {TRANS}"); return

    treffer = {k[0]: [] for k in KATALOG}
    for pfad in dateien:
        name = os.path.basename(pfad)[:-4]
        for zeit, text in zeilen_lesen(pfad):
            for kat, gew, muster, aus in KATALOG:
                if re.search(muster, text, re.I):
                    if aus and re.search(aus, text, re.I):
                        continue
                    treffer[kat].append((name, zeit, text, gew))

    stand = dt.date.today().isoformat()
    ziel = os.path.join(ZIEL, f"Sichtung_{stand}.md")
    with open(ziel, "w", encoding="utf-8") as f:
        f.write(f"# Automatische Sichtung — {stand}\n\n")
        f.write(f"{len(dateien)} Transkripte durchsucht. Maschinelle Vorsortierung, "
                f"jeder Treffer muss vor Verwendung abgehoert werden.\n\n")
        for kat, gew, _, _ in KATALOG:
            t = treffer[kat]
            marke = {3: "SCHWER", 2: "stuetzend", 1: "Kontext"}[gew]
            f.write(f"\n## {kat}  [{marke}]  — {len(t)} Treffer\n\n")
            if not t:
                f.write("_keine_\n")
                continue
            if gew == 1 and len(t) > 25:
                f.write(f"_{len(t)} Treffer, hier nur die ersten 25._\n\n")
                t = t[:25]
            for name, zeit, text, _ in t:
                f.write(f"- `{name}` **{zeit}** — {text}\n")
    print(f"Bericht: {ziel}")

    n, pziel = pruefsummen()
    print(f"Pruefsummen ueber {n} Originaldateien: {pziel}")


if __name__ == "__main__":
    main()
