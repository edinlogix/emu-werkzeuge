# EMU Cockpit · S5a · Auftrag an Lovable

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf
Gesendet 05.10.2026 nach den Migrationen emu_cockpit_s5_*.

## Nachricht

Stufe S5a: Notizen, Aktivitäten, Aufgaben, Mein Tag und Suche. Die Datenbank ist fertig, ändere nichts daran. Bauregeln aus dem Project Knowledge, Texte in `de.ts` und `bs.ts`. Spaltennamen und Parameter stehen unten verbindlich, nichts raten, bei Unklarheit nachfragen.

**0. Gemeinsame Bausteine** `src/lib/vorgang.ts` und `src/components/vorgang/*`
- Bezugstypen: kandidat, lead, creator, partner, kunde, termin, team, aufgabe. Link je Typ: creator `/creator/$id`, kandidat `/recruiting/kandidaten?k={id}`, lead `/recruiting/bewerbungen?id={id}`, partner `/partner` (Akte folgt mit S5b), kunde `/kunden` (Akte folgt mit S5b), termin `/termine`, team `/team`, aufgabe `/aufgaben?id={id}`.
- `NotizDialog` (N1): Typ (frei „Notiz“, telefon „Telefonat“, treffen „Treffen“, intern „Intern“, warnung „Warnung“, briefing „Briefing“), Text bis 4.000 Zeichen mit Zähler, Strg+Enter speichert. Nur der Inhaber sieht den Schalter „Nur für den Inhaber“ (sichtbarkeit 'inhaber'). Insert in `notizen` mit bezug_typ, bezug_id, typ, text, sichtbarkeit, korrigiert_id. Autor und Zeit setzt der Server, nicht mitsenden. Scheitert das Speichern, bleibt der Text im Feld und die Meldung nennt den Grund.
- N3 Korrektur: An eigenen Notizen und für den Inhaber an allen Notizen „Korrigieren“. Öffnet den NotizDialog mit dem alten Text und korrigiert_id = id der alten Notiz. In Listen trägt die alte Notiz „korrigiert am {datum} von {wer}“ (aus details.korrigiert_am und details.korrigiert_von), die neue „Korrektur zu Notiz vom {datum}“.
- `AktivitaetDialog` (N2): Art (whatsapp „WhatsApp“, anruf „Anruf“, treffen „Treffen“, email „E-Mail“, live_besuch „LIVE-Besuch“, sonstiges „Sonstiges“), Richtung (ein „eingehend“, aus „ausgehend“), Ergebnis (Pflicht bei Anruf und Treffen), Dauer in Minuten, Absender-Konto optional, Wiedervorlage-Datum optional (frühestens heute), Notiz optional. `rpc('f_aktivitaet_erfassen', { p_bezug_typ, p_bezug_id, p_art, p_richtung, p_ergebnis, p_dauer_min, p_konto, p_wiedervorlage, p_notiz })`.
- `AufgabeDialog` (A1): Titel, Beschreibung, zuständig (Auswahl aus `rpc('f_team_liste')`, nur aktive, Standard ich; bei Bezug creator leer lassen, dann setzt die Datenbank den Manager), fällig (Standard `rpc('f_werktage_plus', { p_von: heute, p_tage: 2 })`, frühestens heute), Priorität a „hoch“, b „normal“, c „niedrig“, Standard b. `rpc('f_aufgabe_anlegen', { p_bezug_typ, p_bezug_id, p_titel, p_faellig, p_art: 'sonstiges', p_zustaendig, p_beschreibung, p_prio, p_bestaetigt: false })`. Fehler mit hint `zustaendig_ohne_zugriff`: Für den Inhaber Rückfrage „{Person} hat keinen Zugriff auf diesen Vorgang. Trotzdem zuweisen?“ und bei Ja erneut mit `p_bestaetigt: true`, für alle anderen nur die Meldung.
- `VerlaufListe` (N4) aus `v_verlauf` für bezug_typ und bezug_id, neueste oben, Filter je typ (notiz, aktivitaet, status, aufgabe, import, termin), 100 Einträge mit „Mehr laden“. Texte: notiz mit Typ-Badge und Schloss bei sichtbarkeit inhaber; aktivitaet mit Art, Richtung, Dauer, Konto, Ergebnis; status „{status_alt} → {status_neu}“, bei ereignis angelegt „angelegt als {status_neu}“; aufgabe „Aufgabe angelegt/erledigt/abgebrochen: {text}“; import beitritt, austritt, handle; termin mit Status und Link. Leeres wer zeigt „System“.
- `VorgangAktionen`: Knöpfe „Notiz (N)“, „Aktivität (A)“, „Aufgabe (T)“ und dieselben Tasten in jeder Akte, nur ohne Fokus in einem Feld und ohne offenen Dialog. In der Kandidatenkarte bleiben N und A wie bisher belegt; dort kommt nur „Aufgabe (T)“ dazu.

**1. Creator-Akte** `/creator/$id`
- Die Platzhalter-Reiter Notizen, Aktivitäten und Aufgaben werden echt: Notizen = VerlaufListe nur typ notiz mit „Notiz (N)“; Aktivitäten = nur typ aktivitaet mit „Aktivität (A)“; Aufgaben = offene aus `v_aufgaben_offen` und erledigte oder abgebrochene aus `aufgaben` für bezug creator, mit „Aufgabe (T)“ und denselben Zeilenaktionen wie Mein Tag.
- Reiter Verlauf: oben die VerlaufListe für bezug creator, darunter wie bisher Handles und Zuordnung.
- VorgangAktionen in den Kopf der Akte.

**2. Kandidatenkarte**
- „Aufgabe (T)“ ergänzen (Bezug kandidat). Unter dem Verlauf der Hinweis „Kein Verlauf vor dem 18.09.2026“, wenn der älteste Eintrag nach diesem Tag liegt.

**3. A2 Mein Tag** `/mein-tag` (nav.ts stufe S5, der Platzhaltertext entfällt)
- Aus `v_mein_tag`. Ersetzt den Wiedervorlagen-Block aus S4b, Wiedervorlagen sind normale Aufgaben darin.
- Gruppen: Überfällig (rot), Heute, Nächste 7 Tage, Später (eingeklappt). Sortierung: faellig_am, dann prio a vor b vor c. Kopf „{n} überfällig · {m} heute“.
- Standard „Meine“ (zustaendig gleich eigene E-Mail), Umschalter „Alle“; dann mit zustaendig_name je Zeile. Filter in der Adresse `?wer=alle`.
- Zeile: Icon je quelle (aufgabe, alarm, frist), titel, bezug_name als Link auf den Bezug, art lesbar, Prio-Badge, faellig_am.
- Aktionen bei quelle aufgabe: „Erledigt“ mit optionaler Notiz `rpc('f_aufgabe_erledigen', { p_id: Number(schluessel), p_notiz })` und 10 Sekunden Rückgängig über `rpc('f_aufgabe_wieder_oeffnen', { p_id })`; „+2 Werktage“ (Datum aus f_werktage_plus ab dem späteren von faellig_am und heute); „+1 Woche“ (sieben Tage ab dem späteren); „Notiz“ (NotizDialog am Bezug, ohne Bezug am bezug_typ 'aufgabe' mit der id). hint schon_erledigt zeigt die Meldung und lädt neu.
- quelle alarm: Text wie auf `/alarme` aus details, Link zur Creator-Akte, „Erledigt“ über `rpc('f_alarm_erledigen', { p_id: Number(schluessel) })`.
- quelle frist: „Einspruchsfrist {art} bis {details.einspruch_frist}“, Link auf `/verstoesse`.
- Leer: „Heute nichts offen.“

**4. Aufgabenliste** `/aufgaben` (A1, A4)
- Reiter Offen, Erledigt, Abgebrochen. Offen aus `v_aufgaben_offen`, die anderen aus `aufgaben` mit status 'erledigt' oder 'abgebrochen', neueste zuerst, 100 je Seite.
- Filter in der Adresse: wer (meine, alle), prio, bezug_typ, quelle (manuell, system, regel, migration „aus Übernahme“), Suche im Titel. `?id=` öffnet genau diese Aufgabe.
- Spalten: Titel mit Beschreibung darunter, Bezug (bezug_name als Link, bei Erledigten Typ und Link), zuständig (zustaendig_name, sonst E-Mail), fällig (rot wenn überfällig), Prio, Quelle, angelegt von und am.
- Aktionen wie Mein Tag, dazu „Abbrechen“ mit Pflicht-Grund `rpc('f_aufgabe_abbrechen', { p_id, p_grund })` und „Neue Aufgabe“ (AufgabeDialog, Bezug optional über die Suche aus Punkt 5).

**5. K6 Suche mit Strg K** (bestehende Palette erweitern)
- Ab 2 Zeichen `rpc('f_suche', { p_q, p_je_gruppe: 5 })`, 150 ms entprellt, für diese Gruppen kein Filtern im Browser. Gruppen in dieser Reihenfolge: Creator, Kandidaten, Bewerbungen, Partner, Kunden, danach wie bisher Seiten und Aktionen.
- Eintrag: titel, darunter untertitel klein. Enter öffnet den Link aus Punkt 0 (schluessel ist die id, bei kandidat der Handle).
- Gruppe „Zum ersten Treffer“: „Notiz zu {titel}“ und „Aufgabe zu {titel}“ öffnen die Dialoge direkt.
- Kein Treffer und Rolle admin, manager oder recruiter: „Als Kandidat anlegen: @{q}“ → `rpc('f_kandidat_anlegen', { p_handle: q, p_anzeigename: null, p_quelle: 'backstage_direkt', p_status: 'neu', p_naechster_schritt: null })`, dann die Kandidatenkarte öffnen.
- Bewerbungen-Seite: neuer Adressfilter `?id=` zeigt genau diese Bewerbung.

**6. Spaltennamen und Parameter, verbindlich**
- `v_verlauf`: bezug_typ, bezug_id, am, typ, ereignis, text, wer, details (jsonb). details je typ: notiz {id, sichtbarkeit, quelle, korrigiert_id, korrigiert_am, korrigiert_von, korrigiert_durch}; aktivitaet {id, richtung, dauer_min, konto, wiedervorlage_am, notiz_id}; status {status_alt, status_neu, grund_neu}; aufgabe {id, faellig_am, zustaendig, prio} oder {id} oder {id, grund}; import {} oder {quelle, gueltig_bis}; termin {notion_url, titel} oder {termin_id, notion_url}.
- `notizen` (insert): bezug_typ, bezug_id, typ, text, sichtbarkeit ('team' oder 'inhaber'), korrigiert_id.
- `v_mein_tag`: quelle, schluessel (Text), titel, art, prio, bezug_typ, bezug_id, bezug_name, faellig_am, zustaendig, zustaendig_name, ueberfaellig, details (jsonb).
- `v_aufgaben_offen`: id, bezug_typ, bezug_id, art, titel, faellig_am, zustaendig, quelle, erstellt_von, erstellt_am, anzeigename, kandidat_status, ueberfaellig, beschreibung, prio, regel_code, bezug_name, zustaendig_name.
- `aufgaben`: id, bezug_typ, bezug_id, art, titel, beschreibung, faellig_am, zustaendig, prio, quelle, regel_code, status, erstellt_von, erstellt_am, erledigt_am, erledigt_von, abgebrochen_am, abgebrochen_von, abbruch_grund.
- Aufgaben-art lesbar: wiedervorlage „Wiedervorlage“, beitritt_pruefen „Beitritt prüfen“, handle_erfragen „Handle erfragen“, ergebnis_erfassen „Ergebnis erfassen“, einstieg „Einstieg“, sonstiges „Aufgabe“.
- `rpc('f_team_liste')` liefert: email, anzeigename, rolle, rolle_im_team, backstage_gruppe, sprache, eintritt, austritt, aktiv, absender_konten (Text-Array), gruppen (Text-Array), creator_gesamt, creator_aktiv, login_vorhanden, letzte_anmeldung, einstieg_offen.
- `rpc('f_suche')` liefert: gruppe (creator, kandidat, bewerbung, partner, kunde), schluessel, titel, untertitel, rang.
- Rückgaben: f_aufgabe_anlegen die neue id, f_aktivitaet_erfassen die neue id, f_werktage_plus ein Datum, die übrigen nichts.
- Fehler-hints: titel, zustaendig, zustaendig_ohne_zugriff, schon_erledigt, abgebrochen, frist, grund, art, ergebnis, datum, korrektur. Ohne hint die Meldung der Datenbank zeigen.

**7. Abschluss**
`bunx tsgo --noEmit`, Tests und Build fehlerfrei. Melde geänderte Dateien und offene Punkte. Partner, Kunden, Personen, Beziehungen, Termine und Team folgen mit S5b.
