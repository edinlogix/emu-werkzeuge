# EMU Cockpit · S5b · Auftrag an Lovable

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf
Senden nach Abnahme von S5a. Komponentennamen vorher mit dem S5a-Stand abgleichen.

## Nachricht

Stufe S5b: Partner, Kunden, Personen, Beziehungen, Termine und Team. Die Datenbank ist fertig, ändere nichts daran. Bauregeln aus dem Project Knowledge, Texte in `de.ts` und `bs.ts`. Baue auf S5a auf: VerlaufListe, NotizDialog, AktivitaetDialog, AufgabeDialog und VorgangAktionen wiederverwenden. Spaltennamen stehen unten verbindlich, nichts raten.

**1. K1 Partner** `/partner` (Inhaber; Manager sehen per RLS nur TikTok-POCs)
- Liste aus `partner`: name, art (tiktok_poc „TikTok-POC“, dienstleister „Dienstleister“, sonstige „Sonstige“), markt, organisation, Hauptkontakt (aus `partner_personen` mit hauptkontakt und aktiv), nächster Termin (aus `termine`, beginn ab jetzt, frühester), aktiv. Filter art, markt, aktiv in der Adresse.
- Inhaber: „Partner anlegen“ und „Bearbeiten“ (name, art, markt, organisation, land, website, kanal, sprache), „Deaktivieren“ setzt aktiv false. Löschen gibt es nicht.
- Akte `/partner/$id` (neue Route, in nav.ts unter „versteckt“ in der Gruppe Kontakte): Kopf mit den Feldern, Website als Link, VorgangAktionen (N, A, T). Reiter: Personen, Termine, Notizen, Aufgaben, Beziehungen, Verlauf (VerlaufListe bezug partner), Dokumente als Platzhalter „folgt mit S7“.
- Hinweis in der Akte: „Interne Zahlen wie Anteile und Auszahlungen gehören nie in Partner-Notizen mit Sichtbarkeit Team.“

**2. K3 Personen** (Reiter in Partner- und Kunden-Akte)
- Tabelle aus `partner_personen` bzw. `kunden_personen`: name, rolle, markt (nur Partner), email als mailto, telefon als tel, kanal, sprache, Stern für hauptkontakt, aktiv.
- Inhaber: hinzufügen und bearbeiten im Dialog, deaktivieren. Hauptkontakt setzen: erst den bisherigen auf false, dann den neuen auf true (ein Hauptkontakt je Organisation).
- Fehler 23514: „Mindestens ein Kanal: E-Mail, Telefon oder Kanal.“ Fehler 23505: „Es gibt schon einen Hauptkontakt.“
- Gleiche E-Mail schon bei einer anderen Person (beide Tabellen prüfen): Rückfrage „Gleiche E-Mail bei {name}. Ist das eine Dublette?“ vor dem Speichern.

**3. K2 Kunden** `/kunden` (Inhaber und Buchhaltung lesen, Inhaber schreibt)
- Liste aus `kunden`: kundennummer, name, ort, land, uid, rechnung_email, einverstaendnis_erechnung_am, aktiv. Filter aktiv.
- Inhaber: „Kunde anlegen“ mit allen Feldern außer kundennummer (vergibt die Datenbank, K-0001 fortlaufend, nicht änderbar).
- Akte `/kunden/$id` (neue Route, versteckt in der Gruppe Kontakte): Stammdaten als Formular für den Inhaber, kundennummer nur lesen. Kasten „Für Rechnungen fehlt“ mit den leeren Pflichtfeldern name, strasse, plz, ort, land; dazu die Regeln „UID ist Pflicht bei Reverse Charge und bei Rechnungen über 10.000 € brutto an inländische Unternehmer.“ und „E-Mail-Versand nur mit Einverständnis zur elektronischen Rechnung.“ Reiter: Personen, Notizen, Aufgaben, Beziehungen, Verlauf, Belege und Offene Posten als Platzhalter „folgt mit S9“.
- Hinweis: „Änderungen am Stamm ändern keine ausgestellten Belege.“

**4. K4 Beziehungen** (Reiter in Creator-, Partner- und Kunden-Akte; in der Creator-Akte ersetzt er den Platzhalter)
- Aus `beziehungen` alle Zeilen mit (von_typ, von_id) oder (nach_typ, nach_id) gleich der Akte. In der Creator-Akte zusätzlich nur lesend „Herkunft: Kandidat @{kandidat_handle}“, wenn `v_creator_liste.kandidat_handle` gesetzt ist.
- Anzeige: Art (gleiche_organisation „Gleiche Organisation“, herkunft „Herkunft“, mehrfachkonto „Mehrfachkonto“, familie „Familie“, empfehlung „Empfehlung“), Gegenstück als Link, notiz, erstellt_von, erstellt_am. Bei Mehrfachkonto und Familie gelbes Badge „Risiko Bonusabzug“.
- Inhaber: „Beziehung hinzufügen“: Gegenstück über `rpc('f_suche')` (gruppe bewerbung als Typ lead), Art, Notiz. Insert mit von = diese Akte, nach = Gegenstück. Fehler 23514: „Eine Beziehung zu sich selbst geht nicht.“ Fehler 23505: „Diese Beziehung gibt es schon.“ Entfernen mit Rückfrage (delete, nur Inhaber).
- Regeltext: „Mehrfachkonto und Familie sind ein Risiko für Bonusabzug. Beim Onboarding nach allen Konten fragen.“

**5. K5 Termine** `/termine` (Inhaber) und Reiter Termine in der Partner-Akte
- Liste aus `termine`: beginn in Wiener Zeit, titel, Partner (Link), kanal, teilnehmer, status (geplant „geplant“, stattgefunden „stattgefunden“, ohne_ergebnis „ohne Ergebnis“, abgesagt „abgesagt“), Notion-Link, Zusammenfassung gekürzt. Reiter „Kommend“ (Standard) und „Vergangen“. Filter Partner und Status.
- „Termin anlegen“: Partner, titel (Standard „Jour fixe“), beginn, kanal, teilnehmer. „Serie anlegen“: Partner, erster Termin, Anzahl Wochen 1 bis 12, legt wöchentliche Termine an.
- Termin öffnen als Sheet über `?t={id}`: Felder bearbeiten, Notion-Link, Zusammenfassung, Status. Knopf „Ohne Ergebnis“ setzt status ohne_ergebnis und legt `rpc('f_aufgabe_anlegen', { p_bezug_typ: 'termin', p_bezug_id: id, p_titel: 'Ergebnis erfassen', p_faellig: nächster Werktag, p_art: 'ergebnis_erfassen' })` an. „Aufgabe daraus“ (AufgabeDialog mit bezug termin). Notizen und Verlauf des Termins (VerlaufListe bezug termin, Briefings erscheinen als Notiz-Typ briefing).
- Regeltext: „Das Briefing enthält nur Zahlen des Markts dieses POCs.“

**6. T1 bis T5 Team** `/team` (Inhaber)
- Reiter Team (T1): aus `rpc('f_team_liste')`: Name, E-Mail, Rolle als StatusPill, Rolle im Team, Backstage-Gruppe, Absender-Konten, Creator gesamt/aktiv, Sprache, Eintritt, Login (login_vorhanden: Haken mit letzte_anmeldung, sonst „Login fehlt“), Einstieg offen. Inaktive grau.
- „Zugang anlegen“ und „Bearbeiten“: E-Mail, Rolle (admin, manager, recruiter, buchhaltung), Anzeigename, Rolle im Team, Backstage-Gruppe, Sprache (de, bs, en), Eintritt → `rpc('f_team_zugang', { p_email, p_rolle, p_anzeigename, p_rolle_im_team, p_backstage_gruppe, p_sprache, p_eintritt })`. Ist login_vorhanden in der Antwort false: Hinweis „Zugang gespeichert. Den Login legst du im Supabase-Dashboard an: Authentication → Users → Add user → Create new user, mit genau dieser E-Mail und Auto Confirm. Das Passwort gibst du persönlich weiter.“
- „Austritt“ mit Datum und Rückfrage: `rpc('f_team_austritt', { p_email, p_datum })`. Nicht für die eigene Zeile.
- Reiter Zuständigkeiten (T2): je Person Gruppen, Absender-Konten, Creator gesamt/aktiv, Sprache. Darunter „Konten ohne Zuordnung“ aus `v_absender_heute` mit leerem nutzer. Hinweis: „Reservierung griechischer Kandidaten für einen GR-Manager bleibt bestehen, der Manager ist noch offen.“
- Reiter Auslastung (T3): `rpc('f_team_auslastung')`: Person, Creator gesamt/aktiv, offene Aufgaben, überfällige (rot), offene Wiedervorlagen, Kontakte heute. Leere Werte „–“. Klick auf eine Zahl öffnet `/aufgaben?zustaendig={email}` (diesen Filter in der Aufgabenliste ergänzen).
- Reiter Ergebnisse (T4): Monat wählen (letzte 12, Standard laufender), `rpc('f_team_ergebnisse', { p_monat: 'JJJJ-MM-01' })`: Person, kontaktiert, geantwortet, eingeladen, beigetreten, Antwortquote %, Creator aktiv/gesamt, Diamanten Monat und Vormonat mit Veränderung. Zeile „unbekannt“ grau mit „Altdaten ohne Bearbeiter“. Sortiert nach Name. Text: „Kein Ranking, kein Wettbewerb.“
- Reiter Einstieg (T5): für jede Person mit offenen Schritten die Liste aus `team_einstieg` nach reihenfolge mit Haken: `rpc('f_einstieg_schritt', { p_email, p_schritt, p_erledigt })`, dazu erledigt am und von. Schritte: zugang „Cockpit-Zugang und Rolle“, backstage „Backstage-Zugangspaket, im Nachrichten-Center Admin“, absender „Absender-Konto. TikTok empfiehlt eigene Affiliate-Konten, die das Hauptkonto vom Massen-Recruiting abschirmen.“, persona „Vorlagen-Persona und Sprache“, verguetung „Vergütung als Ausgabe erfassen, nur Inhaber“.
- Auf `/mein-tag` für alle außer dem Inhaber ein kleiner Block „Meine Ergebnisse diesen Monat“ aus `rpc('f_team_ergebnisse')` (eigene Zeile): kontaktiert, geantwortet, Antwortquote; für Manager zusätzlich Creator aktiv/gesamt und Diamanten gegen Vormonat.

**7. Spaltennamen und Parameter, verbindlich**
- `partner`: id, name, art, markt, organisation, land, website, kanal, sprache, aktiv, erfasst_von, erfasst_am.
- `partner_personen`: id, partner_id, name, rolle, markt, email, telefon, kanal, sprache, hauptkontakt, aktiv, erfasst_am.
- `kunden`: id, kundennummer, name, rechtsform, strasse, plz, ort, land, uid, rechnung_email, einverstaendnis_erechnung_am, zahlungsziel_tage (0 bis 120), steuerregel_code, sprache, waehrung, aktiv, erfasst_von, erfasst_am.
- `kunden_personen`: id, kunde_id, name, rolle, email, telefon, kanal, sprache, hauptkontakt, aktiv, erfasst_am.
- `beziehungen`: id, von_typ, von_id, nach_typ, nach_id, art, notiz, erstellt_von, erstellt_am. Typen creator, kandidat, lead, partner, kunde.
- `termine`: id, partner_id, titel, beginn, kanal, teilnehmer, notion_url, zusammenfassung, status, erstellt_von, erstellt_am.
- `team_einstieg`: email, schritt, reihenfolge, erledigt_am, erledigt_von.
- `rpc('f_team_auslastung')`: email, anzeigename, rolle, creator_gesamt, creator_aktiv, aufgaben_offen, aufgaben_ueberfaellig, wiedervorlagen_offen, kontakte_heute.
- `rpc('f_team_ergebnisse', { p_monat })`: email, anzeigename, kontaktiert, geantwortet, eingeladen, beigetreten, antwortquote, creator_betreut, creator_aktiv, diamanten, diamanten_vormonat.
- `rpc('f_team_zugang')` liefert { email, rolle, login_vorhanden }; hints email, rolle, anzeigename. `f_team_austritt` und `f_einstieg_schritt` liefern nichts.
- E-Mails in Personen klein schreiben, die Datenbank prüft das.

**8. Abschluss**
`bunx tsgo --noEmit`, Tests und Build fehlerfrei. Melde geänderte Dateien und offene Punkte.
