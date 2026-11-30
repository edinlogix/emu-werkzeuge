# EMU Cockpit · S8a · Auftrag an Lovable

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf
Gesendet 06.10.2026 nach den Migrationen emu_cockpit_s8_*.

## Nachricht

Stufe S8, Teil a: Abrechnung und Auszahlungen. Die Datenbank ist fertig, ändere nichts daran. Alle Rechnungen laufen in der Datenbank, die Oberfläche zeigt nur an und ruft RPCs auf. Bauregeln aus dem Project Knowledge, Texte in `de.ts` und `bs.ts`, Beträge mit `eur()`, Daten mit `datum()`, Monate mit `monatLabel()`. Spalten- und Parameternamen unten sind verbindlich, nichts raten. Fehler der Datenbank wie gewohnt mit `zeigeFehler`, sie sind auf Deutsch. Schreiben darf nur der Inhaber (Rolle admin), die Buchhaltung sieht `/abrechnung` nur lesend ohne Knöpfe.

**1. Hilfen** `src/lib/abrechnung.ts`
- Status lesbar: offen „offen“, bezahlt „bezahlt“, an_schulden „an Schulden“, kein_umsatz „kein Umsatz“, on_hold „angehalten“, uebertrag „Übertrag“, gestundet „gestundet“. StatusPill: bezahlt ok, offen achtung, gestundet und on_hold warnung, Rest neutral.
- Listen: BK, DE, UK, AGENTI „Agenti“, KAMPANIJE „Kampagnen“, leer „ohne Liste“. Reihenfolge so.
- `monatParam(m)` und `ausMonat(year, month)` für `YYYY-MM`.
- `csvUeberweisung(zeilen)`: Spalten Name;Kontoinhaber;IBAN;Betrag;Verwendungszweck, Trennzeichen Semikolon, Dezimalkomma, UTF-8 mit BOM. Verwendungszweck „EMU Abrechnung {monatLabel} {name}“. Datei `ueberweisungsliste_{YYYY-MM-DD}.csv`.
- `zahlungswegLesbar`: ueberweisung „Überweisung“, bar „Bar“, paypal „PayPal“, sonstiges „Sonstiges“.

**2. `/abrechnung`** (Datei `abrechnung.index.tsx` ersetzt den Platzhalter). Ohne `?m` die Monatsliste, mit `?m=YYYY-MM` (wie bei den Monatswerten, `istMonat`) der Monat.
- Monatsliste aus `v_abrechnung_monate`, neuester zuerst: monat_text, Status (offen, „freigegeben“ wenn freigegeben_am gesetzt, abgeschlossen), Kurse fx_usd_eur und fx_einnahmen_usd_eur, Zeilen, Brutto, Verrechnung, Netto, offen_anzahl und offen_eur. Hinweise als kleine Marken: „vorläufig“ (vorlaeufig), „Kurse nicht bestätigt“ (kurse_bestaetigt_am leer), „Regel fehlt {n}“, „Wert fehlt {n}“ (Länge von regel_fehlt und wert_fehlt), rot „Abweichung zum Excel {n}“ (abweichungen_offen). Klick öffnet den Monat. Knopf „Nächsten Monat anlegen“ ruft `rpc('f_periode_anlegen', { p_jahr, p_monat })` für den Monat nach dem neuesten.
- Monatskopf: monat_text, Status, Kurse mit Quelle und „bestätigt am {kurse_bestaetigt_am} von {kurse_bestaetigt_von}“. Knöpfe nur Inhaber und nur wenn status nicht abgeschlossen:
  - „Kurse bestätigen“: Dialog mit drei Zahlenfeldern (Auszahlung USD→EUR, Einnahmen USD→EUR, Coins→USD), vorbelegt, `rpc('f_kurse_bestaetigen', { p_jahr, p_monat, p_fx_usd_eur, p_fx_einnahmen, p_fx_coins })`. Antwort `{ geaendert, neu_berechnen }`, bei neu_berechnen Toast „Kurse geändert, bitte neu berechnen.“
  - „Berechnen“: `rpc('f_abrechnung_berechnen', { p_jahr, p_monat })`. Antwort `{ berechnet, unveraendert, entfernt, wert_leer, regel_fehlt, wert_fehlt }`, Toast „{berechnet} berechnet, {unveraendert} unverändert“.
  - „Freigeben“: `rpc('f_periode_freigeben', { p_jahr, p_monat })`. Antwort `{ ok }` oder `{ ok: false, offene_punkte: [{ art, text, anzahl, liste? }] }`.
  - „Abschließen“ mit Rückfrage „Danach lässt sich der Monat nicht mehr ändern.“: `rpc('f_periode_abschliessen', { p_jahr, p_monat })`, gleiche Antwortform.
  - Offene Punkte als Liste mit Sprung: kurse öffnet den Kursdialog, freigabe den Freigeben-Knopf, monatswerte `/performance/monatswerte?m=`, regeln `/verwaltung/regeln`, zeilen setzt den Filter „ohne Endstatus“, einnahmen `/abrechnung/einnahmen?m=`, ausgaben `/abrechnung/ausgaben?m=`, abgleich `/ergebnis?m=`.
- Kästen über der Tabelle, wenn nicht leer: „Regel fehlt“ mit den Namen aus regel_fehlt (`[{ creator_id, name }]`), Klick `/verwaltung/regeln?creator={creator_id}`. „Wert fehlt“ mit den Namen aus wert_fehlt, Klick `/performance/monatswerte?m=`.
- Zeilen aus `v_abrechnung_zeilen` des Monats, gruppiert nach liste in der Reihenfolge oben, je Gruppe Zwischensumme Brutto, Verrechnung, Netto, ganz unten Summe. Spalten: name (BezugLink creator), Umsatz mit Währung (USD als Zahl mit $, Coins als ganze Zahl „Coins“, EUR mit eur), Anteil %, Brutto, Verrechnung, Netto, Status, Info-Symbol mit Tooltip aus hinweis, notiz und zahlung_notiz. Bei art kampagne oder korrektur vor dem Namen eine Marke „Kampagne“ oder „Korrektur“ mit bezeichnung als Tooltip. Bezahlte Zeilen zeigen „bezahlt {bezahlt_eur} am {bezahlt_am}“, gestundete „bis {stundung_bis}“. Filterchips: alle, ohne Endstatus (offen, on_hold), offen zum Auszahlen (netto_eur > 0 und status offen).
- Zeilenmenü (Inhaber, Monat offen):
  - „Status ändern“: Auswahl offen, kein Umsatz, an Schulden, angehalten, Übertrag, Feld Grund (Pflicht bei angehalten und Übertrag). `rpc('f_abrechnung_status', { p_ids: [id], p_status, p_grund })`.
  - „Stunden bis …“ (nur netto_eur > 0): Datum (Pflicht, in der Zukunft), Grund, vereinbart am (Standard heute), vereinbart mit. `rpc('f_stundung_setzen', { p_id, p_bis, p_grund, p_vereinbart_am, p_vereinbart_mit })`.
  - „Auszahlen“: derselbe Dialog wie unter Auszahlungen.
  - „Zahlung zurücknehmen“ (nur bezahlt): Grund Pflicht, `rpc('f_auszahlung_zuruecknehmen', { p_ids: [id], p_grund })`.
- Monat abgeschlossen: Zeilenmenü nur „Korrektur im offenen Monat“: Monat (Auswahl der offenen Monate), Betrag über 0, Grund. `rpc('f_zusatzzeile_anlegen', { p_jahr, p_monat, p_creator_id, p_art: 'korrektur', p_betrag_eur, p_bezeichnung: grund, p_verweis_id: id })`.
- Knopf „Kampagnen-Bonus“ (Inhaber, Monat offen): Creator-Auswahl (aus `creators` mit art creator), Betrag, Bezeichnung. `rpc('f_zusatzzeile_anlegen', { p_jahr, p_monat, p_creator_id, p_art: 'kampagne', p_betrag_eur, p_bezeichnung })`.

**3. `/abrechnung/auszahlungen`** (nur Inhaber), Reiter in der Adresse (`tab`): offen, bezahlt, gestundet, schulden.
- Reiter Offen aus `v_offene_auszahlungen`, gruppiert nach monat und liste mit Zwischensummen und Gesamtsumme. Zeilen mit angehalten = true kommen in einen eigenen Block „Angehalten“ unten, ohne Häkchen. Spalten: Häkchen, name, Monat, Liste, Netto, Frist (frist_bis, rot bei ueberfaellig), Status (offen, „aus Stundung“ bei aus_stundung), KYC (Marke „KYC fehlt“ wenn kyc_vorhanden false), IBAN (nur die letzten 4 Zeichen, sonst „fehlt“), Info-Symbol mit hinweis.
- Zeile markieren und Taste B, oder Zeilenknopf „Buchen“: Dialog „Auszahlung buchen“ mit Betrag (vorbelegt netto_eur), Datum (heute), Zahlungsweg (Auswahl, Standard der zuletzt benutzte aus localStorage, sonst ueberweisung), Grund. Weicht der Betrag ab: Differenz anzeigen, Grund Pflicht. Enter bucht: `rpc('f_auszahlung_buchen', { p_ids: [id], p_datum, p_zahlungsweg, p_betrag, p_grund })`. Antwort `{ gebucht, summe_eur }`.
- Mehrere Häkchen: „Ausgewählte buchen ({n} · {Summe})“ mit Datum und Zahlungsweg, `rpc('f_auszahlung_buchen', { p_ids, p_datum, p_zahlungsweg })` ohne p_betrag.
- Nach jeder Buchung Toast mit „Rückgängig“ für 10 Sekunden: `rpc('f_auszahlung_zuruecknehmen', { p_ids, p_grund: 'Sofort rückgängig' })`.
- Knopf „Überweisungsliste (CSV)“: ausgewählte Zeilen, ohne Auswahl alle außer Angehalten, mit `csvUeberweisung`.
- Reiter Bezahlt: `v_abrechnung_zeilen` mit status bezahlt, bezahlt_am der letzten 90 Tage, neueste zuerst. Spalten name, Monat, bezahlt_eur, bezahlt_am, zahlungsweg lesbar, zahlung_notiz. Zeilenknopf „Zurücknehmen“ mit Pflichtfeld Grund wie oben.
- Reiter Gestundet: `v_abrechnung_zeilen` mit status gestundet. Spalten name, Monat, Netto, stundung_bis, stundung_grund, stundung_vereinbart_am, stundung_vereinbart_mit. Zeilenknopf „Stundung aufheben“: `rpc('f_abrechnung_status', { p_ids: [id], p_status: 'offen' })`.
- Reiter Schulden aus `v_schulden`: name, typ lesbar (schuld „Schuld“, vorschuss „Vorschuss“), grund, ursprung_eur, getilgt_eur, rest_eur, eroeffnet_monat, letzte_tilgung. Getilgte (status getilgt) ausgeblendet, Schalter „Getilgte zeigen“. Aufklappen zeigt die Tilgungen aus `v_tilgungen` mit debt_id: monat, betrag_eur, „aus der Abrechnung“ oder „Zahlung“ (manuell), notiz.
  - „Schuld oder Vorschuss anlegen“: Creator, Typ, Betrag, Grund (Pflicht), Datum. `rpc('f_schuld_anlegen', { p_creator_id, p_typ, p_betrag, p_grund, p_datum })`. Hinweis im Dialog: „Die nächste Berechnung verrechnet automatisch, älteste Schuld zuerst.“
  - Zeilenknopf „Tilgung buchen“ (nur status offen): Betrag (höchstens rest_eur), Datum, Notiz. `rpc('f_schuld_tilgen', { p_debt_id, p_betrag, p_datum, p_notiz })`.

**4. Spaltennamen, verbindlich**
- `v_abrechnung_monate`: period_id, year, month, monat, monat_text, status, fx_usd_eur, fx_einnahmen_usd_eur, fx_coins_usd, fx_km_eur, quelle, kurse_bestaetigt_am, kurse_bestaetigt_von, freigegeben_am, freigegeben_von, abgeschlossen_am, abgeschlossen_von, zeilen, ohne_endstatus, brutto_eur, verrechnung_eur, netto_eur, offen_anzahl, offen_eur, regel_fehlt, wert_fehlt, vorlaeufig, ausgaben_offen, abweichungen_offen.
- `v_abrechnung_zeilen`: id, period_id, year, month, monat, monat_status, art, bezeichnung, verweis_id, liste, creator_id, username, name, markt, umsatz, waehrung, anteil_pct, brutto_eur, brutto_genau, verrechnung_eur, netto_eur, status, notiz, hinweis, bezahlt_eur, bezahlt_am, zahlungsweg, zahlung_notiz, stundung_bis, stundung_grund, stundung_vereinbart_am, stundung_vereinbart_mit, regel_id, monatswert_id, quelle, excel_zeile, geaendert_am.
- `v_offene_auszahlungen`: alle Spalten von v_abrechnung_zeilen plus frist_bis, ueberfaellig, aus_stundung, angehalten, kyc_vorhanden, kontoinhaber, iban.
- `v_schulden`: id, creator_id, username, name, typ, grund, ursprung_eur, getilgt_eur, rest_eur, status, eroeffnet_monat, letzte_tilgung, notiz, quelle, angelegt_am.
- `v_tilgungen`: id, debt_id, monat, betrag_eur, settlement_id, manuell, notiz, angelegt_am.

**5. Abschluss**
`bunx tsgo --noEmit`, Tests und Build fehlerfrei. Melde geänderte Dateien und offene Punkte.
