# EMU Cockpit · S9b · Offene Posten, Firmendaten, Kundenakte, Einnahmen, Datei-Import (RE1 bis RE3, RE10, RE18, RE22)

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf. Gesendet 06.10.2026 nach S9a.

## Nachricht

Stufe S9b. Wieder **keine Änderung an der Datenbank, keine Migration, keine Edge Function**. Baue auf `src/lib/belege.ts` aus S9a auf. Alle Texte über i18n in **de.ts und bs.ts**, keine Gedankenstriche.

### 0. Korrekturen aus S9a

- Ids aus der Datenbank kommen als Zahl. In `rechnungen.$id.tsx` (Kundenwahl im Entwurf, Kontowahl im Zahlungsdialog) und `rechnungen.index.tsx` (NeuDialog) `SelectItem value={String(k.id)}` setzen, sonst zeigt die Kundenwahl im Entwurf den gespeicherten Kunden nicht an. Beim Speichern weiter `String(v)` für `empfaenger_id` und die Zahl für `p_konto_id`/`p_kunde_id`.
- Knopf „Vorschau“ nur für Rolle admin (die Edge Function lässt nur den Inhaber zu).
- `Info` erzeugt `dt`/`dd`: im Kopfbereich der ausgestellten Belegseite den Grid-Container als `dl` statt `section` rendern, damit das HTML gültig ist.

### 1. Zahlungsdialog teilen

Falls der Dialog „Zahlung erfassen“ aus S9a noch in `rechnungen.$id.tsx` steckt: nach `src/components/belege/ZahlungDialog.tsx` auslagern (Props: Belegzeile mit `id, nummer, waehrung, offen`, onClose, onDone) und in beiden Seiten nutzen. Aufruf bleibt `rpc("f_zahlung_erfassen", { p_beleg_id, p_betrag, p_datum, p_konto_id, p_referenz, p_waehrung, p_kurs, p_notiz })`.

### 2. Seite `/rechnungen/offen` (Datei `rechnungen.offen.tsx`, Platzhalter ersetzen)

- Quelle View `v_offene_posten`, Spalten verbindlich: `id,art,nummer,status,empfaenger_name,kundennummer,empfaenger_id,ausstellungsdatum,faellig_am,waehrung,brutto,bezahlt_eur,offen,ueberfaellig,tage_ueberfaellig,mahnstufe,guthaben`.
- Sortierung: überfällige zuerst, dann nach `faellig_am`.
- Spalten: Nummer (Link `/rechnungen/$id`), Art (`artLesbar`), Empfänger mit Kundennummer (Link `/kunden/$id` über `empfaenger_id`), Datum, Fällig, Tage überfällig (rot ab 1), Brutto mit Währung, Bezahlt in EUR, Offen mit Währung, Hinweis (Pill „Guthaben“ wenn `guthaben`), Mahnstufe (vorerst „–“).
- Filter-Chips: alle, nur überfällig, Guthaben. Suche nach Nummer oder Empfänger.
- Zeile anklicken markiert sie, **Taste B** öffnet den Zahlungsdialog vorbelegt mit Betrag `offen` und Datum heute, Enter bucht (Muster wie Taste B in `abrechnung.auszahlungen.tsx`). Knopf „Zahlung“ je Zeile für Rollen admin und buchhaltung. Bei Guthaben (offen negativ) keinen Zahlungsknopf, nur den Hinweis.
- Fußzeile: Summen Offen **je Währung getrennt**, Anzahl überfällig.

### 3. Seite `/verwaltung/firma` (Datei `verwaltung.firma.tsx`, Platzhalter ersetzen, nur admin)

Vier Abschnitte untereinander:

1. **Firmendaten** aus Tabelle `firmendaten` (`id,name,inhaber,strasse,plz,ort,land,uid,gisa_nr,email,telefon,web,logo_pfad,fusszeile,gueltig_ab,quelle,erfasst_von,erfasst_am`), neueste Fassung mit `gueltig_ab` bis heute oben als Formular. „Als neue Fassung speichern“ legt per `insert` eine neue Zeile an, Feld „gültig ab“ (Pflicht, Vorgabe heute, eindeutig), Quelle Vorgabe „Cockpit“. Ältere Fassungen darunter einklappbar. Hinweis: „Jeder Beleg übernimmt beim Ausstellen einen festen Abzug. Ausgestellte Belege ändern sich nicht.“ Das Logo ist im PDF fest hinterlegt, kein Upload.
2. **Bankkonten** aus Tabelle `bankkonten` (`id,bezeichnung,bank,kontoinhaber,iban,bic,zweck,standard_rechnung,aktiv,notiz,quelle,erfasst_von,erfasst_am`). Tabelle mit IBAN in Vierergruppen (`ibanGruppen` aus `@/lib/abrechnung`), Zweck lesbar (rechnungen „Rechnungen“, tiktok „TikTok-Auszahlungen“, gehaelter „Gehälter“, sonstiges „Sonstiges“), Marke „Standard für Rechnungen“. Aktionen: „Neues Konto“ (`insert`, Quelle Pflicht, Vorgabe „Cockpit“; die Datenbank prüft die IBAN-Prüfziffer, Fehler 23514 als „IBAN ungültig“ zeigen), „Als Standard setzen“ per `rpc("f_bankkonto_standard", { p_id })`, „Deaktivieren“ und „Aktivieren“ per `update` von `aktiv`. Warnung, wenn kein aktives Standardkonto existiert: „Ohne Standardkonto lässt sich keine Rechnung ausstellen.“
3. **Nummernkreise** aus Tabelle `nummernkreise` (`code,jahr,praefix,stellen,letzte_nummer`), nur lesen. Spalten Reihe (RE Rechnung, ST Storno und Korrektur, GS Gutschrift, AA Auszahlungsabrechnung, AN Angebot), Jahr, letzte Nummer, nächste Nummer als Text `praefix-jahr-NNN` mit `stellen` Ziffern. Hinweis: „Nummern vergibt nur das Ausstellen, lückenlos und unveränderbar.“
4. **Steuerregeln** aus View `v_steuerregeln` (`code,version,bezeichnung,satz_pct,hinweis_de,hinweis_en,grundlage,braucht_uid,zm_pflicht,befreiungsgrund_pflicht,belegstatus,quelle_url,gueltig_ab,fassungen`). Tabelle mit Code, Bezeichnung, Satz, Hinweis auf dem Beleg (de), Grundlage, Stand (belegt grün, prüfen gelb), gültig ab, Fassung, Link Quelle. Aktion „Neue Fassung“: Dialog vorbelegt mit der aktuellen Fassung, `insert` in Tabelle `steuerregeln` mit `version = version + 1`, alle Felder, gültig ab Vorgabe heute. Hinweis: „Ausgestellte Belege behalten ihre Fassung.“

### 4. Kundenakte `kunden.$id.tsx`

- Die Reiter „Belege“ und „Offene Posten“ freischalten (Zusatz „folgt S9“ entfernen, in `ALLE_TABS` aufnehmen).
  - Belege: `v_belege_liste` mit `empfaenger_typ = "kunde"` und `empfaenger_id = String(k.id)`, alle Status, neueste zuerst. Spalten Nummer, Art, Datum, Brutto, Offen, Status. Zeile nach `/rechnungen/$id`.
  - Offene Posten: `v_offene_posten` mit `empfaenger_id = String(k.id)`, Spalten wie auf `/rechnungen/offen`, mit Zahlungsknopf.
- Im Kopf für admin Knopf „Neue Rechnung“: `rpc("f_beleg_entwurf", { p_kunde_id: k.id })`, dann nach `/rechnungen/$id`.

### 5. Einnahmen `abrechnung.einnahmen.tsx`

- Spalte Belegnummer: hat die Zeile `beleg_id`, zeige die Nummer als Link nach `/rechnungen/$id` statt der Eingabezelle. Ohne `beleg_id` bleibt die Eingabezelle wie bisher.
- Tabelle Sonstige Erlöse: neue Spalte „Beleg“ mit Link, wenn `beleg_id` gesetzt ist.
- Hinweis unter der Bonus-Tabelle: „Portalbelege mit PDF unter Rechnungen → Portalbeleg erfassen.“ mit Link `/rechnungen`.

### 6. Datei-Import

Neue i18n-Schlüssel `dateien.ziel.beleg` = „Beleg“ und `dok.typ.beleg` = „Beleg“, damit die vierzehn übernommenen Beleg-PDFs lesbar erscheinen. Sonst keine Änderung.

### 7. Prüfen

`bunx tsgo --noEmit`, Tests und Build fehlerfrei. Melde geänderte Dateien und neue Schlüssel.
