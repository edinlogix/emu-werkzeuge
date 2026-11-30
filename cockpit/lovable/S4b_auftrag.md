# EMU Cockpit · S4b · Auftrag an Lovable

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf
Senden nach Abnahme von S4a. Komponentennamen vor dem Senden mit dem S4a-Stand abgleichen.

## Nachricht

Stufe S4b: Recruiting, Teil 2. Die Datenbank ist fertig, ändere nichts daran. Bauregeln aus dem Project Knowledge, Texte in `de.ts` und `bs.ts`. Baue auf S4a auf: `KandidatenKarte` und `src/lib/recruiting.ts` wiederverwenden, keine zweite Karte bauen.

**0. Vier Korrekturen an S4a aus der Browserprüfung**
- Rückgängig nach K ist heute nicht erreichbar: Nach K ist sofort die nächste Karte offen, und das offene Sheet sperrt Klicks außerhalb. Der Knopf im Toast reagiert deshalb nicht. Lösung: Nach K zeigt die nächste Karte oben eine Leiste „@{handle} kontaktiert · Rückgängig (U)“. Sie bleibt 2 Minuten oder bis zum nächsten K. Taste U und Klick rufen `rpc('f_kandidat_kontakt_zuruecknehmen', { p_handle })` für den zuletzt kontaktierten Handle, danach „Zurückgenommen“ und Listen neu laden. Den Toast mit Rückgängig behalten, er hilft nach dem Schließen der Karte. U in die Tastenübersicht aufnehmen.
- In `de.ts` steht beim Notizfeld der Karte „Bilješka“. Deutsch heißt es „Notiz“, Bosnisch bleibt „Bilješka“.
- Verlauf: Bei typ status mit ereignis „angelegt“ statt „– → neu“ den Text „angelegt als {status_neu}“ zeigen. Ist wer leer, „System“ zeigen.
- Vorlagen-Filter einheitlich groß schreiben: Entwurf, Freigegeben, Deaktiviert.

**1. R5 Bewerbungen** `/recruiting/bewerbungen`, Recruiter, Manager, Inhaber
- Liste aus `v_leads_liste`, neueste zuerst nach created_at. Chips je status (neu, kontaktiert, gespraech, eingeladen, gebunden, abgelehnt) mit Zahl aus `v_leads_kennzahlen`, dazu „Alle“ mit gesamt. Filter in der Adresse `?status=`.
- Eintrag: name, created_at, land und region, tiktok als Link, follower, erfahrung, zeit, ziele, geworben_von, email als mailto, telefon als tel, bearbeiter. Ist kandidat_handle gesetzt: Handle mit kandidat_status als StatusPill und kandidat_anzeigename, Klick öffnet die KandidatenKarte.
- Status-Knöpfe wie in EMU Connect: Neu, Kontaktiert, Gespräch, Eingeladen, Gebunden, Abgelehnt (bs: Novo, Kontaktiran, Razgovor, Pozvan, Vezan, Odbijen). Speichern über `rpc('f_lead_status', { p_lead_id, p_status })`. Der Bearbeiter wird in der Datenbank gesetzt.
- „In Pipeline übernehmen“: Handle-Feld, vorbelegt aus tiktok (Link oder @handle erlaubt). `rpc('f_lead_uebernehmen', { p_lead_id, p_handle })`, danach Toast „In Pipeline: @{handle}“ mit „Karte öffnen“. Ist kandidat_handle schon gesetzt, heißt der Knopf „Karte öffnen“.
- Ist tiktok leer: Knopf „Handle erfragen“ über `rpc('f_aufgabe_anlegen', { p_bezug_typ: 'lead', p_bezug_id: id, p_titel: 'Handle erfragen', p_faellig: heute in Europe/Vienna, p_art: 'handle_erfragen', p_zustaendig: null })`.
- Notizen zur Bewerbung: Liste aus `notizen` mit bezug_typ 'lead' und bezug_id id, neueste zuerst. Neue Notiz als insert mit typ 'notiz' und autor eigene E-Mail. Das alte Feld `notiz` der Bewerbung nur lesen.
- Unter der Liste: „Der Status der Bewerbung ist getrennt von der Pipeline-Stufe des Kandidaten. „Beigetreten“ setzt der Import.“
- Leer: „Noch keine Bewerbungen.“ Nur der Inhaber sieht zusätzlich: „Kommt nichts an, das Formular auf emu-live-agentur.at prüfen.“

**2. R7 Wiedervorlagen** als erster Block auf `/mein-tag` (nav.ts: stufe bleibt S5, die Seite bekommt jetzt diesen Block, darunter bleibt der Platzhalter für den Rest)
- Aus `v_aufgaben_offen` mit bezug_typ kandidat oder lead. Standard „Meine“ (zustaendig gleich eigene E-Mail), Umschalter „Alle“. Filter in der Adresse `?wer=alle`.
- Gruppen: Überfällig (rot, ueberfaellig wahr), Heute, Nächste 7 Tage, Später (eingeklappt). Kopf: „{n} überfällig · {m} heute“.
- Eintrag: Handle und Anzeigename (Klick öffnet die KandidatenKarte; bei bezug_typ lead Link auf die Bewerbung), titel, art lesbar (wiedervorlage „Wiedervorlage“, beitritt_pruefen „Beitritt prüfen“, handle_erfragen „Handle erfragen“, sonstiges „Sonstiges“), faellig_am, kandidat_status als StatusPill, zustaendig.
- Aktionen in der Zeile: „Erledigt“ über `rpc('f_aufgabe_erledigen', { p_id })`. „+1 Tag“ verschiebt auf den nächsten Werktag: Datum aus `rpc('f_werktage_plus', { p_von: faellig_am oder heute, das spätere, p_tage: 1 })`, dann `rpc('f_aufgabe_verschieben', { p_id, p_datum })`. „Verschieben“ mit Datumswahl, frühestens heute.
- Leer: „Keine offenen Wiedervorlagen.“
- Regel klein darunter: „Kontaktiert ohne Antwort bekommt keine Wiedervorlage. Eine Nachricht bis zur Antwort.“
- `bottomNav` in nav.ts: „Heute“ führt für Recruiter und Manager auf `/mein-tag` statt auf `/`. Die Lage-Seite kommt erst mit S6.

**3. R8 Ex-Mitglieder** `/recruiting/ex`, nur Inhaber
- Aus `v_ex_mitglieder_liste`. Filter Freigabe: „Ohne Freigabe“ (Standard, ex_freigabe_am null), „Freigegeben“, „Alle“. Filter Stufe: „Verfügbar“ (Standard, status einladbar) und „Alle Stufen“.
- Spalten: Auswahl, handle, anzeigename, status als StatusPill, dia_tag_max, geprueft_am, creator_status, ausgetreten_am, austritt_grund, cooling_off_bis (gelb „Cooling-off bis {datum}“, solange das Datum in der Zukunft liegt), schutz (rotes Badge, Zeile nicht auswählbar), Freigabe mit am, von und grund.
- Sammelaktion „Freigeben“ mit Pflichtfeld Begründung: `rpc('f_ex_freigeben', { p_handles, p_grund })`, Toast „{n} freigegeben“. Einzeln „Freigabe zurücknehmen“ mit Rückfrage: `rpc('f_ex_freigabe_zuruecknehmen', { p_handle })`.
- Regeltext: „Ex-Mitglieder nur nach Freigabe des Inhabers. Erst dann erscheinen sie in der Arbeitsliste unter „Ex-Mitglieder“, mit „Povratak“ vorgewählt. Schutzgründe wie Rechtsfall sperren die Freigabe.“

**4. R9 Recruiting-Maschine** `/recruiting/maschine`, nur Inhaber (nav.ts: stufe S4)
- Kalender der letzten 30 Tage aus `v_maschine_tage`, je Tag sweep_ok, sweep_abbruch, sweep_neu, waechter_ok, nachpruefung_ok, antworten, kontakte. Tag rot, wenn sweep_ok 0 ist. Wächter und Nachprüfung protokollieren erst ab 06.10.2026: davor „–“ statt 0, ab dann gelb, wenn waechter_ok oder nachpruefung_ok 0 ist.
- Läufe aus `v_maschine_laeufe`, neueste zuerst, Filter art und aufgabe: aufgabe, beginn, Dauer (ende minus beginn, ohne ende „–“), ergebnis als StatusPill (ok, abgebrochen, fehler), kennzahlen lesbar als Liste „Schlüssel: Wert“, hinweis.
- Hilfetext: „Die Läufe sind Claude-Aufgaben auf Edins Rechner und laufen nur bei offener Claude-Desktop-App. Hängt ein Lauf länger als 3 Stunden, die Claude-App neu starten. Das Cockpit liest nur.“ Dazu die festen Zeiten: Liga-Sweep 17:00, Nachhol-Sweep 21:00, DM-Wächter 09:00 und 20:00, Nachprüfung 23:00.

**5. R10 Trichter und Recruiting-Ziel** als Abschnitt auf `/recruiting` unter den drei Spalten, Inhaber und Manager
- Kohorten aus `v_recruiting_trichter` (kohorte = Monat des Kontakts), neueste zuerst: kontaktiert, geantwortet, eingeladen, beigetreten, abgelehnt und quote_geantwortet, quote_eingeladen, quote_beigetreten in Prozent. Ist zu_klein wahr: Quoten grau mit „zu klein“.
- Spalte neue_creator_export nur für den Inhaber (Manager sehen per RLS nur eigene Creator, die Zahl wäre falsch).
- Bewegung der letzten 24 Stunden aus `v_status_bewegung_kennzahlen`: neu_24h, kontaktiert_24h, geantwortet_24h, beigetreten_24h, premium_24h, verloren_24h, zurueck_24h.
- Nur Inhaber: Monatsziel aus `v_ziele_netzwerk` für den laufenden Monat mit kennzahl neue_creator: „{ist} von {wert} neue Creator laut Export ({fortschritt_pct} %), Stand {ist_stand}“. Getrennt daneben: „Pipeline-Erfolge der Kohorte {Monat}: {beigetreten}“.
- Hinweis: „Geantwortet zählt nur, was der DM-Wächter eindeutig zuordnen konnte oder das Team gesetzt hat. Kontakte ohne Anzeigenamen kann der Wächter nicht zuordnen.“
- Zusätzliche Kacheln oben auf `/recruiting`: „Bewerbungen neu {neu}“ aus `v_leads_kennzahlen` mit Link auf `/recruiting/bewerbungen?status=neu`, „Wiedervorlagen fällig {n}“ (überfällig plus heute, eigene) mit Link auf `/mein-tag`.

**6. Spaltennamen, verbindlich.** In S4a waren mehrere Namen geraten und falsch. Nur diese verwenden, bei Unklarheit nachfragen statt annehmen:
- `v_leads_liste`: id (uuid), created_at, quelle, name, email, telefon, land, region, tiktok, follower, erfahrung, zeit, ziele, geworben_von, status, notiz, updated_at, kandidat_handle, bearbeiter, kandidat_status, kandidat_anzeigename
- `v_leads_kennzahlen`: gesamt, neu, kontaktiert, gespraech, eingeladen, gebunden, abgelehnt
- `notizen`: id, bezug_typ, bezug_id, text, typ, autor, erstellt_am
- `v_aufgaben_offen`: id, bezug_typ, bezug_id, art, titel, faellig_am, zustaendig, quelle, erstellt_von, erstellt_am, anzeigename, kandidat_status, ueberfaellig
- `v_ex_mitglieder_liste`: handle, anzeigename, status, ablehnungsgrund, dia_tag_max, geprueft_am, ex_freigabe_am, ex_freigabe_von, ex_freigabe_grund, schutz, creator_status, ausgetreten_am, austritt_grund, cooling_off_bis
- `v_maschine_tage`: tag, sweep_ok, sweep_abbruch, sweep_neu, waechter_ok, nachpruefung_ok, antworten, kontakte
- `v_maschine_laeufe`: art (sweep oder aufgabe), aufgabe, beginn, ende, ergebnis, kennzahlen (jsonb), hinweis
- `v_recruiting_trichter`: kohorte, kontaktiert, geantwortet, eingeladen, beigetreten, abgelehnt, quote_geantwortet, quote_eingeladen, quote_beigetreten, zu_klein, neue_creator_export
- `v_status_bewegung_kennzahlen`: neu_24h, verloren_24h, zurueck_24h, premium_24h, kontaktiert_24h, geantwortet_24h, beigetreten_24h, frisch_frei_offen
- `v_ziele_netzwerk`: id, monat, ebene, markt, kennzahl, wert, quelle, eingang, notiz, creatorziele, summe_ziele, freigegeben, ist_periode, ist_stand, ist, fortschritt_pct
- Rückgaben: `f_lead_uebernehmen` liefert den Handle als Text, `f_aufgabe_anlegen` die neue id, `f_ex_freigeben` die Zahl der Freigaben. `f_lead_status`, `f_aufgabe_erledigen`, `f_aufgabe_verschieben` und `f_ex_freigabe_zuruecknehmen` liefern nichts.

**7. Abschluss**
`bunx tsgo --noEmit`, Tests und Build fehlerfrei. Melde geänderte Dateien und offene Punkte.
