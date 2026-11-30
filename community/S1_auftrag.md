# EMU Zajednica, Stufe 1: Zugang, Feed, Kampagnen, Match-Börse, Rangliste, Profil, Admin, Push

Arbeitsname. Lovable-Projekt neu anlegen, eigenes Lovable-Cloud-Backend. Nicht das Supabase-Projekt des EMU-Cockpits. Eine Stufe, ein Release, kein Zeitdruck durch Termine. Bauen in Teilen, weil Lovable so sauberer arbeitet: Teil A Backend komplett, Teil B Zugang + Feed + Kampagnen + Profil + Admin, Teil C Match-Börse + Rangliste. Test mit der Top-20 erst, wenn alles steht.

## Projektwissen für Lovable, fest

- Zielgruppe: TikTok-LIVE-Creator der EMU Live Agentur, Kufstein. Handy zuerst, PWA installierbar, Desktop funktioniert auch.
- Sprachen: bs als Standard, de, en. Alle Texte über i18n, keine festen Strings.
- Design: dunkel #0B0B12, Brand-Pink #FE2C55 nur für Hauptaktionen und Logo, Cyan #25F4EE für Daten und Hervorhebungen, nie Pink als Statusfarbe. Schrift Archivo für Titel, Inter für Text. Logos liegen in public/brand: emu-logo.png nur auf dunkel, emu-badge.png überall. Knöpfe mindestens 44 px, Fokusring sichtbar.
- Datenbank: Alle Rechte über RLS mit einer Funktion has_role(user_id, rolle). Clients schreiben nie direkt in Tabellen mit Rechtefolgen, dafür RPCs mit Prüfung.
- Nie nach TikTok-Passwörtern fragen, nie TikTok-Login einbauen. Handle ist nur Text.
- Das Wort „Tikleap“ darf nirgends erscheinen.
- Fehlertexte zeigen die Ursache, nie rohe Codes.
- Seiten Impressum, Datenschutz, Nutzungsregeln als Platzhalter anlegen, Inhalt kommt von Edin.

## Rollen

- creator: Netzwerkmitglied, sieht Feed, Kampagnen, Profile, eigene Daten.
- manager: dazu Beiträge und Kampagnen anlegen, Mitglieder seines Markts freischalten, Kommentare löschen.
- admin: alles, dazu Einladungscodes, Rollen, Einstellungen.
- Erster Admin über Einstellung admin_bootstrap_emails: Wer sich mit einer dieser E-Mails registriert, wird automatisch admin.

## Zugang

1. Einladungscode: Ein Creator bekommt von Manager oder Admin einen Code, 8 Zeichen, gebunden an Handle und Markt, 30 Tage gültig.
2. Registrierung: Code eingeben, E-Mail und Passwort wählen, optional Google-Anmeldung. Der Code legt Handle, Markt und Rolle creator fest.
3. Ohne gültigen Code keine Registrierung. Ohne Freischaltung sieht man nur die Wartemeldung.
4. Zugang entziehen: Admin oder Manager setzt profile.aktiv auf false, danach kein Zugriff mehr auf Inhalte.

## Datenmodell

### profiles
- user_id uuid PK, verweist auf auth.users
- handle text unique, klein geschrieben, ohne @
- anzeigename text
- markt text, Werte bk, de, uk
- sprache text, Werte bs, de, en, Standard bs
- rolle text, Werte creator, manager, admin
- liga_stufe text, null erlaubt
- streamplan text, null erlaubt, freier Text wie „Mo bis Fr 20 bis 23 Uhr“
- zahlen_freigabe boolean, Standard false
- aktiv boolean, Standard true
- angelegt_am timestamptz

### einladungscodes
- code text PK
- handle text
- markt text
- erstellt_von uuid
- erstellt_am timestamptz
- gueltig_bis timestamptz
- eingeloest_von uuid, null
- eingeloest_am timestamptz, null

### beitraege
- id uuid PK
- art text, Werte ankuendigung, update, live_fest
- titel text
- text text, einfache Formatierung mit Absätzen und Links
- bild_url text, null
- markt text, null bedeutet alle Märkte
- angepinnt boolean, Standard false
- autor uuid
- erstellt_am timestamptz
- veroeffentlicht_am timestamptz, null bedeutet Entwurf

### kampagnen
- id uuid PK
- titel text
- beschreibung text
- beginn date
- ende date
- ziel_text text, zum Beispiel „700k Diamanten in einem Stream“
- preis_text text, zum Beispiel „Trophäe + Feature im LIVE“
- markt text, null bedeutet alle
- status text, Werte entwurf, aktiv, beendet
- erstellt_von uuid
- erstellt_am timestamptz

### kampagnen_teilnahmen
- kampagne_id uuid
- user_id uuid
- angemeldet_am timestamptz
- ergebnis_text text, null, trägt der Manager nach
- PK kampagne_id + user_id

### kommentare
- id uuid PK
- ziel_art text, Werte beitrag, kampagne
- ziel_id uuid
- user_id uuid
- text text, höchstens 1000 Zeichen
- erstellt_am timestamptz
- geloescht_am timestamptz, null; gelöschte Kommentare zeigen „Kommentar entfernt“

### benachrichtigungen
- id uuid PK
- user_id uuid
- art text, Werte beitrag, kampagne, kommentar, system
- text text
- link text
- erstellt_am timestamptz
- gelesen_am timestamptz, null

### push_abos
- user_id uuid
- endpoint text
- schluessel jsonb
- erstellt_am timestamptz
- PK user_id + endpoint

### match_wuensche
- id uuid PK
- user_id uuid, wer den Wunsch stellt
- runden integer, 1 bis 5
- volumen_je_runde integer, Diamanten, zum Beispiel 200000
- termin_wunsch timestamptz, null bedeutet flexibel
- sprache text, Werte bs, de, en, egal
- hinweis text, null, höchstens 500 Zeichen
- extern_angefragt boolean, Standard false, bedeutet „Gegner über TikTok suchen“
- status text, Werte offen, angenommen, zurueckgezogen, abgelaufen
- erstellt_am timestamptz
- gueltig_bis timestamptz, Standard erstellt_am + 14 Tage

### matches
- id uuid PK
- wunsch_id uuid, null bei direkt angelegtem Match durch Manager
- creator_a uuid
- creator_b uuid
- termin timestamptz
- runden integer
- status text, Werte vorgeschlagen, bestaetigt, gespielt, abgesagt
- freigegeben_von uuid, null; Manager oder Admin
- freigegeben_am timestamptz, null
- punkte_a bigint, null
- punkte_b bigint, null
- sieger uuid, null
- notiz text, null
- erstellt_am timestamptz

### rangliste_wochen
- woche date, Montag der Woche
- user_id uuid
- platz integer
- diamanten bigint, null
- quelle text, Werte manuell, import
- PK woche + user_id

### einstellungen
- schluessel text PK
- wert jsonb
- Einträge: admin_bootstrap_emails, app_name, standard_sprache, match_max_runden, wunsch_gueltig_tage

## Rechte, RLS

- profiles: Mitglieder mit aktiv = true sehen handle, anzeigename, markt, liga_stufe, streamplan aller aktiven Mitglieder. Eigene Zeile voll. manager und admin sehen alles und dürfen aktiv und liga_stufe ändern, admin dazu rolle.
- einladungscodes: nur manager und admin lesen und anlegen, manager nur für seinen Markt. Einlösen über RPC code_einloesen(code), die auch das Profil anlegt.
- beitraege: aktive Mitglieder lesen veröffentlichte Beiträge ihres Markts und Beiträge ohne Markt. manager und admin schreiben.
- kampagnen: wie beitraege. Teilnahme über RPC kampagne_teilnehmen(kampagne_id) und kampagne_verlassen(kampagne_id), nur bei status aktiv und vor ende.
- kommentare: aktive Mitglieder lesen und schreiben zu Zielen, die sie sehen dürfen. Ändern nie. Löschen nur über RPC kommentar_entfernen(id) für Autor, manager und admin.
- benachrichtigungen: nur eigene Zeilen. Anlegen über Trigger, siehe unten.
- push_abos: nur eigene Zeilen.
- match_wuensche: aktive Mitglieder lesen alle offenen Wünsche. Anlegen und Zurückziehen nur eigene über RPC wunsch_anlegen und wunsch_zurueckziehen. Annehmen über RPC wunsch_annehmen(wunsch_id, termin): legt ein Match mit status vorgeschlagen an und setzt den Wunsch auf angenommen. Eigenen Wunsch annehmen ist gesperrt.
- matches: Beteiligte, manager und admin lesen. Bestätigen über RPC match_freigeben(id) nur manager und admin. Ergebnis über RPC match_ergebnis(id, punkte_a, punkte_b) für Beteiligte, manager und admin, nur bei status bestaetigt; der Server setzt sieger und status gespielt. Absagen über RPC match_absagen(id, grund) für Beteiligte, manager und admin.
- rangliste_wochen: aktive Mitglieder lesen woche, user_id, platz aller Zeilen. diamanten nur für die eigene Zeile oder wenn das Profil des Mitglieds zahlen_freigabe = true hat, umgesetzt als View rangliste_sicht. Schreiben nur admin über RPC rangliste_eintragen(woche, zeilen jsonb) oder CSV-Upload.

## Automatik

- Trigger auf beitraege: Wird veroeffentlicht_am gesetzt, legt ein Trigger je aktivem Mitglied des Markts eine Benachrichtigung an. Push geht über eine Edge Function push_senden an alle push_abos dieser Mitglieder.
- Trigger auf kampagnen: Wechsel auf status aktiv löst dasselbe aus.
- Kommentar auf einen Beitrag benachrichtigt den Autor des Beitrags. Kommentar in einer Kampagne benachrichtigt den Ersteller.
- Wunsch angenommen benachrichtigt den Wunschsteller und alle Manager des Markts. Match freigegeben benachrichtigt beide Creator. Ergebnis eingetragen benachrichtigt den anderen Creator und den freigebenden Manager. 24 Stunden vor einem bestätigten Match Erinnerung an beide, über pg_cron stündlich.
- Wünsche über gueltig_bis setzt pg_cron täglich auf abgelaufen.
- Web Push mit VAPID-Schlüsseln als Secrets. iPhone braucht die installierte PWA, das steht als Hinweis auf der Profilseite.

## Seiten

### Öffentlich
- /login: E-Mail + Passwort, Google, Link zu /registrieren und /passwort-vergessen.
- /registrieren: Code, E-Mail, Passwort, Sprache. Nach Erfolg Hinweis „Willkommen“ und direkt in den Feed.
- /impressum, /datenschutz, /regeln: Platzhalter.

### Mitglieder, Handy-Leiste unten mit 5 Punkten: Start, Kampagnen, Matches, Rangliste, Mehr. Profil, Mitglieder und Benachrichtigungen unter Mehr, Benachrichtigungen zusätzlich als Glocke oben.
- / Start: Feed. Angepinnte oben. Karte je Beitrag mit Art-Kennzeichen, Titel, erste Zeilen, Datum, Kommentarzahl. Öffnen zeigt Volltext und Kommentare.
- /kampagnen: Reiter Aktiv und Beendet. Karte mit Zeitraum, Ziel, Preis, Teilnehmerzahl, Knopf „Ich mache mit“ oder „Angemeldet“. Detail mit Beschreibung, Teilnehmerliste mit Handles, Kommentare.
- /profil: eigenes Profil bearbeiten: Anzeigename, Sprache, Streamplan, Zahlen-Freigabe mit Erklärung, Push einschalten, Abmelden.
- /mitglieder: Liste aller aktiven Mitglieder nach Markt, Suche nach Handle, Karte mit Handle, Anzeigename, Liga, Streamplan. Dient dem Partner-Finden.
- /benachrichtigungen: Liste, Antippen öffnet das Ziel und setzt gelesen.
- /matches: Reiter Börse, Meine, Kalender. Börse: offene Wünsche als Karten mit Handle, Liga, Runden, Volumen je Runde, Termin, Sprache, Knopf „Annehmen“ mit Terminwahl; Filter Markt, Volumen, Sprache. Knopf „Wunsch stellen“ öffnet ein Formular mit Runden, Volumen, Termin, Sprache, Hinweis und Schalter „Gegner auch über TikTok suchen“. Meine: eigene Wünsche und Matches mit Status, Ergebnis eintragen, Absagen. Kalender: bestätigte Matches aller Mitglieder nach Datum, eigene hervorgehoben.
- /matches/:id: Detail mit beiden Creatorn, Termin, Runden, Status, Freigabe-Hinweis, Ergebnis, Notiz.
- /rangliste: Reiter Diese Woche, Letzte Woche, Monat. Liste mit Platz, Handle, Anzeigename, Liga; Diamanten nur bei eigener Zeile oder Freigabe, sonst ein Schloss-Symbol mit Erklärung. Eigene Zeile oben fixiert. Hinweis „Zahlen eintragen schaltet ein Admin frei“, solange keine Daten da sind.

### Manager und Admin, unter „Mehr“
- /admin/beitraege: Liste, Neu, Bearbeiten, Veröffentlichen, Anpinnen, Markt wählen.
- /admin/kampagnen: Liste, Neu, Status setzen, Teilnehmer mit Ergebnis-Feld.
- /admin/mitglieder: Liste mit Filter Markt, Freischalten, Sperren, Liga setzen; admin dazu Rolle.
- /admin/codes: Codes anlegen, einzeln oder als Liste von Handles je Markt, Status eingelöst oder offen, Code kopieren, Teilen-Knopf mit vorformuliertem Text auf bs.
- /admin/matches: vorgeschlagene Matches freigeben oder ablehnen, Match direkt anlegen mit zwei Handles und Termin, Ergebnis korrigieren.
- /admin/extern: Liste aller Wünsche mit extern_angefragt = true, Export als Text zum Kopieren mit Handle, Runden, Volumen, Termin, für die Weitergabe an den TikTok-POC. Knopf „als weitergegeben markieren“.
- /admin/rangliste: Woche wählen, Zeilen eingeben oder CSV mit Spalten handle, platz, diamanten hochladen, Vorschau, Speichern.
- /admin/einstellungen: nur admin.

## Abnahme Stufe 1

1. Registrierung mit Code läuft in unter 60 Sekunden auf dem Handy durch.
2. Ein ungültiger, abgelaufener oder schon eingelöster Code wird mit klarem Text abgelehnt.
3. Gesperrtes Mitglied sieht nach dem Login nur die Wartemeldung, keine Inhalte, auch nicht über direkte Adressen.
4. Beitrag veröffentlichen erzeugt Benachrichtigungen und Push bei allen aktiven Mitgliedern des Markts, nicht bei anderen Märkten.
5. Creator können keine Beiträge und Kampagnen anlegen, auch nicht über direkte RPC-Aufrufe.
6. Manager eines Markts sieht keine Codes und keine Mitglieder-Verwaltung anderer Märkte.
7. Sprachumschaltung bs, de, en wirkt sofort auf allen Seiten.
8. 375 px Breite ohne seitliches Scrollen, Knöpfe 44 px, Fokus per Tastatur sichtbar.
9. Lighthouse: PWA installierbar, Startseite unter 3 Sekunden im Mobilnetz.
10. Wunsch stellen, von einem zweiten Konto annehmen, Manager gibt frei, Ergebnis eintragen: alle vier Schritte erzeugen die richtigen Benachrichtigungen, der Sieger wird vom Server bestimmt.
11. Eigenen Wunsch annehmen ist gesperrt. Ergebnis vor Freigabe ist gesperrt. Beides mit klarem Text.
12. Rangliste zeigt fremde Diamanten nur bei Freigabe, geprüft mit zwei Konten, einmal mit und einmal ohne zahlen_freigabe, auch über direkte Tabellenabfragen.
13. CSV-Upload mit unbekanntem Handle wird in der Vorschau markiert und nicht gespeichert.

## Stufe 2, später

Datenbrücke: Montags-Import im EMU-Cockpit füllt rangliste_wochen über eine Edge Function mit eigenem Schlüssel. Austritt im Cockpit setzt aktiv = false. Externe Matches mit anderen Agenturen über den TikTok-POC. Danach DE und UK freischalten.
