# EMU Cockpit · S8b · Auftrag an Lovable

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf
Zu senden nach der Prüfung von S8a.

## Nachricht

Stufe S8, Teil b: Einnahmen, Ausgaben mit Lohn, Ergebnis mit Excel-Abgleich, Abrechnungsregeln mit Bankdaten. Die Datenbank ist fertig, ändere nichts daran. Gleiche Regeln wie in S8a: Logik in der Datenbank, Texte in `de.ts` und `bs.ts`, `eur()`, `datum()`, `monatLabel()`, Fehler mit `zeigeFehler`, Namen unten verbindlich. Monatswahl mit `?m=YYYY-MM` und der vorhandenen Komponente `MonatWahl`, Optionen aus `v_abrechnung_monate` (neuester zuerst), Standard der neueste Monat mit Einnahmen. Werte in Tabellenzeilen erfasst man direkt in der Zeile wie bei den Monatswerten (`Zelle` aus `performance.monatswerte.tsx`, speichern bei Verlassen und Enter), keine Detailkarten. Schreiben nur der Inhaber und nur in Monaten mit status offen, sonst nur lesen.

**0. Korrekturen an S8a**
- `KorrekturDialog` in `abrechnung.index.tsx`: vorbelegt ist der neueste offene Monat (`monate[0]`), nicht der älteste.
- `CreatorWahl` in `components/abrechnung/Dialoge.tsx`: statt der Auswahlliste mit über 500 Einträgen die vorhandene `CreatorSuche` aus `components/performance/Bausteine.tsx` verwenden. Nach der Wahl Handle (Monospace) und Anzeigename zeigen, daneben „Ändern“. Wert bleibt die creator id.
- Offene Punkte mit art regeln: hat der Punkt eine liste, den ersten Eintrag als `?creator={creator_id}` mitgeben.

**1. `/abrechnung/einnahmen`** (ersetzt den Platzhalter)
- Tabelle aus `v_einnahmen` des Monats mit art bonus, sortiert nach markt: Markt, Betrag USD (Zeile), Kurs, geplant EUR, Beleg-Nr (Zeile, Spalte beleg_nr), Eingang EUR, Eingang am, Kursdifferenz (grün über 0, rot unter 0), Status (geschaetzt „geschätzt“ neutral, eingereicht „eingereicht“ info, bezahlt „bezahlt“ ok), Beleg-Frist (beleg_frist, rot wenn überschritten und beleg_vorhanden false). Summenzeile für geplant, Eingang, Kursdifferenz.
- Speichern der Zeile: `rpc('f_einnahme_setzen', { p_jahr, p_monat, p_markt, p_betrag_usd, p_beleg_nr })`, nur das geänderte Feld mitschicken, die übrigen weglassen.
- Zeilenknopf „Eingang“: Dialog Betrag EUR und Datum, beide Pflicht. `rpc('f_einnahme_setzen', { p_jahr, p_monat, p_markt, p_eingang_eur, p_eingang_am })`.
- Knopf „Markt hinzufügen“: Markt (BK, DE, UK, AGENTI, SE ohne die vorhandenen) und Betrag USD, gleiche RPC.
- Zeilen mit art sonstige darunter nur lesend unter „Sonstige Erlöse“ mit Hinweis „Kommen ab Stufe S9 aus den eigenen Rechnungen.“
- Hinweis oben, wenn eine Bonus-Zeile nicht bezahlt ist oder keinen Beleg hat: „Ergebnis vorläufig: Portalbeleg oder Zahlungseingang fehlt.“

**2. `/abrechnung/ausgaben`** (ersetzt den Platzhalter)
- Aus `v_ausgaben` des Monats. Drei Blöcke: „Offen“ (offen true), „Bezahlt“ (offen false, steuer false), „Steuern und SV“ (steuer true). Je Block Summe.
- Spalten: Kategorie lesbar (miete „Miete“, plata „Plata“, gehalt „Gehalt“, lohnnebenkosten_dg „Lohnnebenkosten DG“, est „ESt“, svs „SVS“, auto „Auto“, sonstige „Sonstige“, steuerberatung „Steuerberatung“, teamhonorar „Teamhonorar“), Bezeichnung (Zeile), Betrag EUR (Zeile), bei betrag_km zusätzlich „{betrag_km} KM“, Netto (Zeile), Vorsteuer (Zeile), Partner, bezahlt am, Beleg (dokument_id als Link über die Datei aus `v_dokumente`), Notiz.
- Zeile speichern: Update direkt in `expenses` mit label, amount_eur, netto_eur, vorsteuer_eur.
- Im Block Offen je Zeile ein Datumsfeld „bezahlt am“ und ein Knopf „Bezahlt“: `rpc('f_ausgabe_bezahlt', { p_id, p_datum, p_betrag })`. Liegt das Datum in einem anderen Monat, Toast „Nach {Monat} verschoben, gebucht wird im Zahlungsmonat.“ Dazu „Verwerfen“ mit Rückfrage: `rpc('f_ausgabe_verwerfen', { p_id })`.
- Knopf „Wiederkehrende vorschlagen“: `rpc('f_ausgaben_vorschlagen', { p_jahr, p_monat })`, Antwort `{ vorgeschlagen }`, Toast „{n} Posten vorgeschlagen“.
- Knopf „Ausgabe erfassen“: Kategorie, Bezeichnung, Betrag, Netto, Vorsteuer, Partner (Auswahl aus `partner`), bezahlt am (optional, im gewählten Monat), Notiz. Insert in `expenses` mit period_id des Monats aus `v_abrechnung_monate`, category, label, amount_eur, netto_eur, vorsteuer_eur, partner_id, bezahlt_am, note.
- Knopf „Lohn erfassen“: Brutto, Netto, SV-AGA, BV, DB, DZ, KommSt, bezahlt am, Dokument. Vorbelegt aus `lohn_details` des Monats (monat = erster des Monats). Live-Anzeige „Lohnnebenkosten DG = SV-AGA + BV + DB + DZ + KommSt = {Summe}“. Dokument: Auswahl aus `v_dokumente` mit typ lohnverrechnung, daneben „LV-PDF hochladen“ mit dem vorhandenen Upload aus `DokumenteReiter` (bezugTyp firma, bezugId emu, Typ lohnverrechnung). `rpc('f_lohn_erfassen', { p_jahr, p_monat, p_brutto, p_netto, p_sv_aga, p_bv, p_db, p_dz, p_kommst, p_bezahlt_am, p_dokument_id })`.

**3. `/ergebnis`** (ersetzt den Platzhalter)
- Tabelle aus `v_guv`, Monate als Spalten ab Februar 2026, rechts Summe und Durchschnitt. Schalter „Januar zeigen (Sammelposten)“, Standard aus. Zeilen: Umsatzerlöse TikTok (umsatzerloese), Sonstige Erlöse (sonstige_erloese), Brutto-Auszahlungen (brutto_auszahlungen), Verrechnungen (verrechnungen), Netto-Auszahlungen (honorare_netto), Rohertrag (rohertrag, fett), Betrieblicher Aufwand (betrieblicher_aufwand), EBIT (ebit, fett), ESt und SVS (steuern_sv), Periodenergebnis (periodenergebnis, fett), Bruttomarge, EBIT-Marge, Nettomarge (bruttomarge_pct, ebit_marge_pct, nettomarge_pct, in der Summenspalte aus den Summen gerechnet). Negative Werte rot.
- Spaltenkopf: monatLabel kurz, Marke „vorläufig“ (vorlaeufig), Schloss bei monat_status abgeschlossen, roter Punkt mit Zahl, wenn `v_migration_abgleich` für den Monat Zeilen mit offen true hat.
- Klick auf eine Zahl: Umsatz und Sonstige `/abrechnung/einnahmen?m=`, Brutto bis Netto `/abrechnung?m=`, Aufwand und Steuern `/abrechnung/ausgaben?m=`.
- Klick auf einen Spaltenkopf setzt `?m=` und zeigt darunter „Abgleich mit dem Excel {Monat}“ aus `v_migration_abgleich` des Monats, sortiert nach reihenfolge: bezeichnung, excel_guv „GuV-Blatt“, excel_monatsblatt „Monatsblatt“, cockpit „Cockpit“, differenz (rot wenn offen, grau wenn geklärt), hinweis, Klärung mit klaerung, geklaert_von, geklaert_am. Inhaber: Zeilenknopf „Klären“ mit Pflichttext und Knopf „Ganzen Monat klären“: `rpc('f_abgleich_klaeren', { p_monat: 'YYYY-MM-01', p_kennzahl, p_klaerung })`, für den ganzen Monat p_kennzahl null. Ohne Zeilen: „Für diesen Monat gibt es keinen Abgleich.“

**4. `/verwaltung/regeln`** (ersetzt den Platzhalter, nur Inhaber)
- Tabelle aus `v_abrechnungsregeln`, Standard nur aktuell true, Schalter „Verlauf zeigen“. Spalten: name (BezugLink creator), markt, creator_status, Basis lesbar (usd_bonus „USD-Bonus“, match_coins „Match-Diamanten (Coins)“, fix_eur „Fester Betrag“), Anteil % oder betrag_eur, gueltig_ab, gueltig_bis („offen“), quelle, Dokument, IBAN (iban_vorhanden: Haken oder „fehlt“).
- `?creator=` öffnet direkt den Dialog „Neue Version“ für diesen Creator (Sprung aus der Abrechnung bei „Regel fehlt“).
- „Neue Version“ (Zeilenknopf, oben als „Regel anlegen“ mit Creator-Auswahl): Basis, Anteil % (nicht bei fix_eur), Betrag EUR (nur fix_eur), gültig ab (Datum, Standard Erster des nächsten offenen Monats), Quelle (Pflicht), Dokument (Auswahl aus `v_dokumente` des Creators). `rpc('f_regel_setzen', { p_creator_id, p_basis, p_anteil_pct, p_betrag_eur, p_gueltig_ab, p_quelle, p_dokument_id })`. Hinweis im Dialog: „Die laufende Version endet am Vortag. Offene Monate danach neu berechnen.“
- „Beenden“: Datum gültig bis. `rpc('f_regel_beenden', { p_regel_id, p_gueltig_bis })`.
- „Bankdaten“: Kontoinhaber, IBAN, BIC, Bank, Notiz, vorbelegt aus `creator_bankdaten` (creator_id, kontoinhaber, iban, bic, bank, notiz). `rpc('f_bankdaten_setzen', { p_creator_id, p_kontoinhaber, p_iban, p_bic, p_bank, p_notiz })`. IBAN in Vierergruppen anzeigen.
- Block „Teamhonorare“ darunter aus `teamhonorare` (bezeichnung, fixum_km, gueltig_ab, gueltig_bis, quelle, notiz): Anzeige mit „{fixum_km} KM = {Euro} € im Monat“ (Kurs 1,95583), Anlegen und Ändern direkt per Insert und Update. Hinweis: „Vertraulich, nur Inhaber.“

**5. Spaltennamen, verbindlich**
- `v_einnahmen`: id, period_id, year, month, monat, monat_status, art, markt, betrag, waehrung, kurs, geplant_eur, fest_eur, eingang_eur, eingang_am, kursdifferenz_eur, status, beleg_nr, beleg_id, beleg_vorhanden, beleg_frist, notiz, quelle.
- `v_ausgaben`: id, period_id, year, month, monat, monat_status, kategorie, bezeichnung, betrag_eur, netto_eur, vorsteuer_eur, betrag_km, bezahlt_am, offen, steuer, partner_id, partner, dokument_id, teamhonorar_id, notiz, quelle.
- `v_guv`: year, month, umsatzerloese, honorare_netto, rohertrag, betrieblicher_aufwand, ebit, steuern_sv, periodenergebnis, bruttomarge_pct, period_id, monat, monat_status, sonstige_erloese, brutto_auszahlungen, verrechnungen, vorlaeufig, ausgaben_offen, ebit_marge_pct, nettomarge_pct.
- `v_migration_abgleich`: monat, kennzahl, reihenfolge, bezeichnung, excel_guv, excel_monatsblatt, cockpit, differenz, cockpit_bei_migration, hinweis, geklaert_am, geklaert_von, klaerung, offen.
- `v_abrechnungsregeln`: id, creator_id, username, name, creator_status, markt, basis, anteil_pct, betrag_eur, gueltig_ab, gueltig_bis, aktuell, quelle, dokument_id, erfasst_von, erfasst_am, iban_vorhanden.
- `lohn_details`: id, expense_id, monat, person_email, brutto, netto, sv_aga, bv, db, dz, kommst, dokument_id.

**6. Abschluss**
`bunx tsgo --noEmit`, Tests und Build fehlerfrei. Melde geänderte Dateien und offene Punkte.
