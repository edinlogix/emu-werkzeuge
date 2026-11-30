# EMU Cockpit · S10a · Belegarten, Versand, Mahnungen, Wiederkehrend, Zur Freigabe, Export (RE9, RE11, RE13 bis RE17, RE20, AU4)

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf. Gesendet 06.10.2026.

## Nachricht

Stufe S10a. **Keine Änderung an der Datenbank, keine Migration, keine Edge Function.** Alles liegt bereit; die Oberfläche ruft nur auf. Baue auf `src/lib/belege.ts`, `rechnungen.$id.tsx`, `rechnungen.index.tsx` und den Mustern aus S9 auf (DataTable, StatusPill, Feld, zeigeFehler, mitRueckgaengig, useRolle, FilterChip). Alle Texte über i18n in **de.ts und bs.ts** (bs sinngemäß übersetzen), keine Gedankenstriche. Ids aus der Datenbank kommen als Zahl: in Selects immer `String(id)`.

### 0. Korrekturen aus S9

- `rechnungen.$id.tsx`: In beiden Rastern `grid gap-6 lg:grid-cols-[1fr_320px]` bekommen linke Spalte und `aside` die Klasse `min-w-0`, sonst läuft die Seite bei 375 px Breite über.
- `verwaltung.firma.tsx`, Dialog „Neues Konto“: `bank` und `kontoinhaber` sind Pflicht (Datenbank NOT NULL). Speichern erst, wenn beide gefüllt sind.
- Belegseite ausgestellt: Bei `quelle === "migration"` ohne PDF keinen Knopf „PDF erzeugen“. Stattdessen Hinweis „Original-PDF über Verwaltung → Datei-Import zuordnen.“ mit Link `/verwaltung/dateien`. Die Edge Function lehnt das Erzeugen ab.

### 1. `src/lib/belege.ts`

- `BELEG_ARTEN` = `rechnung, korrektur, storno, angebot, anzahlung, teilrechnung, schlussrechnung, auszahlungsabrechnung, gutschrift, extern_tiktok`. Neu `NEUE_ARTEN` = `rechnung, angebot, anzahlung, teilrechnung, schlussrechnung`.
- `BELEG_LISTE_SPALTEN` um `,gueltig_bis,angebot_status,ursprung_typ,ursprung_id,veraltet,abzug_brutto` ergänzen, `BELEG_SPALTEN` um `,gueltig_bis,angebot_status,ursprung_typ,ursprung_id,veraltet,abzug_netto,abzug_steuer,abzug_brutto`, Typen passend.
- i18n `bel.art.*`: angebot „Angebot“, anzahlung „Anzahlungsrechnung“, teilrechnung „Teilrechnung“, schlussrechnung „Schlussrechnung“, auszahlungsabrechnung „Auszahlungsabrechnung“, gutschrift „Gutschrift“. Angebotsstatus `bel.ang.*`: offen, angenommen, abgelehnt, abgelaufen. Mahnstufen `bel.stufe.1` „Zahlungserinnerung“, `.2` „1. Mahnung“, `.3` „2. Mahnung“.
- `fnFehler` exportieren. Neue Helfer:
  - `mahnungPdfErzeugen(mahnungId)` → `functions.invoke("beleg-pdf", { body: { mahnung_id: Number(mahnungId) } })`, Rückgabe wie `pdfErzeugen`.
  - `belegSenden(body)` → `functions.invoke("beleg-senden", { body })`, Fehlertext über `fnFehler`.
  - `exportZip(body)` → `functions.invoke("export-zip", { body })`, Antwort ist ein Blob.

### 2. Rechnungsliste `rechnungen.index.tsx`

- Filter-Chips Art: alle, Rechnungen (rechnung, korrektur), Angebote (angebot), Anzahlungen (anzahlung, teilrechnung, schlussrechnung), Stornos, Abrechnungen (auszahlungsabrechnung, gutschrift), Portal.
- Spalte Status: bei Angeboten den `angebot_status` als Pill (offen info, angenommen ok, abgelehnt neutral, abgelaufen achtung). `veraltet` zusätzlich als Pill „veraltet“ (kritisch).
- Dialog „Neuer Beleg“: zusätzlich Select „Art“ aus `NEUE_ARTEN`, Vorgabe rechnung. Aufruf `rpc("f_beleg_entwurf", { p_kunde_id: Number(kunde), p_art: art })`.

### 3. Belegseite Entwurf

- `veraltet`: rote Meldung „Veraltet: Die Abrechnung hat sich geändert. Neu erzeugen über Abrechnung → Auszahlungsabrechnungen vorbereiten.“ Die Prüfliste sperrt das Ausstellen ohnehin.
- Ursprung: Hat der Entwurf `ursprung_typ`, Zeile „Ursprung: …“ mit `ursprung_text` aus View `v_zur_freigabe` (`select("ursprung_text").eq("id", b.id)`).
- `empfaenger_typ === "creator"` (Auszahlungsabrechnung, Gutschrift): kein Kunden-Select. Name aus der Liste (`empfaenger_name`) als Link `/creator/$id` mit `empfaenger_id`.
- Art angebot: statt „Zahlungsziel“ und „Fällig am“ das Feld „Gültig bis“ (`gueltig_bis`, Datum). Summe heißt „Angebotssumme“.
- Art schlussrechnung: Abschnitt „Anzahlungen absetzen“ unter den Positionen.
  - Liste aus `rpc("f_anzahlungen_waehlbar", { p_schluss_id: b.id })`, JSON-Array mit `id,nummer,art,datum,leistung_von,leistung_bis,netto,steuer,brutto,waehrung,bezahlt_eur,gewaehlt,belegt_in`.
  - Checkbox je Zeile, vorbelegt mit `gewaehlt`. Ist `belegt_in` gesetzt: Checkbox gesperrt, Hinweis „steckt in {belegt_in}“.
  - Knopf „Abzüge übernehmen“ → `rpc("f_schluss_abzuege_setzen", { p_schluss_id: b.id, p_anzahlung_ids: ids.map(Number) })`, danach neu laden.
- Summenkasten: Ist `abzug_brutto` ungleich 0, zusätzlich „abzüglich Anzahlungen“ (`-abzug_brutto`) und fett „Restbetrag“ (`brutto - abzug_brutto`).

### 4. Belegseite ausgestellt

- Art angebot: Pill mit `angebot_status`, „Gültig bis“ statt „Fällig“, kein Zahlungsbereich. Knöpfe für admin:
  - „Angenommen“ und „Abgelehnt“ → `rpc("f_angebot_status", { p_id: b.id, p_status })`.
  - „In Rechnung übernehmen“ → `rpc("f_angebot_uebernehmen", { p_id: b.id, p_trotz_abgelaufen: false })`. Kommt ein Fehler mit `hint === "ABGELAUFEN"`: AlertDialog mit der Meldung und „Trotzdem übernehmen“, dann derselbe Aufruf mit `true`. Erfolg liefert `{ angebot_id, entwurf_id }`, danach nach `/rechnungen/$id` des Entwurfs.
- Auszahlungsabrechnung und Gutschrift: kein „Zahlung erfassen“ (die Datenbank sperrt es), Empfänger als Link zur Creator-Akte.
- „Stornieren“ und „Korrigieren“ für admin bei rechnung, korrektur, anzahlung, teilrechnung, schlussrechnung, auszahlungsabrechnung, solange nicht storniert.
- Schlussrechnung: Abschnitt „Abgesetzte Anzahlungen“, nur lesen. Quelle Tabelle `beleg_abzuege` (`schluss_id,anzahlung_id,netto,steuer,brutto`) mit `eq("schluss_id", b.id)`, Nummern über `v_belege_liste` `in("id", …)`. Summenkasten mit Abzug und Restbetrag wie im Entwurf.
- Knopf „Als wiederkehrend anlegen“ (admin, Art rechnung oder korrektur, Empfänger Kunde, nicht storniert). Dialog:
  - Felder: Intervall (monatlich, quartalsweise, jaehrlich, lesbar „monatlich“, „vierteljährlich“, „jährlich“), Erster Termin (Datum, Vorgabe erster Tag des Folgemonats, nicht in der Vergangenheit), Ende (optional), Leistung von und bis (optional, Hinweis „leer: rückt automatisch um ein Intervall weiter“), Notiz.
  - Aufruf `rpc("f_wiederkehrend_anlegen", { p_beleg_id, p_intervall, p_erster_termin, p_ende, p_notiz, p_leistung_von, p_leistung_bis })`, leere Felder als `null`. Danach Toast mit Link `/rechnungen/wiederkehrend`.
- Knopf „Senden“ (admin, eigene Belege, Empfänger Kunde, nicht storniert, PDF vorhanden) öffnet den neuen `VersandDialog`.
- Abschnitt „Versandprotokoll“ (admin): View `v_versand` mit `eq("beleg_id", b.id)`, neueste zuerst. Spalten: gesendet am mit Uhrzeit, an, Kopie, Betreff, Stufe (wenn `mahnung_id`), Ergebnis (ok grün, fehler rot), Fehlertext, von, Message-ID klein.
- Abschnitt „Mahnungen“ (admin), nur wenn vorhanden: `v_mahnungen` mit `eq("beleg_id", b.id)`, Spalten Stufe, Status, offen, neue Frist, PDF. Link `/rechnungen/mahnungen`.

### 5. `src/components/belege/VersandDialog.tsx` (neu)

- Props: `{ belegId?: string; mahnungId?: string; onClose; onDone }`.
- Beim Öffnen `rpc("f_versand_vorbereiten", { p_beleg_id, p_mahnung_id })` mit jeweils `null` für den anderen Wert. Fehler, etwa fehlende Rechnungs-E-Mail oder fehlende Zustimmung, im Dialog anzeigen, mit Link zur Kundenakte `/kunden/$id`.
- Antwort: `an, kopie, blindkopie, absender, betreff, text, anhang_pfad, dateiname, zustimmung_am`. Felder An, Kopie und Betreff als Input, Text als Textarea mit 10 Zeilen. Blindkopie, Absender, Anhang (`dateiname`) und „Zustimmung zur E-Rechnung am“ nur lesen.
- „Senden“ → `belegSenden({ beleg_id | mahnung_id als Zahl, an, kopie, betreff, text })`. Fehler zeigen; die Antwort 503 „Mailversand ist noch nicht eingerichtet …“ als gut sichtbare Meldung. Erfolg: Toast „Gesendet an {an}“, `onDone`, schließen.

### 6. Neue Seiten unter Finanzen

`nav.ts`, Gruppe finanzen nach „Offene Posten“, Stufe S10:

| Pfad | Datei | Titel | Icon | Rollen |
|---|---|---|---|---|
| `/rechnungen/freigabe` | `rechnungen.freigabe.tsx` | Zur Freigabe | ClipboardCheck | INHABER |
| `/rechnungen/mahnungen` | `rechnungen.mahnungen.tsx` | Mahnungen | MailWarning | INHABER |
| `/rechnungen/wiederkehrend` | `rechnungen.wiederkehrend.tsx` | Wiederkehrend | Repeat | INHABER |
| `/rechnungen/export` | `rechnungen.export.tsx` | Export | Download | FINANZ |

Im Muster `versteckt` für `/rechnungen/$id` die neuen Pfade ausnehmen: `/^\/rechnungen\/(?!(offen|freigabe|mahnungen|wiederkehrend|export)$)[^/]+$/`.

**6a Zur Freigabe.**
- View `v_zur_freigabe`, Spalten `id,art,empfaenger_typ,empfaenger_id,empfaenger_name,leistung_von,leistung_bis,waehrung,netto,brutto,ursprung_typ,ursprung_id,veraltet,erstellt_von,erstellt_am,quelle,ursprung_text`, neueste zuerst.
- Spalten: Art, Empfänger (Link Creator oder Kunde), Leistung, Brutto, Ursprung (`ursprung_text`), Status (Pill „veraltet“ kritisch, sonst „Entwurf“), erstellt am. Zeile nach `/rechnungen/$id`.
- Chips: alle, Abrechnung, Wiederkehrend, Angebot, ohne Ursprung (über `ursprung_typ`).
- Hinweis: „Nichts wird ohne Freigabe ausgestellt oder versendet.“

**6b Mahnungen.**
- View `v_mahnungen`, Spalten `id,beleg_id,nummer,empfaenger_name,empfaenger_id,stufe,stufe_text,status,vorgeschlagen_am,tage_ueberfaellig,offen_betrag,waehrung,zinsen_eur,pauschale_eur,neue_frist,erstellt_am,erstellt_von,pdf_vorhanden,pdf_pfad,pdf_fehler,versendet_am,erledigt_am,erledigt_grund,faellig_am,offen_jetzt`.
- Chips: offen (vorschlag, erstellt, Vorgabe), versendet, erledigt (gegenstandslos, verworfen), alle.
- Spalten: Beleg (Link), Empfänger, Stufe (`stufe_text`), fällig, Tage überfällig, offen (`offen_jetzt` mit Währung), Zinsen, Pauschale, neue Frist, Status (vorschlag achtung, erstellt info, versendet ok, sonst neutral), Aktionen.
- Aktionen je Status:
  - vorschlag: „Erstellen“ → `rpc("f_mahnung_erstellen", { p_id })`, direkt danach `mahnungPdfErzeugen(id)`. „Verwerfen“ → Dialog mit Pflichtgrund → `rpc("f_mahnung_verwerfen", { p_id, p_grund })`.
  - erstellt: „PDF öffnen“ über `pdfOeffnen(pdf_pfad)`, fehlt es: „PDF erzeugen“ und `pdf_fehler` zeigen. „Senden“ öffnet `VersandDialog` mit `mahnungId`.
  - versendet: „PDF öffnen“.
- Hinweis: „Der Nachtlauf schlägt die nächste Stufe vor. Portalbelege von TikTok sind ausgenommen.“

**6c Wiederkehrend.**
- View `v_wiederkehrend`, Spalten `id,vorlage_beleg_id,vorlage_nummer,empfaenger_name,empfaenger_id,intervall,naechster_termin,naechste_leistung_von,naechste_leistung_bis,ende,aktiv,letzter_entwurf_id,letzter_entwurf_status,letzter_lauf_am,notiz,erstellt_von,erstellt_am,netto,brutto,waehrung`.
- Spalten: Vorlage (Link `/rechnungen/$id`), Kunde (Link `/kunden/$id`), Intervall, nächster Termin, nächste Leistung (`leistung()`), Ende, Brutto, letzter Entwurf (Link und Status), aktiv.
- Aktion „Beenden“ mit Rückfrage → `rpc("f_wiederkehrend_beenden", { p_id })`.
- Hinweis: „Der Nachtlauf legt zum Termin einen Entwurf und eine Aufgabe ‚Freigeben‘ an. Nie automatisch ausstellen oder senden. Anlegen über die Rechnung.“

**6d Export.**
- Recht: `rpc("f_export_erlaubt")`. Ohne Recht nur der Hinweis „Für den Export fehlt dir das Recht. Der Inhaber kann es unter Verwaltung → Rechte freigeben.“ und kein Knopf.
- Formular: von und bis (Datum) mit Chips Vormonat, laufender Monat, letztes Quartal, laufendes Jahr.
- Checkboxen „Inhalte“ mit den Schlüsseln `ausgangsbelege` „Ausgangsbelege“, `portalbelege` „TikTok-Portalbelege“, `zahlungen` „Zahlungen“, `auszahlungen` „Auszahlungen an Creator“, `ausgaben` „Ausgaben“, alle an. Dazu „PDFs beilegen“, an.
- „ZIP erstellen“ → `exportZip({ von, bis, inhalte, pdfs })`. Den Blob als `EMU_Buchhaltung_{von}_{bis}.zip` herunterladen (Objekt-URL und Anker). Danach das Protokoll neu laden und den `hinweis` der neuesten Zeile als Toast zeigen.
- Darunter „Export-Protokoll“: View `v_export_protokoll` (`id,art,filter,zeilen,format,dateiname,sha256,hinweis,wer,am`), neueste zuerst, höchstens 200. Spalten: am mit Uhrzeit, Art, Zeitraum (`filter.von` bis `filter.bis`), Inhalte, Zeilen, Datei, SHA-256 gekürzt, Hinweis, wer.
- Text: „Format bis zur Vorgabe der Steuerberatung: CSV mit Semikolon, UTF-8, Dezimalkomma. Entwürfe sind nie enthalten.“

### 7. Offene Posten

In `components/belege/OffenePosten.tsx` die Spalte Mahnstufe aus `mahnstufe` füllen (1 bis 3 über `bel.stufe.*`, sonst „–“).

### 8. Abrechnung Monatsseite `abrechnung.index.tsx`

- Für admin, wenn `kopf.freigegeben_am` gesetzt ist: Knopf „Auszahlungsabrechnungen vorbereiten“ → `rpc("f_aa_entwuerfe", { p_period_id: kopf.period_id })`.
- Die Antwort ist ein JSON mit Zählern. Toast lesbar machen: neu „neu“, erneuert „erneuert“, gleich „unverändert“, kein_betrag „ohne Betrag“, ausgestellt_abweichend „ausgestellt, weicht ab“, nicht_angelegt „nicht angelegt“, steuerstatus_unbekannt „Steuerstatus unbekannt“. Dazu Link „Zur Freigabe“.
- Hinweis daneben: „Beim Freigeben entstehen die Entwürfe automatisch. Ältere Monate über diesen Knopf.“

### 9. Kundenakte `kunden.$id.tsx`

- Neben „Neue Rechnung“ ein Knopf „Neues Angebot“ → `rpc("f_beleg_entwurf", { p_kunde_id: k.id, p_art: "angebot" })`.
- Falls in den Stammdaten noch nicht vorhanden: Felder „Rechnungs-E-Mail“ (`rechnung_email`) und „Zustimmung zur E-Rechnung am“ (`einverstaendnis_erechnung_am`, Datum), Hinweis „Ohne Datum kein Mailversand (§ 11 Abs 2 UStG).“ Speichern wie die übrigen Stammdaten.

### 10. Prüfen

`bunx tsgo --noEmit`, Tests und Build fehlerfrei. Melde geänderte Dateien und neue Schlüssel.
