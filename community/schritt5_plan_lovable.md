# Schritt 5: Akademija und Quiz rund um TikTok LIVE (Plan)

Plan-Karte von Lovable, 04.11.2026 09:44, Nachricht aimsg_01m6jvmdh1fc6tt79kqh3v1f3z. Unverändert übernommen.

Stand der Datenbank vom 04.11.2026: 5 Kurse, 18 Lektionen, 40 Fragen, 12 aktive Quizfragen. Bis zur Freigabe ändere ich nichts.

## 1. Onboarding statt Kurs pocetak

**Was:** Nach der ersten Anmeldung zeige ich 4 Bildschirme. Ihre Inhalte kommen 1:1 aus den vier pocetak-Lektionen: „Šta te ovdje čeka“, „Bodovi i Sezona“, „Mečevi preko berze“ und „Tvoji podaci“. Danach folgt eine kurze Wissensprüfung. Wer besteht, bekommt einmalig +100 Punkte und landet auf /start.

**Speicherung ohne neue Tabelle:**
- Neue Spalte `profiles.onboarding_am timestamptz` (null = offen). Mitglieder dürfen sie nicht selbst setzen.
- RPC `onboarding_stand()`: liefert die Bildschirme in der Sprache des Mitglieds (Inhalte aus den pocetak-Lektionen) und die Prüfungsfragen ohne Lösung.
- RPC `onboarding_abschliessen(p_antworten int[])`:
  - prüft die Antworten;
  - bei Erfolg setzt sie `onboarding_am` und vergibt 100 Punkte über `punkte_vergeben`, mit Quelle `onboarding` und Bezug `onboarding`, nur einmal;
  - bei Fehlern meldet sie die falschen Fragen zurück, ohne die richtige Lösung zu nennen.
- Der Check für `punkte.quelle` bekommt `onboarding` dazu, alle bisherigen Werte bleiben.

**Ablauf in der App:**
- Neue Seite `/dobrodosli`.
- Das Mitglieder-Tor schickt Mitglieder mit `onboarding_am = null` einmal dorthin.
- „Preskoči za sada“ erlaubt das Überspringen. Dann erscheint auf der Startseite die Karte „Dovrši uvod“ (+100), bis das Onboarding abgeschlossen ist.
- Diese Karte ersetzt „Počni ovdje“. „Nastavi učenje“ bleibt.

**Kurs pocetak:**
- Wird `aktiv = false` gesetzt, sonst bleibt alles gleich: Lektionen, Fragen und Pflicht-Kennzeichen.
- Er erscheint nicht mehr in der Akademija und zählt nicht mehr in der Pflichtkurs-Kachel. Diese zählt dann abgeschlossene Onboardings.

**Mitglieder, die pocetak schon abgeschlossen haben (heute nur der Admin):**
- Sie bekommen per Nachtrag `onboarding_am` gesetzt, ohne zusätzliche 100 Punkte.
- Ihre bisherigen Punkte (+30 je Lektion, +100 Kurs) und der Fortschritt bleiben.

## 2. Quizfragen

In der Datenbank heißt das Thema `aplikacija`, nicht `app`. Genau 2 der 12 Fragen haben es:
- „Kako u EMU Zajednici dolaziš do matcha?“
- „Za šta u Sezoni dobijaš najviše bodova?“

Diese 2 wandern in die Wissensprüfung des Onboardings. Die Zeilen bleiben unverändert und aktiv.
- `quiz_tagessatz` lässt Thema `aplikacija` künftig aus.
- Im Kviz dana bleiben 10 Fragen: 5 mal `regeln` und 5 mal `nagrade`. Das reicht weiter für drei Fragen pro Tag.

**Wissensprüfung, meine Annahme:** die 2 App-Fragen plus 2 bestehende Fragen aus den pocetak-Lektionen, je eine aus „Bodovi i Sezona“ und „Tvoji podaci“. Zusammen sind das 4 Fragen, bestanden ist sie mit 3 richtigen. Welche Fragen es sind, legt der Admin fest (siehe Abschnitt 6). Wenn du nur die 2 App-Fragen willst, sag es.

## 3. Nur TikTok-LIVE-Wissen

- nivo-bk, nivo-de, nivo-uk und sigurno-live bleiben unverändert aktiv.
- Neue Kursentwürfe zu den neun Themen lege ich als **inaktive** Kurse an: TikTok-Stufen und Diamanten, Matches gewinnen, LIVE-Aufbau, Zuschauer binden, Geschenke und Monetarisierung, Technik und Licht, Richtlinien und Sperren vermeiden, Umgang mit Hatern und Druck, Wachstum und Reichweite.
  - Jeder Entwurf bekommt eine Lektion mit der Gliederung: Ziel, Erklärung, Praxisaufgabe, Fallbeispiel. Überall steht `[INHALT VON EMU-MANAGER]`.
  - Dazu je eine szenariobasierte Platzhalterfrage, ebenfalls nur mit Platzhaltern. Der Titel erscheint dreisprachig.
  - Ich erfinde keine Zahlen, Regeln oder Zitate.
- Neue Kviz-dana-Fragen lege ich nur als inaktive Platzhalter an, je Thema eine.
- Markt bleibt die bestehende Spalte `markt`. Entwürfe liegen auf „alle“ und sind im Admin änderbar.

## 4. Lernpfade

**Datenmodell, sparsam:**
- Neue Tabelle `lernpfade`: `id`, `schluessel`, `titel jsonb`, `beschreibung jsonb`, `markt`, `reihenfolge`, `aktiv`.
- Neue Spalte `schulung_kurse.lernpfad_id`: ein Kurs gehört zu höchstens einem Pfad. Die Reihenfolge im Pfad ergibt sich aus der bestehenden Spalte `schulung_kurse.reihenfolge`.
- Eine Tabelle ist nötig, weil Titel und Beschreibung dreisprachig gepflegt werden. Eine reine Spalte am Kurs könnte das nicht.
- RLS: Mitglieder lesen nichts direkt. Lesen läuft über `schulung_uebersicht`, Schreiben nur über Admin-RPCs.

**Inhalt der Lektionen:** Praxisaufgaben und Fallbeispiele stehen als Markdown-Abschnitte im bestehenden Feld `schulung_lektionen.inhalt`, mit festen Überschriften. Videos laufen weiter über `video_url`. Es gibt keine neuen Spalten.

**Startdaten:** 9 Lernpfade, je Thema einer und alle inaktiv. Jeder bekommt den passenden Kursentwurf aus Abschnitt 3. Die bestehenden Kurse ordne ich keinem Pfad zu, das entscheidet der Admin.

**Mitgliederseite:** `/akademija` zeigt oben die Lernpfade mit Fortschritt (x von y Kursen). Darunter stehen die Kurse ohne Pfad wie bisher. Gesperrt wird nichts.

## 5. Abzeichen je Lernpfad

- Berechnet in `meine_saison` wie bisher, nichts wird gespeichert.
- Je aktivem Lernpfad gibt es ein Abzeichen `pfad:<schluessel>`, erreicht, wenn alle aktiven Kurse des Pfads abgeschlossen sind.
- Die Abzeichen hängen hinter den 9 bestehenden, mit dem Pfadtitel als Name. „Akademik“ bleibt unverändert.
- Neu ist die Benachrichtigung „Lernpfad abgeschlossen“, einmal je Pfad über `schluessel`.
- **Mein Vorschlag:** keine Extrapunkte. Bei Bedarf wäre das eine eigene Freigabe.

## 6. Admin `/admin/akademija`

- **Neuer Reiter „Putevi učenja“:** Pfade anlegen und bearbeiten (Titel, Beschreibung dreisprachig, Markt, Aktiv), sortieren und Kurse zuordnen.
- **Neuer Reiter „Uvod“:**
  - zeigt die Bildschirme aus pocetak (bearbeitbar in der bestehenden Lektionsansicht);
  - Prüfungsfragen auswählen;
  - Anteil abgeschlossener Onboardings je Markt.
- **Kurseditor:** Auswahlfeld „Put učenja“.
- **Kachel:** „Pflichtkurse abgeschlossen“ wird zu „Uvod završen“.

**Speicherort der Fragenauswahl, ohne Tabelle:** In `einstellungen.onboarding_fragen` steht die Liste der Fragen-IDs. Das ist ein Admin-Schlüssel und für Mitglieder unsichtbar.

## 7. Markdown

- **Tabellen:** GFM-Syntax mit Kopfzeile.
- **Bilder:** `![alt](https://…)`
  - nur https;
  - mit Pflicht-Alt-Text;
  - lazy geladen, ohne Referrer.
- **Sicherheit:** weiterhin eigener Parser ohne HTML. Spitze Klammern bleiben Text.
- **Vorschau:** Die Admin-Vorschau nutzt denselben Renderer.

## 8. Texte und Recht

- Alle neuen Texte stehen im Wörterbuch in bs, de und en, ohne Gedankenstriche.
- **Neue Texte:** Onboarding-Knöpfe, „Preskoči za sada“, Karte „Dovrši uvod“, Lernpfade, Admin-Reiter und die Fehlercodes `ONBOARDING_ERLEDIGT` und `FRAGEN_FEHLEN`.
- **Datenschutz:** Punkt 3, Zeile „Schulung“, bekommt den Zusatz „und dein Abschluss des Onboardings“. Den deutschen Text gibst du frei, den Stand passe ich an.

## 9. Tests

**Rechte-Check (rls-check.ts):**
- Mitglied setzt `onboarding_am` nicht selbst.
- Onboarding mit falschen Antworten bringt keine Punkte, mit richtigen +100. Ein zweiter Aufruf bringt keine weiteren Punkte und gibt `ONBOARDING_ERLEDIGT`.
- Die Prüfungsfragen kommen ohne Lösung.
- Inaktive Mitglieder bekommen `KEIN_RECHT`.
- Lernpfade:
  - Mitglieder sehen nur aktive Pfade ihres Markts oder für alle;
  - nur Admin schreibt; Manager und Creator bekommen `KEIN_RECHT`.
- Das Pfad-Abzeichen erscheint nach Abschluss aller Kurse.
- Der Tagessatz enthält keine Frage mit Thema `aplikacija`.
- Die Vorher/Nachher-Prüfung bestätigt, dass Kurse, Lektionen, Fragen und Quizfragen der Agentur gleich bleiben. Ausnahme: das Feld `aktiv` von pocetak.

**Vitest:**
- Markdown: Tabelle, Bild nur https, HTML bleibt Text.
- Abzeichenliste mit Pfaden.
- Weiterleitung zum Onboarding.

**Testablauf:**
- Push wird pausiert und danach wieder eingeschaltet.
- Testpfade und Testkurse liegen nur im Testmarkt und tragen das Testpräfix.
- Testkonten und Testdaten werden komplett entfernt.
- Alle bisherigen Checks (306) und Tests (110) bleiben grün.

**Löschkonzept:** `mitglied_loeschen` erfasst die neuen Daten bereits. Punkte und Profil werden gelöscht, eine neue Datenart für Mitglieder gibt es nicht.

## Technische Details

**Migration 0016:**
- Spalte `profiles.onboarding_am` anlegen und nicht in die Spalten aufnehmen, die Mitglieder ändern dürfen.
- Tabelle `lernpfade` mit revoke/grant und RLS anlegen.
- Spalte `schulung_kurse.lernpfad_id` anlegen.
- Check auf `punkte.quelle` erweitern.
- Neue RPCs: `onboarding_stand`, `onboarding_abschliessen`, `lernpfad_speichern`, `lernpfad_sortieren`.
- Erweitern: `schulung_uebersicht` (Pfade), `meine_saison` (Pfad-Abzeichen), `quiz_tagessatz` (ohne `aplikacija`), `schulung_kurs_speichern` (neuer Parameter `p_lernpfad_id`, Überladung ersetzt) und die Admin-Kachel.
- Nachtrag `onboarding_am` für Konten mit abgeschlossenem pocetak.
- `pocetak.aktiv = false`.

Die inaktiven Entwürfe (9 Pfade, 9 Kurse, 9 Lektionen, Fragen) spiele ich nach der Migration als Datenzeilen ein, nicht in der Migration.

## Offene Fragen (Annahmen, bitte bestätigen oder ändern)

1. Wissensprüfung: 2 App-Fragen plus 2 pocetak-Fragen, bestanden mit 3 von 4?
2. Onboarding überspringbar mit Erinnerungskarte?
3. Keine Extrapunkte für abgeschlossene Lernpfade?
4. Datenschutz-Zusatz in Punkt 3 wie oben?

## Grobe Schätzung in Lovable-Credits

- Datenbank: ca. 6 bis 8
- Oberfläche (Onboarding, Lernpfade, Admin-Reiter, Markdown): ca. 8 bis 11
- Tests: ca. 4 bis 5
- Gesamt: ca. 18 bis 24
