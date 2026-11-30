# EMU Cockpit · S7a · Auftrag an Lovable

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf
Gesendet 06.10.2026 nach den Migrationen emu_cockpit_s7_*.

## Nachricht

Stufe S7, Teil a: Dokumente, Verträge, Datei-Import. Die Datenbank ist fertig, ändere nichts daran. Bauregeln aus dem Project Knowledge, Texte in `de.ts` und `bs.ts`. Spalten- und Parameternamen unten sind verbindlich, nichts raten. Alle Schreibwege laufen über die genannten RPCs oder Tabellen, die Rechte sitzen in RLS. Fehlermeldungen der Datenbank wie gewohnt mit `zeigeFehler` zeigen, sie sind auf Deutsch und verständlich.

**1. Hilfen** `src/lib/dokumente.ts`
- `sha256Hex(file: File)`: `crypto.subtle.digest('SHA-256', await file.arrayBuffer())` als Kleinbuchstaben-Hex.
- `sichererName(name)`: klein, ä→a, ö→o, ü→u, ß→ss, č ć→c, š→s, ž→z, đ→d, alles außer a-z 0-9 . _ - wird `_`, höchstens 80 Zeichen.
- `mimeAusEndung(name)`: pdf → application/pdf, jpg/jpeg → image/jpeg, png → image/png, xlsx → application/vnd.openxmlformats-officedocument.spreadsheetml.sheet, docx → application/vnd.openxmlformats-officedocument.wordprocessingml.document, sonst null. Endung ohne Rücksicht auf Groß- und Kleinschreibung.
- `oeffneDatei(bucket, pfad)`: `supabase.storage.from(bucket).createSignedUrl(pfad, 300)` und in neuem Tab öffnen.
- Erlaubt im Bucket `emu-dokumente`: PDF, JPG, PNG, XLSX, DOCX bis 20 MB. Vor dem Upload im Browser prüfen. Meldung: „Erlaubt sind PDF, JPG, PNG, XLSX und DOCX bis 20 MB.“

**2. DOK1 Komponente `DokumenteReiter({ bezugTyp, bezugId })`** in `src/components/ablage/`
- Liste aus `v_dokumente` mit `bezug_typ` und `bezug_id`, neueste zuerst. Spalten: titel (Klick öffnet die Datei über `oeffneDatei('emu-dokumente', pfad)`), typ lesbar, gültig von bis, Größe in KB oder MB, hochgeladen_von und hochgeladen_am, bei `aufbewahrungspflichtig` ein kleines Schloss mit Tooltip „Aufbewahrungspflicht bis {aufbewahrung_bis}“ oder ohne Datum „Aufbewahrung bis Vertragsende plus 7 Jahre“.
- Typen lesbar: vertrag „Vertrag“, vereinbarung „Vereinbarung“, kyc „KYC“, lohnverrechnung „Lohnverrechnung“, eingangsrechnung „Eingangsrechnung“, bescheid „Bescheid“, steuer „Steuer und Jahresabschluss“, tiktok_unterlage „TikTok-Unterlage“, sonstiges „Sonstiges“.
- Inhaber: Schalter „Gelöschte zeigen“ (Standard aus). Gelöschte Zeilen durchgestrichen mit geloescht_grund, geloescht_von, geloescht_am. Zeilenaktionen „Bearbeiten“ (titel, typ, gültig von, gültig bis) über `rpc('f_dokument_aendern', { p_id, p_titel, p_typ, p_gueltig_von, p_gueltig_bis })` und „Löschen“ mit Pflichtfeld Grund über `rpc('f_dokument_loeschen', { p_id, p_grund })`. Ist `loeschbar` false: Knopf deaktiviert mit Tooltip wie beim Schloss.
- Knopf „Dokument hochladen“ (Taste D in der Akte, wie N, A, T): Datei wählen oder hineinziehen, Typ (Manager nur „TikTok-Unterlage“ und „Sonstiges“), Titel vorbelegt mit dem Dateinamen ohne Endung, gültig von, gültig bis (Datumsfelder, Ende nicht vor Beginn). Ablauf: Prüfung Typ und Größe, `sha256Hex`, Upload nach `emu-dokumente` unter `${bezugTyp}/${bezugId}/${crypto.randomUUID()}-${sichererName(name)}` mit `contentType` aus `file.type` oder `mimeAusEndung`, `upsert: false`. Danach `rpc('f_dokument_anlegen', { p_bezug_typ, p_bezug_id, p_typ, p_titel, p_pfad, p_sha256, p_gueltig_von, p_gueltig_bis, p_bestaetigt: false })`. Antwort jsonb: `{ ok: true, id }` oder `{ ok: false, hinweis: 'doppelt', vorhanden: [{ id, titel, bezug_typ, bezug_id }] }`. Bei „doppelt“ fragen: „Diese Datei liegt schon im Cockpit{: Titel}. Trotzdem anlegen?“ Ja ruft dieselbe RPC mit `p_bestaetigt: true`. Erfolg: Toast, Liste und Verlauf neu laden.
- Leer: „Noch keine Dokumente.“

**3. DOK2 Komponente `VertraegeBlock({ bezugTyp, bezugId })`**, nur Inhaber, steht in der Akte über dem DokumenteReiter
- Liste aus `v_vertraege` für die Akte: art_lesbar, partei, beginn, ende („unbefristet“ ohne Ende), kuendigungsfrist_tage, verlaengerung_monate („verlängert sich um {n} Monate“), kuendigen_bis, status als StatusPill (aktiv ok, laeuft_aus achtung „läuft aus“, beendet neutral), bei `warnung` rote Zeile „Frist {naechste_frist}, noch {tage_bis_frist} Tage“ (frist_art kuendigung: „Kündigungsfrist“, ende: „Ende“), Dokument als Link über `dokument_pfad`.
- „Vertrag anlegen“ und „Bearbeiten“: Insert und Update direkt in `vertraege` mit den Feldern art, partei, beginn, ende, kuendigungsfrist_tage, verlaengerung_monate, tier, dokument_id, notiz. Arten: backstage_beziehung „Backstage-Beziehung“, creator_vereinbarung „Creator-Vereinbarung“, vip_vertrag „VIP-Vertrag“, sponsoring „Sponsoring“, dienstverhaeltnis „Dienstverhältnis“, teamvereinbarung „Teamvereinbarung“, tiktok_marktvertrag „TikTok-Marktvertrag“, dienstleister „Dienstleistervertrag“. Tier nur bei Backstage-Beziehung zeigen. dokument_id als Auswahl aus den nicht gelöschten Dokumenten derselben Akte. Datumsfelder als Datumsauswahl, nie als Freitext. Verlängerung nur mit Ende. Vorlage-Knopf „VIP-Vorlage“ setzt Ende auf Beginn plus 3 Jahre, Kündigungsfrist 60, Verlängerung 12.
- Zeilenaktionen: „Verlängern“ mit neuem Ende und Notiz über `rpc('f_vertrag_verlaengern', { p_id, p_neues_ende, p_notiz })`, „Auslaufen lassen“ mit Notiz über `rpc('f_vertrag_auslaufen', { p_id, p_notiz })`, „Beenden“ setzt per Update `status = 'beendet'`.

**4. Einbau in die Akten**
- Creator-Akte: Reiter Dokumente ersetzt den Platzhalter: VertraegeBlock (nur Inhaber), darunter DokumenteReiter mit bezug creator.
- Partner-Akte und Kunden-Akte: Reiter „Dokumente · folgt mit S7“ wird „Dokumente“ mit VertraegeBlock und DokumenteReiter.
- VorgangAktionen der drei Akten: zusätzlich „Dokument (D)“, öffnet den Upload-Dialog.

**5. `/ablage`** (nav.ts stufe S7, Rollen bleiben Inhaber und Manager), Reiter in der Adresse (`tab`)
- Reiter Verträge (nur Inhaber, Standard für den Inhaber): alle aus `v_vertraege`, sortiert warnung zuerst, dann naechste_frist aufsteigend, ohne Frist zuletzt. Filter status (Standard aktiv und läuft aus) und art in der Adresse. Spalten wie im VertraegeBlock plus Akte als BezugLink (bezug_typ, bezug_id, bezug_name). Gleiche Zeilenaktionen.
- Reiter Dokumente: alle sichtbaren aus `v_dokumente`, Filter typ, bezug_typ und Suche im Titel in der Adresse, Spalte Akte als BezugLink. Manager sehen hier nur, was RLS erlaubt.
- Reiter Firma (nur Inhaber): DokumenteReiter mit bezugTyp `firma` und bezugId `emu`.
- BezugLink: Typ `firma` verlinkt auf `/ablage?tab=firma` mit Text „EMU Live Agentur“.

**6. Verlauf** (`VerlaufListe`): neue Typen aus `v_verlauf`. typ `dokument` mit ereignis `hochgeladen` oder `geloescht` (details: id, typ, pfad, grund), Text ist der Titel, Klick auf hochgeladene öffnet die Datei. typ `vertrag` mit ereignis `angelegt` (details: id, art, beginn, ende, status). Neue Filterchips „Dokument“ und „Vertrag“. Aufgaben-Art `vertrag` lesbar „Vertrag“.

**7. Datei-Import** `/verwaltung/dateien` (neue Route, nav.ts Gruppe Verwaltung, nur Inhaber, stufe S7, Text „Datei-Import“)
- Knöpfe „Ordner wählen“ (input mit webkitdirectory) und „Dateien wählen“ (multiple), dazu eine Ablagefläche, die auch Ordner annimmt (DataTransferItem.webkitGetAsEntry rekursiv).
- Für jede Datei `sha256Hex` mit Fortschritt „Prüfe {i} von {n}“. Dann einmal `rpc('f_datei_import_abgleich', { p_hashes })`. Rückgabe je Hash: sha256, zustand (`offen`, `erledigt`, `uebersprungen`, `vorhanden`, `unbekannt`), ziel (`dokument`, `medien_vorschau`), bucket, pfad, dateiname, titel, typ, bezug_typ, bezug_id, bezug_name, medien_id.
- Tabelle: Datei und Größe, Ziel („Dokument“, „Vorschaubild“), Akte, Titel, Typ, Zustand lesbar: offen „wird übernommen“ (mit Häkchen, Standard an), erledigt „schon übernommen“, vorhanden „liegt schon im Cockpit“, unbekannt „nicht in der Importliste“. Gleicher Hash zweimal in der Auswahl: nur die erste Datei zählt, die zweite „doppelt in der Auswahl“.
- „Übernehmen ({n})“: nacheinander je Datei Upload nach `bucket` unter `pfad` mit `contentType` aus `mimeAusEndung` (jpg also image/jpeg), `upsert: false`. Meldet der Speicher „existiert schon“ (409 oder „Duplicate“), trotzdem weiter. Dann `rpc('f_datei_import_abschliessen', { p_sha256 })`, Antwort `{ ok, id }` oder `{ ok, schon_erledigt, id }`. Zeile zeigt „übernommen“ oder die Fehlermeldung. Am Ende Toast „{n} übernommen, {m} Fehler“.
- Hilfetext: „Übernimmt nur Dateien aus der vorbereiteten Importliste. Der Hashwert erkennt doppelte Dateien. Für die Übernahme aus Stufe S7 den Ordner emu-cockpit\import-s7 wählen.“

**8. Spaltennamen, verbindlich**
- `v_dokumente`: id, bezug_typ, bezug_id, bezug_name, typ, titel, pfad, dateiname, mime, groesse, sha256, gueltig_von, gueltig_bis, aufbewahrungspflichtig, aufbewahrung_bis, loeschbar, quelle, geloescht, geloescht_grund, geloescht_von, geloescht_am, hochgeladen_von, hochgeladen_am.
- `v_vertraege`: id, bezug_typ, bezug_id, bezug_name, art, art_lesbar, partei, beginn, ende, kuendigungsfrist_tage, verlaengerung_monate, kuendigen_bis, tier, status, beendet_am, notiz, quelle, erstellt_von, erstellt_am, dokument_id, dokument_titel, dokument_pfad, frist_art, naechste_frist, tage_bis_frist, warnung.
- `vertraege` schreiben: beim Anlegen bezug_typ, bezug_id, art, partei, beginn, ende, kuendigungsfrist_tage, verlaengerung_monate, tier, dokument_id, notiz; beim Ändern dieselben ohne bezug_typ und bezug_id, dazu status.
- Bezugstypen der Ablage: creator, partner, kunde, team, firma.

**9. Abschluss**
`bunx tsgo --noEmit`, Tests und Build fehlerfrei. Melde geänderte Dateien und offene Punkte.
