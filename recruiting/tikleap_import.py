# EMU Recruiting – Tikleap-Export einlesen
#
# Liest von Tikleap heruntergeladene Liga-Exporte (CSV oder Excel) ein und
# baut daraus Kandidaten fuer die Backstage-Pruefung.
#
# ABLAUF:
#   1. In Tikleap die Liga oeffnen (D3/D4/D5 = Regular-Bahn) und exportieren.
#   2. Datei in den Ordner tikleap_exporte\ legen. Dateiname moeglichst mit
#      Land und Liga, z. B. "bosnia_D5.csv" – wird automatisch erkannt.
#   3. python tikleap_import.py
#
# Das Skript erkennt die Spalten selbst (Rang / Nutzer / Earnings / Diamanten),
# rechnet Tages- auf Monatswerte hoch, prueft gegen die offiziellen
# BK-Beitrittskriterien und schreibt tikleap_kandidaten.json.

import csv, json, os, re, sys, glob, datetime

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
EXPORTE = os.path.join(BASIS, "tikleap_exporte")
VERARBEITET = os.path.join(EXPORTE, "verarbeitet")
ZIEL = os.path.join(BASIS, "tikleap_kandidaten.json")
BESTAND = os.path.join(BASIS, "tikleap_bestand.json")   # waechst ueber alle Importe

# Offizielle BK-Grenzen (Monats-Diamanten)
GRUENDE_OK = {"andere_agentur", "anderer_grund", "bereits_beigetreten", "eignung_pausiert", "einladung_laeuft",
              "konto_risiko", "live_leistung", "mehrere_konten", "nicht_gefunden", "profil_anforderungen", "region"}
GRUENDE_ALT = {"anderer_grund_live_leistung": "live_leistung"}
REGULAR_MAX = 80_000
PREMIUM_MAX = 500_000
TAGE_IM_MONAT = 30

LAND_ERKENNUNG = {
    "bosnia": "BA", "bosna": "BA", "herzegovina": "BA", "ba": "BA",
    "serbia": "RS", "srbija": "RS", "rs": "RS",
    "croatia": "HR", "hrvatska": "HR", "hr": "HR",
    "slovenia": "SI", "slovenija": "SI", "si": "SI",
    "macedonia": "MK", "makedonija": "MK", "mk": "MK",
    "albania": "AL", "shqiperi": "AL", "al": "AL",
    "montenegro": "ME", "crna": "ME", "me": "ME",
    "bulgaria": "BG", "bg": "BG",
    "greece": "GR", "gr": "GR",
}


def land_und_liga(dateiname):
    """Land und Liga aus dem Dateinamen raten."""
    n = os.path.basename(dateiname).lower()
    land = None
    for wort, code in LAND_ERKENNUNG.items():
        if re.search(rf'\b{wort}\b|{wort}', n):
            land = code
            break
    # Liga auch bei Unterstrichen erkennen (bosnia_D5.csv)
    m = re.search(r'(?:^|[^a-z0-9])([abcd][1-5])(?:[^a-z0-9]|$)', n)
    liga = m.group(1).upper() if m else None
    return land, liga


def zahl(wert):
    """'11.5K', '1,234', '€50.2', '5.0K' -> float."""
    if wert is None:
        return None
    s = str(wert).strip().replace("€", "").replace("$", "").replace("\u00a0", "")
    if not s or s in ("-", "—"):
        return None
    s = s.replace(" ", "")
    faktor = 1
    if s[-1:].upper() == "K":
        faktor, s = 1_000, s[:-1]
    elif s[-1:].upper() == "M":
        faktor, s = 1_000_000, s[:-1]
    # Tausendertrennzeichen vs. Dezimalpunkt
    if "," in s and "." in s:
        s = s.replace(",", "") if s.rfind(".") > s.rfind(",") else s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".") if len(s.split(",")[-1]) <= 2 else s.replace(",", "")
    try:
        return float(s) * faktor
    except ValueError:
        return None


def spalte_finden(kopf, begriffe):
    """Index der ersten Spalte, deren Name einen der Begriffe enthaelt."""
    for i, k in enumerate(kopf):
        kl = str(k or "").strip().lower()
        for b in begriffe:
            if b in kl:
                return i
    return None


def kopierte_tabelle_lesen(pfad):
    """Erkennt aus dem Browser KOPIERTEN Tabellentext.

    Zwei Formen kommen vor:
      (a) spaltenweise pro Zeile:   1 <tab> Tser1s <tab> 50.2 <tab> 11.5K
      (b) ein Wert pro Zeile:       1 / Tser1s / Live Now / 50.2 / 11.5K / 2 / ...
    Gibt eine Liste von {rang, user, eur, dia} zurueck oder None, wenn es
    nicht nach kopiertem Tikleap-Text aussieht.
    """
    with open(pfad, encoding="utf-8-sig", errors="replace") as f:
        rohzeilen = [z.rstrip("\n").strip() for z in f]
    zeilen = [z for z in rohzeilen if z]
    if not zeilen:
        return None

    # Zahl mit beliebigem Waehrungs-/Muellzeichen davor (€, $, ?, kaputte Bytes)
    geld = re.compile(r'^[^\d\w]{0,4}[\d]{1,3}(?:[.,\s]?\d{3})*(?:[.,]\d+)?\s?[KkMm]?$')
    rangzahl = re.compile(r'^\d{1,3}$')
    treffer = []

    def diamanten_wert(s):
        """Sieht der Wert nach Diamanten aus (K/M-Suffix oder >= 1000)?"""
        s = s.strip()
        if s[-1:].upper() in ("K", "M"):
            return True
        v = zahl(s)
        return v is not None and v >= 1000 and "." not in s.split(",")[-1][:3]

    def eur_und_dia(zahlen):
        """Tikleap zeigt EARNINGS vor DIAMONDS. Bei nur einem Wert nach Form raten."""
        if len(zahlen) >= 2:
            return zahlen[0], zahlen[-1]
        if len(zahlen) == 1:
            return (None, zahlen[0]) if diamanten_wert(zahlen[0]) else (zahlen[0], None)
        return None, None

    # (0) Kopierte Tikleap-Seite: alles VOR dem Spaltenkopf ist Navigation
    #     (Liga-Buttons wie "A1 / 83 / €17.197" wuerden sonst als Creator gelten).
    #     Danach folgt je Creator: Rang / Name / Name (Bild-Alt) / [Live Now] / Betrag / Diamanten
    kopf_pos = None
    for idx, z in enumerate(zeilen):
        if z.strip().lower() in ("diamonds", "diamanten"):
            kopf_pos = idx
            break
    if kopf_pos is not None:
        zeilen = zeilen[kopf_pos + 1:]

    # (a) Zeilen mit Trennzeichen und mindestens 3 Feldern
    getrennt = [re.split(r'\t|\s{2,}|;', z) for z in zeilen]
    if sum(1 for t in getrennt if len(t) >= 3) >= max(3, len(zeilen) * 0.5):
        for teile in getrennt:
            teile = [t.strip() for t in teile if t.strip()]
            if len(teile) < 3 or not rangzahl.match(teile[0]):
                continue
            zahlen = [t for t in teile[1:] if geld.match(t)]
            namen = [t for t in teile[1:] if not geld.match(t)
                     and t.lower() not in ("live now", "live", "jetzt live")]
            if namen and zahlen:
                e, d = eur_und_dia(zahlen)
                treffer.append({"rang": teile[0], "user": namen[0], "eur": e, "dia": d})
        if treffer:
            return treffer

    # (b) ein Wert pro Zeile: Blöcke ab jeder Rangzahl sammeln
    i = 0
    while i < len(zeilen):
        if rangzahl.match(zeilen[i]):
            block = []
            j = i + 1
            while j < len(zeilen) and not rangzahl.match(zeilen[j]) and len(block) < 6:
                block.append(zeilen[j])
                j += 1
            zahlen = [b for b in block if geld.match(b)]
            namen = [b for b in block if not geld.match(b)
                     and b.lower() not in ("live now", "live", "jetzt live")]
            # Tikleap gibt den Namen doppelt aus (Bild-Alt + sichtbarer Text)
            if len(namen) >= 2 and namen[0] == namen[1]:
                namen = namen[1:]
            if namen and zahlen:
                e, d = eur_und_dia(zahlen)
                treffer.append({"rang": zeilen[i], "user": namen[0], "eur": e, "dia": d})
            i = j
        else:
            i += 1
    return treffer or None


def gespeicherte_seite_lesen(pfad):
    """Liest eine mit Strg+S gespeicherte Tikleap-Liga-Seite.

    Beste Quelle: hier steht im href der ECHTE TikTok-Handle
    (<a class="ranklist-table-row" href=".../profile/HANDLE">), waehrend die
    Tabelle nur den Anzeigenamen zeigt.
    """
    h = open(pfad, encoding="utf-8", errors="replace").read()
    treffer = []
    # Jede Tabellenzeile ist ein <a ...>...</a> mit dem Handle im href
    for m in re.finditer(
            r'<a[^>]+class="[^"]*ranklist-table-row[^"]*"[^>]+href="[^"]*?/profile/([\w\.\-]{2,30})"[^>]*>(.*?)</a>',
            h, re.S | re.I):
        handle, inhalt = m.group(1), m.group(2)
        # Markup entfernen, sichtbaren Text uebrig lassen
        text = re.sub(r'<(script|style|svg)[^>]*>.*?</\1>', " ", inhalt, flags=re.S | re.I)
        text = re.sub(r'<[^>]+>', "\n", text)
        felder = [t.strip() for t in text.split("\n") if t.strip()]
        rang = felder[0] if felder and re.fullmatch(r'\d{1,3}', felder[0]) else None
        zahlen = [f for f in felder if re.fullmatch(r'[^\d\w]{0,4}[\d][\d.,\s]*\s?[KkMm]?', f)]
        # Anzeigename = erstes Feld, das keine Zahl und kein Rang ist
        anzeige = next((f for f in felder if f != rang and f not in zahlen), "")
        eur = zahlen[1] if len(zahlen) > 2 else (zahlen[0] if zahlen else None)
        dia = zahlen[-1] if len(zahlen) > 1 else None
        treffer.append({"rang": rang, "user": handle, "anzeige": anzeige, "eur": eur, "dia": dia})
    return treffer or None


def zeilen_lesen(pfad):
    """Liest gespeicherte Seite, CSV, Excel oder kopierten Tabellentext."""
    endung = os.path.splitext(pfad)[1].lower()
    if endung in (".html", ".htm"):
        seite = gespeicherte_seite_lesen(pfad)
        if seite:
            kopf = ["RANK", "USER", "EARNINGS", "DIAMONDS"]
            # "@" davor: der Handle aus dem href ist EXAKT und darf unten nicht
            # "entschmueckt" werden (strip von ._- hatte z. B. __logersa__ -> logersa
            # gemacht; Fix 04.09.2026, 207 Datensaetze rueckwirkend korrigiert).
            return kopf, [[t["rang"], "@" + t["user"], t["eur"], t["dia"]] for t in seite]
        print(f"  {os.path.basename(pfad)}: keine ranklist-Zeilen gefunden")
        return None, []
    if endung in (".txt", ".tsv"):
        kopiert = kopierte_tabelle_lesen(pfad)
        if kopiert:
            kopf = ["RANK", "USER", "EARNINGS", "DIAMONDS"]
            return kopf, [[t["rang"], t["user"], t["eur"], t["dia"]] for t in kopiert]
    if endung in (".xlsx", ".xlsm"):
        try:
            import openpyxl
        except ImportError:
            print(f"  {os.path.basename(pfad)}: openpyxl fehlt (pip install openpyxl)")
            return None, []
        ws = openpyxl.load_workbook(pfad, data_only=True).active
        alle = [list(r) for r in ws.iter_rows(values_only=True)]
    else:
        # Trennzeichen automatisch bestimmen
        with open(pfad, encoding="utf-8-sig", errors="replace", newline="") as f:
            probe = f.read(4096)
            f.seek(0)
            try:
                dialekt = csv.Sniffer().sniff(probe, delimiters=";,\t|")
            except csv.Error:
                dialekt = csv.excel
                dialekt.delimiter = ";" if probe.count(";") > probe.count(",") else ","
            alle = [r for r in csv.reader(f, dialekt)]
    # Erste Zeile mit erkennbarem Kopf suchen (Tikleap schreibt oft Titelzeilen davor)
    for i, zeile in enumerate(alle[:10]):
        text = " ".join(str(z or "").lower() for z in zeile)
        if any(w in text for w in ("user", "rank", "diamond", "earning", "nutzer", "rang")):
            return [str(z or "") for z in zeile], alle[i + 1:]
    return ([str(z or "") for z in alle[0]], alle[1:]) if alle else (None, [])


def _sq(wert):
    if wert is None:
        return "NULL"
    return "'" + str(wert).replace("'", "''") + "'"


def _arr(werte):
    if not werte:
        return "NULL"
    return "ARRAY[" + ",".join(_sq(w) for w in werte) + "]::text[]"


def sync_sql_schreiben(bestand, im_lauf, eigene, nein, geprueft):
    """Schreibt kandidaten_sync_NN.sql fuer emu.kandidaten (Supabase).

    Nur die in DIESEM Lauf gesehenen Handles. Neue entstehen mit Status
    'neu'/'einladbar'/'nicht_einladbar'; bei bekannten werden ausschliesslich
    Sichtungsdaten aktualisiert – status/notiz/bearbeiter gehoeren der App
    (EMU-OS) und werden NIE angefasst.
    """
    handles = [h for h in sorted(im_lauf) if h not in eigene and h in bestand]
    if not handles:
        return 0
    REGULAR_LIGEN = {"D3", "D4", "D5"}

    def einstufung(ligen):
        ligen = set(ligen or [])
        if ligen & REGULAR_LIGEN:
            return "regular"
        if "A1" in ligen:
            return "zu_gross"
        return "premium"

    zeilen = []
    for h in handles:
        b = bestand[h]
        if h in nein:
            # Nur Gruende, die emu.kandidaten (kandidaten_ablehnungsgrund_check) kennt.
            # Alte Schreibweisen aus nicht_einladbar.txt werden abgebildet (seit 12.10.2026).
            g = (nein[h] or "").strip() or None
            if g == "premium_ohne_kontingent":
                status, grund = "premium_ohne_kontingent", None
            elif g in GRUENDE_OK:
                status, grund = "nicht_einladbar", g
            else:
                status, grund = "nicht_einladbar", GRUENDE_ALT.get(g, "anderer_grund")
        elif h in geprueft:
            status, grund = "einladbar", None
        else:
            status, grund = "neu", None
        zeilen.append("(" + ",".join([
            _sq(h), _sq("tikleap"), _sq(b.get("erstmals")), _sq(b.get("zuletzt")),
            str(len(b.get("tage_gesehen") or [])),
            str(b.get("dia_tag_max")) if b.get("dia_tag_max") is not None else "NULL",
            _arr(b.get("ligen")), _arr(b.get("laender")),
            _sq(einstufung(b.get("ligen"))),
            str(b.get("tranche")) if b.get("tranche") else "NULL",
            _sq(status), _sq(grund),
        ]) + ")")

    # Seit 12.10.2026: noch nicht eingespielte Sync-Dateien bleiben liegen, neue Dateien
    # zaehlen hinter der hoechsten vorhandenen Nummer weiter. Vorher loeschte jeder Lauf
    # die alten Dateien; ein zweiter Import vor dem Einspielen verlor so 112 Kandidaten.
    vorhanden = [int(re.search(r"_(\d+)\.sql$", os.path.basename(x)).group(1))
                 for x in glob.glob(os.path.join(BASIS, "kandidaten_sync_*.sql"))]
    BATCH = 200
    n_dateien = max(vorhanden) if vorhanden else 0
    for i in range(0, len(zeilen), BATCH):
        n_dateien += 1
        pfad = os.path.join(BASIS, f"kandidaten_sync_{n_dateien:02d}.sql")
        with open(pfad, "w", encoding="utf-8") as f:
            f.write("INSERT INTO emu.kandidaten (handle, quelle, erstmals, zuletzt, "
                    "tage_gesehen, dia_tag_max, ligen, laender, einstufung, tranche, "
                    "status, ablehnungsgrund) VALUES\n")
            f.write(",\n".join(zeilen[i:i + BATCH]))
            # Seit 02.11.2026 mit WHERE: Eine liegengebliebene aeltere Sync-Datei setzte beim
            # erneuten Einspielen zuletzt und tage_gesehen auf den alten Stand zurueck.
            f.write("""
ON CONFLICT (handle) DO UPDATE SET
  zuletzt      = EXCLUDED.zuletzt,
  tage_gesehen = EXCLUDED.tage_gesehen,
  dia_tag_max  = GREATEST(coalesce(kandidaten.dia_tag_max, 0), coalesce(EXCLUDED.dia_tag_max, 0)),
  ligen        = EXCLUDED.ligen,
  laender      = EXCLUDED.laender,
  einstufung   = EXCLUDED.einstufung,
  tranche      = coalesce(kandidaten.tranche, EXCLUDED.tranche)
WHERE kandidaten.zuletzt IS NULL OR EXCLUDED.zuletzt >= kandidaten.zuletzt;
""")
    return n_dateien - (max(vorhanden) if vorhanden else 0)


def main():
    os.makedirs(EXPORTE, exist_ok=True)
    dateien = [f for f in glob.glob(os.path.join(EXPORTE, "*"))
               if os.path.splitext(f)[1].lower() in (".html", ".htm", ".csv", ".xlsx",
                                                     ".xlsm", ".tsv", ".txt")]
    # Ohne neue Datei, aber mit vorhandenem Dauerbestand: nur neu aufteilen.
    if not dateien and os.path.exists(BESTAND):
        print("Keine neue Liste im Ordner – teile den vorhandenen Bestand neu auf.")
        print("(Neue Liga holen: Tikleap -> Strg+S -> 'Webseite, nur HTML' ->")
        print(f" speichern nach {EXPORTE})\n")

    if not dateien and not os.path.exists(BESTAND):
        print("Keine Listen gefunden. So geht's:\n")
        print("  1. In Tikleap eine Liga oeffnen (D3, D4 oder D5 = passende Groesse)")
        print("     und ganz nach unten scrollen, damit alle Zeilen geladen sind.")
        print("  2. STRG+S drucken, Dateityp 'Webseite, nur HTML'.")
        print(f"  3. Speichern nach: {EXPORTE}")
        print("     Dateiname MIT Land und Liga, z. B.  bosnia_D5.html")
        print("  4. Diese Datei nochmal doppelklicken.\n")
        print("  Wichtig: die gespeicherte SEITE (.html) enthaelt die echten @handles.")
        print("  Reiner Text (Strg+C) liefert nur Anzeigenamen und ist unbrauchbar.\n")
        print("Erkannte Laender: bosnia, serbia, croatia, slovenia, macedonia,")
        print("                  albania, montenegro, bulgaria, greece")
        return

    # Bestand zum Ausschliessen
    eigene = set()
    try:
        import openpyxl
        muster = [r"C:/Users/ES-SmartCargo/Downloads/Creator_innendaten*.xlsx",
                  r"C:/Users/ES-SmartCargo/OneDrive - Logix GmbH/Desktop/EMU Live Agentur/Creator & Daten/Creator_innendaten*.xlsx"]
        kandidaten = [f for m in muster for f in glob.glob(m)]
        if kandidaten:
            ws = openpyxl.load_workbook(max(kandidaten, key=os.path.getmtime), data_only=True).active
            z = list(ws.iter_rows(values_only=True))
            kopf = [str(x or "") for x in z[0]]
            sp = kopf.index("Creator*innen-Anmeldename") if "Creator*innen-Anmeldename" in kopf else 2
            eigene = {str(r[sp]).strip().lower() for r in z[1:] if r[sp]}
    except Exception as e:
        print(f"Hinweis: eigener Bestand nicht gelesen ({type(e).__name__})")

    geprueft = set()
    pfad_g = os.path.join(BASIS, "geprueft.txt")
    if os.path.exists(pfad_g):
        geprueft = {z.strip().lower().lstrip("@") for z in open(pfad_g, encoding="utf-8")
                    if z.strip() and not z.startswith("#")}

    # Von Backstage abgelehnte Creator (Handle;Grund) – fliegen aus allen Tranchen
    nein = {}
    pfad_n = os.path.join(BASIS, "nicht_einladbar.txt")
    if os.path.exists(pfad_n):
        for z in open(pfad_n, encoding="utf-8"):
            z = z.strip()
            if not z or z.startswith("#"):
                continue
            teile = re.split(r'[;\t]', z, maxsplit=1)
            nein[teile[0].strip().lower().lstrip("@")] = teile[1].strip() if len(teile) > 1 else ""
    if nein:
        gruende = {}
        for g in nein.values():
            gruende[g or "ohne Angabe"] = gruende.get(g or "ohne Angabe", 0) + 1
        print(f"  {len(nein)} abgelehnte Creator geladen: " +
              ", ".join(f"{n}× {g}" for g, n in sorted(gruende.items(), key=lambda x: -x[1])))

    creator = {}
    unklar = []
    for pfad in sorted(dateien):
        land, liga = land_und_liga(pfad)
        kopf, zeilen = zeilen_lesen(pfad)
        if not kopf:
            print(f"  {os.path.basename(pfad)}: nicht lesbar")
            continue
        i_user = spalte_finden(kopf, ["user", "nutzer", "creator", "name", "handle"])
        i_dia = spalte_finden(kopf, ["diamond", "diamant"])
        i_eur = spalte_finden(kopf, ["earning", "revenue", "eur", "verdien", "umsatz"])
        i_rang = spalte_finden(kopf, ["rank", "rang", "#"])
        if i_user is None:
            print(f"  {os.path.basename(pfad)}: keine Nutzerspalte erkannt. Kopf = {kopf[:8]}")
            continue

        n_neu = 0
        for r in zeilen:
            if not r or i_user >= len(r):
                continue
            rohname = str(r[i_user] or "").strip()
            if not rohname:
                continue
            # ACHTUNG: Tikleap zeigt den ANZEIGENAMEN, nicht zwingend den @handle.
            # Oft steckt der Handle in Deko: "🇬🇧black_sun🇬🇧" -> black_sun
            m = re.search(r'@([\w\.\-]{2,30})', rohname)
            if m:
                name, sicher = m.group(1), True
            else:
                # Emoji/Symbole/Deko abschaelen und schauen, ob ein Handle uebrig bleibt
                kern = re.sub(r'[^\w\.\-]', "", rohname, flags=re.UNICODE)
                kern = kern.strip("._-")
                name, sicher = kern, False
            name = re.sub(r'\s+', "", name)
            # Nur ASCII-Handles sind als TikTok-Username plausibel
            if not re.fullmatch(r'[A-Za-z0-9._]{2,24}', name):
                unklar.append(rohname)
                continue
            dia_tag = zahl(r[i_dia]) if i_dia is not None and i_dia < len(r) else None
            if dia_tag is None and i_eur is not None and i_eur < len(r):
                eur = zahl(r[i_eur])
                dia_tag = eur * 229 if eur else None      # 1 EUR ~ 229 Diamanten
            c = creator.setdefault(name.lower(), {
                "username": name, "laender": set(), "ligen": set(),
                "dia_tag_max": None, "raenge": [],
            })
            c["laender"].add(land or "?")
            if liga:
                c["ligen"].add(liga)
            if dia_tag:
                c["dia_tag_max"] = max(c["dia_tag_max"] or 0, dia_tag)
            if i_rang is not None and i_rang < len(r):
                rg = zahl(r[i_rang])
                if rg:
                    c["raenge"].append(int(rg))
            n_neu += 1
        print(f"  {os.path.basename(pfad):34s} Land={land or '?':2} Liga={liga or '?':2}  {n_neu:3d} Zeilen")

    # Handles aus DIESEM Lauf merken – nur die werden in die Datenbank gesynct
    im_lauf = set(creator.keys())

    # ---- In den DAUERBESTAND einpflegen ----
    # Die Ligen aktualisieren sich alle ~3 Minuten und werden nachts genullt.
    # Jeder gespeicherte Stand zeigt also nur die HEUTE Aktiven. Darum sammeln
    # wir ueber alle Importe hinweg: wer oft auftaucht, streamt regelmaessig.
    heute = datetime.date.today().isoformat()
    bestand = {}
    if os.path.exists(BESTAND):
        bestand = {k: v for k, v in json.load(open(BESTAND, encoding="utf-8")).items()}
    for key, c in creator.items():
        b = bestand.setdefault(key, {
            "username": c["username"], "erstmals": heute, "zuletzt": heute,
            "tage_gesehen": [], "dia_tag_max": None, "ligen": [], "laender": [],
        })
        b["username"] = c["username"]
        b["zuletzt"] = heute
        if heute not in b["tage_gesehen"]:
            b["tage_gesehen"].append(heute)
        if c["dia_tag_max"]:
            b["dia_tag_max"] = max(b["dia_tag_max"] or 0, c["dia_tag_max"])
        b["ligen"] = sorted(set(b["ligen"]) | c["ligen"])
        b["laender"] = sorted(set(b["laender"]) | c["laender"])
    with open(BESTAND, "w", encoding="utf-8") as f:
        json.dump(bestand, f, ensure_ascii=False, indent=1)

    # Ab jetzt mit dem Gesamtbestand weiterarbeiten, nicht nur mit dem letzten Import
    creator = {k: {"username": v["username"], "laender": set(v["laender"]),
                   "ligen": set(v["ligen"]), "dia_tag_max": v["dia_tag_max"],
                   "raenge": [], "tage": len(v["tage_gesehen"])}
               for k, v in bestand.items()}

    # ---- Bewerten ----
    # WICHTIG: Tikleaps Tageswerte x30 ueberschaetzen den Monat deutlich (niemand
    # streamt 30 Tage auf Spitzenniveau). Massgeblich ist deshalb die LIGA – die
    # weist Tikleap anhand der tatsaechlichen Leistung zu. D3/D4/D5 = Regular-Band.
    # Der Tageswert dient nur zur Sortierung und als Ausschluss bei Extremen.
    REGULAR_LIGEN = {"D3", "D4", "D5"}
    PREMIUM_LIGEN = {"B5", "C1", "C2", "C3", "C4", "C5", "D1", "D2"}
    ZU_GROSS_LIGEN = {"A1"}

    ergebnis = []
    raus = {"eigene": 0, "geprueft": 0, "zu_gross": 0, "abgelehnt": 0}
    for key, c in creator.items():
        if key in eigene:
            raus["eigene"] += 1
            continue
        if key in nein:
            raus["abgelehnt"] += 1
            continue
        if key in geprueft:
            raus["geprueft"] += 1
            continue
        ligen = c["ligen"]
        dia_monat_grob = (c["dia_tag_max"] or 0) * TAGE_IM_MONAT

        if ligen & ZU_GROSS_LIGEN:
            raus["zu_gross"] += 1
            continue
        if ligen & REGULAR_LIGEN:
            bahn, sicherheit = "regular", "Liga"
        elif ligen & PREMIUM_LIGEN or (ligen and not ligen & REGULAR_LIGEN):
            bahn, sicherheit = "premium", "Liga"
        elif dia_monat_grob and dia_monat_grob > PREMIUM_MAX:
            raus["zu_gross"] += 1
            continue
        elif dia_monat_grob and dia_monat_grob < REGULAR_MAX:
            bahn, sicherheit = "regular", "Schätzung"
        else:
            bahn, sicherheit = "unklar", "Schätzung"

        ergebnis.append({
            "username": c["username"],
            "laender": sorted(c["laender"]),
            "ligen": sorted(ligen),
            "dia_tag": round(c["dia_tag_max"]) if c["dia_tag_max"] else None,
            "dia_monat_obergrenze": round(dia_monat_grob) if dia_monat_grob else None,
            "bahn": bahn,
            "einstufung_nach": sicherheit,
            "bester_rang": min(c["raenge"]) if c["raenge"] else None,
            "tage_gesehen": c.get("tage", 1),
        })

    # Regular zuerst, darin die aktivsten (hoechste Tagesdiamanten) zuerst
    rang_bahn = {"regular": 0, "unklar": 1, "premium": 2}
    ergebnis.sort(key=lambda x: (rang_bahn.get(x["bahn"], 3),
                                 -x.get("tage_gesehen", 1),
                                 -(x["dia_tag"] or 0)))
    with open(ZIEL, "w", encoding="utf-8") as f:
        json.dump({"erstellt": datetime.datetime.now().isoformat(timespec="seconds"),
                   "quelle": "tikleap-export", "creator": ergebnis}, f, ensure_ascii=False, indent=1)

    if unklar:
        pfad_u = os.path.join(BASIS, "tikleap_ohne_handle.txt")
        kopfzeilen = [
            "# Anzeigenamen, aus denen sich kein TikTok-Handle ableiten liess.",
            "# In Tikleap auf den Creator klicken -> der Handle steht in der Profil-URL.",
            "# Diese Namen brauchen eine manuelle Zuordnung, bevor sie nach Backstage koennen.",
            "",
        ]
        with open(pfad_u, "w", encoding="utf-8") as f:
            f.write("\n".join(kopfzeilen + unklar) + "\n")
        print(f"\n{len(unklar)} Namen ohne erkennbaren Handle -> tikleap_ohne_handle.txt")

    reg = [e for e in ergebnis if e["bahn"] == "regular"]
    prem = [e for e in ergebnis if e["bahn"] == "premium"]
    print(f"\n{len(creator)} Creator eingelesen")
    print(f"  ausgeschlossen: {raus['eigene']} eigene, {raus['geprueft']} geprüft, "
          f"{raus['zu_gross']} über 500k/Monat, {raus['abgelehnt']} von Backstage abgelehnt")
    print(f"  -> {len(reg)} REGULAR-Kandidaten (<80k/Monat), {len(prem)} Premium-Kandidaten")
    print(f"  -> {ZIEL}")
    # ---- Kandidaten in FESTE 30er-Tranchen aufteilen ----
    # Wichtig: Eine Tranchen-Nummer bleibt einem Creator dauerhaft zugeordnet
    # (gespeichert im Dauerbestand). So verschiebt sich nichts, wenn geprüfte
    # Namen wegfallen oder neue Ligen dazukommen.
    TRANCHEN = os.path.join(BASIS, "tranchen")
    os.makedirs(TRANCHEN, exist_ok=True)
    # Alte To-do-Dateien immer entfernen – auch wenn gar nichts mehr offen ist,
    # sonst bleiben erledigte Tranchen als Datei liegen und verwirren.
    for alt in glob.glob(os.path.join(TRANCHEN, "tranche_*.txt")):
        os.remove(alt)

    if reg or prem:
        gesamt = reg + prem
        # 1. Bestehende Zuordnungen uebernehmen
        vergeben = {}
        for e in gesamt:
            nr = bestand.get(e["username"].lower(), {}).get("tranche")
            if nr:
                e["tranche"] = nr
                vergeben.setdefault(nr, []).append(e)
        # 2. Neue Creator verteilen. Belegung ueber den GESAMTEN Bestand zaehlen
        #    (auch geprüfte Namen belegen ihren Platz) – sonst kollidieren Nummern
        #    mit bereits abgearbeiteten Tranchen.
        belegung = {}
        for b in bestand.values():
            nr = b.get("tranche")
            if nr:
                belegung[nr] = belegung.get(nr, 0) + 1
        neue = [e for e in gesamt if not e.get("tranche")]
        naechste = max(belegung.keys(), default=0)
        for e in neue:
            ziel_nr = next((nr for nr in sorted(belegung) if belegung[nr] < 30), None)
            if ziel_nr is None:
                naechste += 1
                ziel_nr = naechste
                belegung[ziel_nr] = 0
            e["tranche"] = ziel_nr
            belegung[ziel_nr] += 1
            vergeben.setdefault(ziel_nr, []).append(e)
            bestand.setdefault(e["username"].lower(), {})["tranche"] = ziel_nr
        # Zuordnung dauerhaft sichern
        for e in gesamt:
            b = bestand.get(e["username"].lower())
            if b is not None:
                b["tranche"] = e["tranche"]
        with open(BESTAND, "w", encoding="utf-8") as f:
            json.dump(bestand, f, ensure_ascii=False, indent=1)

        # 3. Dateien schreiben – nur noch offene Namen, Nummern bleiben stabil
        print(f"\n{len(gesamt)} offene Kandidaten in {len(vergeben)} Tranchen:")
        erste_offene = None
        for nr in sorted(vergeben):
            block = sorted(vergeben[nr], key=lambda x: -(x["dia_tag"] or 0))
            if not block:
                continue
            with open(os.path.join(TRANCHEN, f"tranche_{nr:02d}.txt"), "w", encoding="utf-8") as f:
                f.write("\n".join(e["username"] for e in block) + "\n")
            if erste_offene is None:
                erste_offene = block
            r = sum(1 for e in block if e["bahn"] == "regular")
            dia_von = min((e["dia_tag"] or 0) for e in block)
            dia_bis = max((e["dia_tag"] or 0) for e in block)
            print(f"  tranche_{nr:02d}.txt   {len(block):2d} offen  "
                  f"({r} Regular, {len(block)-r} Premium)  {dia_von:,}–{dia_bis:,} Dia/Tag")
        if erste_offene:
            with open(os.path.join(BASIS, "backstage_charge.txt"), "w", encoding="utf-8") as f:
                f.write("\n".join(e["username"] for e in erste_offene) + "\n")
        print("\n-> Ordner tranchen\\   (Nummern bleiben dauerhaft gleich)")

    if reg:
        print(f"\nTranche 01 im Detail:")
        for i, e in enumerate(reg[:30], 1):
            print(f"  {i:2d} @{e['username']:26s} {(e['dia_tag'] or 0):>7,}/Tag  "
                  f"{e.get('tage_gesehen',1)}x gesehen  Liga {','.join(e['ligen']) or '?':6}")

    # ---- Sync-SQL fuer die Datenbank (EMU-OS: emu.kandidaten) ----
    # Seit 24.08.2026 ist die Supabase-Tabelle emu.kandidaten die Wahrheit
    # (Micas App liest daraus). Neue/aktualisierte Handles dieses Laufs werden
    # als UPSERT-Dateien abgelegt; Claude spielt sie per Supabase-MCP ein.
    n_sync = sync_sql_schreiben(bestand, im_lauf, eigene, nein, geprueft)
    if n_sync:
        print(f"\n{n_sync} Sync-Datei(en) geschrieben (kandidaten_sync_*.sql)")
        print("-> Claude sagen: 'Kandidaten-Sync einspielen' – dann landet der")
        print("   neue Stand in der Datenbank und damit in Micas App.")

    # Quelldateien wegarchivieren: derselbe Stand zaehlt so nicht zweimal,
    # und der Ordner ist fuer den naechsten Speichervorgang frei.
    if dateien:
        os.makedirs(VERARBEITET, exist_ok=True)
        stempel = datetime.datetime.now().strftime("%Y%m%d_%H%M")
        verschoben = 0
        for pfad in dateien:
            try:
                os.replace(pfad, os.path.join(VERARBEITET, f"{stempel}_{os.path.basename(pfad)}"))
                verschoben += 1
            except OSError:
                pass
        print(f"\n{verschoben} Quelldatei(en) archiviert (tikleap_exporte\\verarbeitet\\).")

    print(f"Dauerbestand: {len(bestand)} Creator ueber alle Importe gesammelt.")
    print("\nNach der Backstage-Prüfung: geprüfte Namen in geprueft.txt eintragen,")
    print("dann liefert der nächste Lauf automatisch die nächsten 30.")


if __name__ == "__main__":
    main()
