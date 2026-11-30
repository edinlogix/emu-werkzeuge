# EMU Cockpit · S9a · Rechnungen: Liste und Beleg (RE4 bis RE8, RE10, RE12, RE18)

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf. Gesendet 06.10.2026.

## Nachricht

Stufe S9a: Rechnungsliste und Belegseite. Die Datenbank ist fertig und getestet. Bitte **nichts an der Datenbank ändern, keine Migration, keine Edge Function**. Alle Regeln (Nummern, Steuer, Summen, Sperren, Prüfung) rechnet die Datenbank. Die Oberfläche zeigt nur an und ruft Funktionen auf. Supabase-Client wie bisher `supabase` aus `@/lib/supabase` (Schema `emu`). Muster wie in `abrechnung.auszahlungen.tsx` und `abrechnung.einnahmen.tsx` (DataTable, StatusPill, Feld, zahl, zeigeFehler, mitRueckgaengig aus `@/lib/creator`, Taste-B-Muster). Alle Texte über i18n, neue Schlüssel in **de.ts und bs.ts**. Keine Gedankenstriche in Texten.

### 1. Neue Datei `src/lib/belege.ts`

Typen und Spaltenlisten (verbindliche Namen):

- `BELEG_LISTE_SPALTEN` für View `v_belege_liste`: `id,art,nummer,status,empfaenger_typ,empfaenger_id,empfaenger_name,kundennummer,ausstellungsdatum,leistung_von,leistung_bis,faellig_am,waehrung,netto,steuer,brutto,steuerregel_code,bezahlt_eur,letzte_zahlung,offen,ueberfaellig,pdf_vorhanden,pdf_pfad,pdf_fehler,bezug_beleg_id,bezug_nummer,storniert_durch,storno_nummer,storno_grund,extern_monat,extern_markt,sprache,quelle,erstellt_von,erstellt_am,ausgestellt_von,ausgestellt_am,versendet_am,aufbewahrung_bis`
- `BELEG_SPALTEN` für Tabelle `belege`: `id,art,nummer,status,empfaenger_typ,empfaenger_id,empfaenger_abzug,aussteller_abzug,ausstellungsdatum,leistung_von,leistung_bis,faellig_am,zahlungsziel_tage,waehrung,kurs_eur,kurs_methode,steuerregel_code,steuerregel_version,befreiungsgrund,sonderfall_begruendung,netto,steuer,brutto,steuer_eur,bezug_beleg_id,extern_monat,extern_markt,extern_bestandteile,sprache,kopftext,fusstext,pdf_pfad,pdf_sha256,pdf_groesse,pdf_erzeugt_am,pdf_fehler,aufbewahrung_bis,quelle,erstellt_von,erstellt_am,ausgestellt_von,ausgestellt_am,storniert_durch,storno_grund`
- `POSITION_SPALTEN` für Tabelle `beleg_positionen`: `id,beleg_id,pos_nr,bezeichnung,beschreibung,menge,einheit,einzelpreis,rabatt_pct,netto,steuer_satz`
- `ZAHLUNG_SPALTEN` für View `v_zahlungen`: `id,beleg_id,beleg_nummer,richtung,betrag,waehrung,betrag_eur,kurs,datum,konto_id,konto,referenz,notiz,quelle,gegenbuchung_von,gegengebucht,erfasst_von,erfasst_am`
- `STEUERREGEL_SPALTEN` für View `v_steuerregeln`: `code,version,bezeichnung,satz_pct,hinweis_de,hinweis_en,grundlage,braucht_uid,zm_pflicht,befreiungsgrund_pflicht,belegstatus,quelle_url,gueltig_ab,fassungen`
- `Pruefung = { ampel: "rot" | "gelb" | "gruen"; punkte: { code: string; stufe: "rot" | "gelb" | "gruen"; feld: string; text: string; loesung?: string }[] }`

Hilfen:
- `geldW(betrag, waehrung)`: EUR wie `eur()`, USD mit zwei Nachkommastellen und „$“ (Zahlformat aus `@/lib/format`).
- `artLesbar(t, art)`, `statusLesbar(t, status)`, `statusTon(status)`: entwurf neutral, ausgestellt info, versendet info, teilweise_bezahlt achtung, bezahlt ok, storniert neutral. Arten: rechnung „Rechnung“, storno „Storno“, korrektur „Korrektur“, extern_tiktok „Portalbeleg“, sonst der Wert. **Ein Storno heißt nie „Gutschrift“.**
- `pdfOeffnen(pfad)`: `supabase.storage.from("emu-belege").createSignedUrl(pfad, 120)` und in neuem Tab öffnen.
- `pdfErzeugen(id)`: `supabase.functions.invoke("beleg-pdf", { body: { id } })`. Antwort `{ ok, pfad, sha256, warnungen?, schon_vorhanden? }`. Bei Fehler steht der Text in `await error.context.json()` im Feld `fehler`.
- `vorschauOeffnen(id)`: `supabase.functions.invoke("beleg-pdf", { body: { id, vorschau: true } })` liefert ein Blob (PDF). Mit `URL.createObjectURL` in neuem Tab öffnen. Nur für Entwürfe.
- `portalPdfHochladen(id, file)`: Pfad per `rpc("f_beleg_pdf_pfad", { p_id: id })`, Hash per `sha256Hex(file)` aus `@/lib/dokumente`, Upload nach Bucket `emu-belege` an genau diesen Pfad mit `upsert: false`, `contentType: "application/pdf"`, danach `rpc("f_beleg_pdf_hochgeladen", { p_id, p_pfad, p_sha256 })`.

### 2. Seite `/rechnungen` (Datei `rechnungen.index.tsx`, Platzhalter ersetzen)

- Quelle `v_belege_liste`, sortiert nach `ausstellungsdatum` absteigend, Entwürfe oben. Seitenweise laden wie `alleLaden` in Auszahlungen.
- Filter als Chips: Art (alle, Rechnungen = rechnung und korrektur, Stornos, Portalbelege), Status, Jahr (aus `ausstellungsdatum`), Suche in Nummer und Empfänger. Filter in der URL (`?art=&status=&jahr=&q=`).
- Spalten: Nummer (Entwurf: „Entwurf“), Art, Empfänger mit Kundennummer, Datum, Leistung (Monat oder von bis), Fällig, Brutto mit Währung, Offen mit Währung, Status (dazu Pill „überfällig“ kritisch, wenn `ueberfaellig`), PDF (Symbol, rot wenn `pdf_vorhanden` falsch und Status nicht entwurf), Bezug (Storno-Nummer oder Bezug-Nummer als Link).
- Zeile klickbar nach `/rechnungen/$id`.
- Fußzeile: Summen Brutto und Offen **je Währung getrennt**.
- Knöpfe nur für Rolle admin:
  - „Neue Rechnung“: Dialog mit Kundenwahl aus `kunden` (`id,kundennummer,name,aktiv`, nur aktive), dann `rpc("f_beleg_entwurf", { p_kunde_id })`, Ergebnis ist die neue id, weiter nach `/rechnungen/$id`.
  - „Portalbeleg erfassen“: Dialog mit Nummer, Ausstellungsdatum, Monat (Eingabe `type="month"`, daraus `p_monat` als JJJJ-MM-01), Markt (BK, DE, UK, AGENTI, SE), Betrag USD, optional PDF-Datei. Aufruf `rpc("f_portalbeleg_erfassen", { p_nummer, p_ausstellungsdatum, p_monat, p_markt, p_betrag_usd })`, Ergebnis ist die id. Mit Datei danach `portalPdfHochladen`. Schlägt nur der Upload fehl, bleibt der Beleg und die Belegseite zeigt „PDF fehlt“.

### 3. Seite `/rechnungen/$id` (Datei `rechnungen.$id.tsx`, Platzhalter ersetzen)

Laden: Zeile aus `belege` (`BELEG_SPALTEN`), Positionen aus `beleg_positionen` nach `pos_nr`, Listenzeile aus `v_belege_liste` (für bezahlt, offen, Nummern der Bezüge), Zahlungen aus `v_zahlungen` nach `datum`. Breadcrumb mit Nummer oder „Entwurf“.

**Entwurf (status = entwurf), nur admin darf ändern, sonst nur lesen:**
- Kopf links als Formular, **jede Änderung speichert sofort** beim Verlassen des Feldes (onBlur und Enter) per `update` auf `belege` für genau diese id. Felder: Kunde (Auswahl aus `kunden`, setzt `empfaenger_typ = "kunde"` und `empfaenger_id` als Text der id), Leistung von, Leistung bis, Ausstellungsdatum (leer bedeutet „beim Ausstellen heute“), Zahlungsziel in Tagen (`zahlungsziel_tage`) oder fällig am (`faellig_am`), Währung (EUR, USD), bei USD zusätzlich Kurs (`kurs_eur`) und Methode (`kurs_methode`), Steuerregel (Auswahl aus `v_steuerregeln`, Anzeige Bezeichnung und Satz, Belegstatus „prüfen“ als gelbe Marke), Befreiungsgrund (nur wenn die Regel `befreiungsgrund_pflicht` hat), Begründung Sonderfall (`sonderfall_begruendung`), Sprache (de, en), Kopftext, Fußtext.
- Positionen als Tabelle direkt in der Zeile bearbeiten (wie die Masseneingabe in S8: onBlur und Enter speichern). Spalten Pos, Bezeichnung, Beschreibung, Menge (3 Nachkommastellen), Einheit, Einzelpreis (4 Nachkommastellen), Rabatt %, Netto (nur Anzeige, rechnet die Datenbank). Enter in der letzten Zeile legt eine neue Position an: `insert` in `beleg_positionen` mit `{ beleg_id, bezeichnung: "", menge: 1 }` (keine pos_nr mitgeben). Löschen je Zeile per `delete`. Nach jeder Änderung Beleg und Positionen neu laden, Summen kommen aus `belege.netto`, `steuer`, `brutto`.
- Summenblock: Netto, Steuer mit Satz, Brutto in Belegwährung.
- Rechts die **Prüfliste**: `rpc("f_beleg_pruefen", { p_id })` nach jeder Änderung neu laden. Ampel oben, darunter jeder Punkt mit Farbe, Text und Lösung. Rote Punkte zuerst.
- Knöpfe: „Vorschau“ (`vorschauOeffnen`), „Ausstellen“ (auch Strg+Enter), gesperrt solange Ampel rot. Ausstellen läuft über `mitRueckgaengig`: erst nach 10 Sekunden `rpc("f_beleg_ausstellen", { p_id })`, Antwort `{ id, nummer }`, danach sofort `pdfErzeugen(id)`. Toast mit Nummer. Scheitert das PDF, Toast mit dem Fehlertext; die Seite zeigt dann „PDF fehlt“.
- „Entwurf löschen“ mit Bestätigung: `delete` auf `belege` für die id, zurück zur Liste.

**Ausgestellt (jeder andere Status):** alles nur lesen.
- Kopf: Nummer, Art, Status-Pill, überfällig-Pill. Empfänger aus `empfaenger_abzug` (Name, Anschrift, UID, Kundennummer, Link zur Kundenakte `/kunden/$id`). Datum, Leistung, Fällig, Steuerregel mit Fassung, Sprache.
- Positionen und Summen nur lesen. Bei Fremdwährung mit Steuer zusätzlich `steuer_eur`.
- Hinweise: Bezug (Link auf `bezug_beleg_id`), Storno (Link auf `storniert_durch`, Grund), Portalbeleg mit Monat und Markt.
- PDF-Block: mit `pdf_pfad` Knopf „PDF öffnen“ und darunter SHA-256 gekürzt, Größe, erzeugt am. Ohne PDF: Warnung „PDF fehlt“ mit `pdf_fehler`, für admin Knopf „PDF erzeugen“ (`pdfErzeugen`) bei eigenen Belegen, bei Portalbelegen „PDF hochladen“ (`portalPdfHochladen`).
- Archiv (RE21): „Aufbewahrung bis“ `aufbewahrung_bis`, erstellt von und am, ausgestellt von und am.
- **Zahlungen** (Rollen admin und buchhaltung): Tabelle aus `v_zahlungen` (Datum, Betrag mit Währung, EUR, Kurs, Konto, Referenz, Notiz, Quelle, erfasst von). Gegengebuchte Zeilen durchgestrichen, Gegenbuchungen mit Hinweis. Knopf „Zahlung erfassen“ und **Taste B**: Dialog mit Betrag (vorbelegt mit `offen`), Datum (heute), Währung (Belegwährung), Kurs (nur bei USD, Pflicht), Konto (nur admin, Auswahl aus `bankkonten` `id,bezeichnung,zweck`, aktive), Referenz, Notiz. Aufruf `rpc("f_zahlung_erfassen", { p_beleg_id, p_betrag, p_datum, p_konto_id, p_referenz, p_waehrung, p_kurs, p_notiz })`. Antwort `{ status, bezahlt_eur, offen, hinweis, zahlung_id }`; `hinweis` (Überzahlung) als Warnung zeigen. Je Zahlung Knopf „Gegenbuchen“ mit Pflichtgrund: `rpc("f_zahlung_gegenbuchung", { p_zahlung_id, p_grund })`. Nicht anbieten bei `gegengebucht` oder wenn die Zeile selbst eine Gegenbuchung ist.
- **Storno und Korrektur** (nur admin, nur Art rechnung oder korrektur, Status nicht storniert): Dialog mit Pflichtgrund. „Stornieren“: `rpc("f_beleg_stornieren", { p_id, p_grund })`, Antwort `{ storno_id, nummer, original }`, danach `pdfErzeugen(storno_id)`. „Korrigieren“: `rpc("f_beleg_korrigieren", { p_id, p_grund })`, danach `pdfErzeugen(storno_id)` und weiter zum neuen Entwurf `entwurf_id`. Text im Dialog: „Es entsteht ein Stornobeleg mit eigener Nummer. Das Original bleibt erhalten.“
- **Portalbeleg** (Art extern_tiktok, nur admin, Status nicht storniert): Knopf „Erfassung verwerfen“ mit Pflichtgrund: `rpc("f_portalbeleg_verwerfen", { p_id, p_grund })`. Text: „Nur bei Tippfehlern. Danach neu erfassen.“

Fehler der Datenbank immer mit `zeigeFehler` zeigen, die Texte sind schon deutsch.

### 4. Rechte

Nur Rolle admin sieht Knöpfe zum Anlegen, Ändern, Ausstellen, Stornieren, Verwerfen und PDF. Rolle buchhaltung liest und erfasst Zahlungen. Die Navigation ist schon richtig eingestellt.

### 5. Prüfen

`bunx tsgo --noEmit`, Tests und Build fehlerfrei. Melde die geänderten Dateien und die neuen i18n-Schlüssel.
