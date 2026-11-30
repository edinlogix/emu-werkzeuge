# EMU Cockpit · S12 · Bankabgleich (RE10, Auftrag Edin 06.10.2026)

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf. Datenbank: Migration `emu_cockpit_s12_bankimport`, Datei `db/S12_bankimport.sql`. Edge Function `bank-import` v1.

## Nachricht

Stufe S12: neue Seite Bankabgleich. **Keine Änderung an Datenbank oder Edge Function, keine Migration.** Alles ist vorhanden und getestet. Texte über i18n in de.ts und bs.ts, keine Gedankenstriche. Beträge mit den vorhandenen Helfern `eur()`, `geldW()` und `datum()`.

### 1. Navigation

In `nav.ts` in der Gruppe Finanzen nach "Einnahmen": `{ to: "/abrechnung/bank", label: "nav.bank", icon: Landmark, rollen: INHABER, stufe: "S12" }`. de "Bankabgleich", bs "Usklađivanje banke". Neue Route `src/routes/_app/abrechnung.bank.tsx`.

### 2. Datei einlesen

- Oben eine Karte "Umsatzliste einlesen" mit Dateiauswahl und Ziehen-und-Ablegen, nur `.csv`, höchstens 5 MB.
- Datei als ArrayBuffer lesen, in Base64 wandeln, in Blöcken zu 32 KB, damit nichts überläuft. Dann `supabase.functions.invoke("bank-import", { body: { datei, dateiname } })`. Fehler über `fnFehler` aus `src/lib/belege.ts` anzeigen.
- Antwort: `{ format: "btv" | "bank99", eigenes_konto, konto_id, konto, zeilen_gesamt, von, bis, dateiname, sha256, eingaenge: Eingang[] }`.
- `Eingang` hat genau diese Felder: `schluessel, buchungsdatum, valutadatum, betrag, waehrung, partner, partner_iban, partner_bic, verwendungszweck, buchungstext, referenz, original_betrag, original_waehrung, kurs, kurswert_eur, spesen_eur, relevant, grund`.
- Vorschau darunter:
  - Zeile mit Bank, Zeilen gesamt, Zeitraum und "X Eingänge, Y erkannt".
  - Auswahl Konto aus `bankkonten` (`id,bezeichnung,bank,aktiv`, nur aktive), vorbelegt mit `konto_id`.
  - Tabelle mit Häkchen, Datum, Betrag, Absender `partner`, Verwendungszweck gekürzt mit Tooltip, Original als `geldW(original_betrag, original_waehrung)`, Spesen, Erkannt als StatusPill mit `grund`.
  - Vorbelegt sind genau die Zeilen mit `relevant: true`. Knöpfe "Alle erkannten" und "Keine".
  - Hinweis: "Es werden nur Zahlungseingänge gelesen. Gespeichert werden nur die abgehakten Zeilen."
- Knopf "X Eingänge übernehmen" ruft `rpc("f_bank_import", { p_konto_id, p_format: format, p_dateiname: dateiname, p_sha256: sha256, p_zeilen })`. `p_zeilen` sind die abgehakten Eingänge mit allen Feldern außer `relevant` und `grund`.
- Antwort `{ import_id, zeilen, neu, doppelt, schon_gebucht, offen }`. Toast: "{neu} neu, davon {schon_gebucht} schon gebucht. {doppelt} waren schon da." Danach Vorschau leeren und Listen neu laden.

### 3. Liste der Eingänge

- Quelle `v_bank_umsaetze` mit genau diesen Spalten: `id, konto_id, konto, import_id, buchungsdatum, valutadatum, betrag, waehrung, partner, partner_iban, verwendungszweck, referenz, original_betrag, original_waehrung, kurs, kurswert_eur, spesen_eur, status, gebucht_typ, gebucht_ref, ignoriert_grund, erledigt_von, erledigt_am, erfasst_am, vorschlag`.
- `vorschlag` ist jsonb oder null: `{ art: "beleg" | "einnahme" | "hinweis", ziel_id?: string, text: string, offen?: number, waehrung?: string, abweichung?: boolean, geplant_usd?: number, schaetzung?: boolean }`.
- FilterChips Status: Offen `neu`, Gebucht `gebucht`, Ignoriert `ignoriert`, Alle. Standard Offen. Dazu Filter Konto. Sortierung nach `buchungsdatum` absteigend.
- Spalten: Datum, Konto, Betrag, Original mit Kurs, Spesen, Absender, Verwendungszweck, Vorschlag, Aktionen.
- Vorschlag:
  - Bei `beleg` und `einnahme` den `text` zeigen. Bei `abweichung` dazu StatusPill achtung "Betrag weicht ab", bei `schaetzung` StatusPill info "ersetzt die Schätzung".
  - Bei `hinweis` den Text grau.
- Aktionen bei Status neu:
  - "Buchen" nur bei Vorschlag `beleg` oder `einnahme`: `rpc("f_bank_buchen", { p_id })`. Toast "Gebucht", bei `spesen_eur > 0` mit dem Zusatz "Spesen {betrag} als Ausgabe gebucht".
  - "Zuordnen" öffnet einen Dialog mit Suche über `v_bank_ziele`, Spalten `typ, ziel_id, text, betrag, waehrung, datum`. Auswahl ruft `rpc("f_bank_buchen", { p_id, p_ziel_typ: typ, p_ziel_id: ziel_id })`.
  - "Ignorieren" öffnet einen kleinen Dialog mit optionalem Grund: `rpc("f_bank_ignorieren", { p_id, p_grund })`.
- Bei Status ignoriert: Grund zeigen und Knopf "Zurücksetzen": `rpc("f_bank_zuruecksetzen", { p_id })`.
- Bei Status gebucht: `gebucht_typ` lesbar als Zahlung, Einnahme oder "war schon gebucht" für `vorhanden`, dazu `erledigt_am`.
- Nach jeder Aktion die Abfragen für Bank, Belege, Offene Posten, Einnahmen und Ausgaben neu laden.
- Fehler über `zeigeFehler`.

### 4. Importe

Einklappbarer Abschnitt "Bisherige Importe" aus `v_bank_importe` mit genau diesen Spalten: `id, konto_id, konto, format, dateiname, zeilen, neu, doppelt, schon_gebucht, von, bis, importiert_von, importiert_am, noch_offen`.

### 5. Nicht ändern

Keine anderen Seiten, kein neues Design. Handy: Tabellen als Karten wie auf den anderen Finanzseiten.
