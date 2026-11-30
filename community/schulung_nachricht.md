Schulung „Akademija“: Kurse, Lektionen, Wissensprüfung

Ziel: Creator sollen in der App lernen, wie TikTok LIVE und die Agentur funktionieren, zum Beispiel wie sie ihre Stufe im Monat halten oder aufsteigen. Die App bekommt dafür einen Bereich mit Kursen und Lektionen. Die Inhalte pflegt die Agentur selbst, deshalb bitte nur den Rahmen bauen und keine Lerninhalte erfinden. Wie bisher alles in bs, de und en, bs ist Standard, keine Gedankenstriche in Texten, Gestaltung wie bisher, Knöpfe mindestens 44 px. Bitte sparsam bauen.

A DATENBANK

A1 Tabellen
- schulung_kurse: id uuid, schluessel text eindeutig, titel jsonb mit bs/de/en, beschreibung jsonb, markt text null oder bk/de/uk, null heißt für alle Märkte, pflicht boolean Standard false, reihenfolge int, aktiv boolean Standard false, erstellt_am.
- schulung_lektionen: id uuid, kurs_id, reihenfolge int, titel jsonb, inhalt jsonb mit Markdown je Sprache, video_url text null, dauer_min int, aktiv boolean Standard false.
- schulung_fragen: id uuid, lektion_id, reihenfolge int, frage jsonb, antworten jsonb mit Liste je Sprache wie bei quiz_fragen, richtig int, erklaerung jsonb.
- schulung_fortschritt: user_id, lektion_id, abgeschlossen_am, versuche int, Primärschlüssel user_id und lektion_id.
- video_url nur https und nur von loom.com, youtube.com, youtu.be oder vimeo.com. Prüfung als Check in der Datenbank.

A2 Rechte
- Mitglieder lesen nur aktive Kurse und Lektionen ihres Markts und der Kurse mit markt null.
- Die Spalte richtig darf vor dem Absenden nie beim Mitglied ankommen, genau wie beim Quiz. Fragen also nur über RPC oder eine Sicht ohne richtig.
- Niemand außer den RPCs schreibt in schulung_fortschritt oder punkte.
- Kurse, Lektionen und Fragen bearbeiten nur Admins.

A3 RPCs
- schulung_uebersicht(): für den Aufrufer alle sichtbaren Kurse mit Lektionen, Dauer, erledigt ja oder nein und Fortschritt je Kurs.
- schulung_lektion(p_lektion_id): Lektion mit Inhalt in allen Sprachen und den Fragen ohne richtig.
- schulung_pruefen(p_lektion_id, p_antworten int[]): wertet alle Fragen der Lektion aus und liefert je Frage richtig ja oder nein und die Erklärung. Sind alle richtig, Eintrag in schulung_fortschritt und +30 Punkte über punkte_vergeben, quelle schulung, bezug schulung:<lektion_id>. Ist damit der ganze Kurs erledigt, zusätzlich +100, quelle schulung_kurs, bezug schulung_kurs:<kurs_id>. Wiederholen ist erlaubt, Punkte gibt es je Lektion und Kurs nur einmal. Bei Fehlern versuche um 1 erhöhen. Eine Lektion ohne Fragen gilt mit dem Knopf „Završeno“ als erledigt, ebenfalls über diese RPC mit leerer Liste.
- Den Check auf punkte.quelle um schulung und schulung_kurs erweitern und alle bestehenden Werte behalten.
- Admin-RPCs zum Speichern und Sortieren von Kursen, Lektionen und Fragen im Stil von quiz_frage_speichern.
- schulung_stand_mitglieder(): für Admins alle Mitglieder, für Manager nur der eigene Markt, je Mitglied erledigte Lektionen, erledigte Kurse und ob der Pflichtkurs fertig ist.

B OBERFLÄCHE

B1 Mitglieder
- Neuer Menüpunkt „Akademija“, de „Schulung“, en „Academy“. Wenn die untere Leiste voll ist, unter „Više“ und zusätzlich als Karte auf der Startseite.
- /akademija: Kurse als Karten mit Titel, Beschreibung, Anzahl Lektionen, Minuten und Fortschrittsbalken. Erledigte Kurse mit Haken.
- /akademija/:kurs: Lektionen der Reihe nach mit Haken für erledigte. Freie Reihenfolge, die nächste offene ist hervorgehoben.
- /akademija/lekcija/:id: Titel, Dauer, Video falls vorhanden als eingebetteter Player, nur von den erlaubten Seiten und erst beim Antippen geladen, danach der Text aus Markdown in der Sprache des Mitglieds, fehlt sie, bs. Darunter „Provjeri znanje“ mit den Fragen, Absenden, Ergebnis je Frage mit Erklärung, bei Erfolg kurze Einblendung „+30“ wie beim Quiz, bei prefers-reduced-motion ohne Bewegung. Knopf zur nächsten Lektion.
- Startseite: Solange ein Pflichtkurs offen ist, oben eine Karte „Počni ovdje“ mit Fortschritt. Sonst eine kleine Karte „Nastavi učenje“, wenn ein Kurs angefangen, aber nicht fertig ist. Nichts wird gesperrt.
- Neues Abzeichen „Akademik“, wenn alle aktiven Kurse des eigenen Markts erledigt sind, berechnet wie die bestehenden Abzeichen.
- „So bekommst du Punkte“ um „Lektion +30“ und „Kurs abgeschlossen +100“ ergänzen.

B2 Admin
- /admin/akademija: Kurse anlegen, bearbeiten, sortieren, aktiv schalten, Markt und Pflicht setzen. Je Kurs die Lektionen mit Markdown-Feld je Sprache und Vorschau, Video-Adresse, Dauer, Reihenfolge, aktiv. Je Lektion die Fragen im Aufbau wie /admin/quiz.
- Reiter „Napredak“: Tabelle aus schulung_stand_mitglieder mit Filter Markt und „Pflichtkurs offen“.
- Admin-Kachel „Akademija“ mit Zahl der Mitglieder, die den Pflichtkurs fertig haben.

C DATENSCHUTZTEXT
Auf /datenschutz in Punkt 3 eine Zeile ergänzen, deutsche Fassung, bs und en entsprechend übersetzen: „Schulung: welche Lektionen und Kurse du abgeschlossen hast, wann, und wie viele Versuche die Wissensprüfung gebraucht hat. Die Agentur sieht diesen Fortschritt, um dich gezielt zu unterstützen.“ Den Stand der Seite auf das heutige Datum setzen.

D TESTS
- Rechte-Check erweitern: Mitglied liest richtig nicht, schreibt nicht in schulung_fortschritt oder punkte, sieht keine inaktiven Kurse und keine Kurse fremder Märkte, bearbeitet keine Inhalte. Manager sieht Fortschritt nur im eigenen Markt.
- Ablauf-Test mit Testkonten: Lektion falsch beantworten, dann richtig, Punkte nur einmal, Kurs fertig +100, Abzeichen, Pflichtkarte verschwindet. Danach Testkonten und Testkurse vollständig entfernen, keine Benachrichtigungen an echte Admins, Push während des Tests pausiert wie zuletzt.
- Am Ende sollen die Tabellen leer sein. Die Inhalte trägt die Agentur danach selbst ein.

Bitte die roadmap.md um die Akademija ergänzen. Die Migration wartet wie immer auf Edins Freigabe. Danach alles in einem Durchgang bauen und am Ende kurz auflisten, was gebaut wurde und was offen ist.
