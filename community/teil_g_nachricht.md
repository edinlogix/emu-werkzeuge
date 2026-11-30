Teil G: Wochen-Bingo, Erinnerungen, Monatsarchiv, Kontolöschung, Datenschutztext

Zählung: Die Akademija läuft in der roadmap.md und in der Migration 0011 als Teil F. Dieser Auftrag ist deshalb Teil G. Bitte in der roadmap.md so führen.

Ziel: Teil E hat das tägliche Spiel gebracht, Teil F die Akademija. Teil G gibt der Woche und dem Monat einen Rahmen und schließt zwei Pflichtpunkte ab: Erinnerungen per Push und die Kontolöschung für Admins. Wie bisher alles in bs, de und en, bs ist Standard, keine Gedankenstriche in Texten, Gestaltung wie bisher, Knöpfe mindestens 44 px. Bitte sparsam bauen: keine neuen Tabellen, wo eine Sicht oder Berechnung reicht.

Wichtig vorab: schulung_kurse, schulung_lektionen und schulung_fragen enthalten echte Inhalte der Agentur, siehe Projektwissen. Nichts davon löschen, ändern, sortieren oder deaktivieren, auch nicht in Tests.

A WOCHEN-BINGO

A1 Grundidee
- Jede Woche von Montag bis Sonntag, Zeitzone Europe/Vienna, bekommt jedes aktive Mitglied eine Bingo-Karte mit 9 Feldern in 3 mal 3.
- Die Felder kommen aus einem festen Katalog. Die Auswahl ist je Mitglied und Woche fest, zum Beispiel order by md5(woche || user_id || feld_schluessel), damit Nachbarn nicht dieselbe Karte haben.
- Felder werden nie von Hand abgehakt. Jedes Feld prüft sich selbst aus vorhandenen Daten der laufenden Woche. So kann niemand schummeln.
- Punkte: jede volle Reihe, Spalte oder Diagonale +50, bezug bingo:<woche>:<linie>, zum Beispiel bingo:2026-11-02:r1 oder bingo:2026-11-02:d2. Die volle Karte zusätzlich +150, bezug bingo:<woche>:voll. Höchstens 8 Linien plus voll, also höchstens 550 Punkte je Woche. Quelle in punkte: bingo.
- Der Check auf punkte.quelle enthält derzeit quiz, quiz_bonus, tipp, match, match_sieg, kampagne, live_tag, admin, schulung, schulung_kurs. Bitte um bingo erweitern und alle bestehenden Werte behalten.

A2 Katalog der Felder, Schlüssel, Bedingung in der Woche, Anzeigetext bs
- live_3: 3 gültige LIVE-Tage, „3 važeća LIVE dana“
- live_5: 5 gültige LIVE-Tage, „5 važećih LIVE dana“
- minuten_300: Summe live_minuten mindestens 300, „300 LIVE minuta“
- minuten_600: Summe live_minuten mindestens 600, „600 LIVE minuta“
- quiz_3: an 3 Tagen Quiz gespielt, „Kviz 3 dana“
- quiz_bonus: einmal alle drei Fragen richtig, „Kviz 3 od 3“
- tipp_1: einen Tipp abgegeben, „Jedan tip“
- tipp_richtig: ein Tipp war richtig, „Pogođen tip“
- match_1: ein Match gespielt, „Odigran meč“
- sieg_1: ein Match gewonnen, „Pobjeda u meču“
- fans_10: Summe neue_fans mindestens 10, „10 novih fanova“
- kommentar_1: einen Kommentar geschrieben, „Jedan komentar“
- kampagne_1: an einer Kampagne teilgenommen oder eine erfüllt bekommen, „Kampanja“
- serie_5: Tagesserie aus meine_saison mindestens 5, „Serija 5 dana“
Die Texte für de und en bitte passend übersetzen. Felder, die ein Mitglied gar nicht erreichen kann, gibt es nicht; alle 14 sind für jeden möglich.

A3 Datenbank
- Keine Tabelle für Karten. Eine Funktion bingo_woche(p_user_id, p_woche) berechnet die 9 Felder mit Schlüssel, Text, erreicht ja oder nein, Fortschritt und Ziel, plus die erreichten Linien und ob die Karte voll ist. Sie ist intern.
- RPC bingo_stand(): liefert für den Aufrufer die Karte der laufenden Woche und die der Vorwoche. Beim Aufruf vergibt sie die fälligen Punkte über punkte_vergeben, idempotent dank bezug.
- Damit auch Mitglieder Punkte bekommen, die die App nicht öffnen: pg_cron-Job jeden Montag 00:20 Europe/Vienna, der bingo_stand für alle aktiven Mitglieder der Vorwoche abschließt. Dazu außerdem täglich 23:50 für die laufende Woche, damit die Erinnerungen aus Abschnitt B stimmen.
- Bestehende Cron-Jobs heißen emu-match-erinnerungen und emu-wuensche-ablaufen. Neue Jobs bitte im selben Stil mit Präfix emu- benennen.
- Rechte wie bisher: niemand schreibt direkt in punkte.

A4 Anzeige
- Startseite: neue Karte „Bingo sedmice“ zwischen Tipp-Karte und Kampagne. Die Karten „Počni ovdje“ und „Nastavi učenje“ aus Teil F bleiben, wo sie sind. Die 3 mal 3 Felder klein, erreichte pink gefüllt, offene grau mit Fortschritt wie 2/3. Darunter „Linije: x od 8“ und die bisherigen Punkte der Woche. Tippen öffnet /saison, Reiter Bodovi, Abschnitt Bingo.
- /saison, Reiter Bodovi: Abschnitt „Bingo“ unter der Saison-Karte mit der Karte groß, jedem Feld mit Text und Fortschritt, und darunter klein die Karte der Vorwoche mit Ergebnis.
- Erreicht ein Feld oder eine Linie beim Öffnen neu, kurze Einblendung „+50“ wie beim Quiz. Bei prefers-reduced-motion ohne Bewegung.
- „So bekommst du Punkte“ um die Zeilen „Bingo Linie +50“ und „Bingo volle Karte +150“ ergänzen, nach den Zeilen für Lektion und Kurs.

B ERINNERUNGEN PER BENACHRICHTIGUNG UND PUSH

B1 Einstellungen je Mitglied
- Neue Spalten in profiles, alle boolean, Standard true: erinnerung_quiz, erinnerung_tipps, erinnerung_saison.
- Im Profil ein Abschnitt „Podsjetnici“ mit drei Schaltern. Die drei Spalten in die bestehende Spaltenliste aufnehmen, die Mitglieder an profiles ändern dürfen, derzeit anzeigename, sprache, streamplan, zahlen_freigabe.

B2 Ereignisse
Alle über die bestehende Funktion benachrichtigen, Push läuft dann wie bisher mit. Texte in der Sprache des Mitglieds. Jede Benachrichtigung höchstens einmal je Anlass. benachrichtigungen hat derzeit id, user_id, art, text, link, erstellt_am, gelesen_am; Eindeutigkeit über art plus link oder eine neue Spalte schluessel, wie es zum bestehenden Aufbau passt.
- Quiz-Erinnerung: täglich 18:00 Europe/Vienna an alle aktiven Mitglieder mit erinnerung_quiz, die heute noch keine Frage beantwortet haben. Text bs: „Kviz dana još čeka. 3 pitanja, do 50 bodova.“ Link /start.
- Tipp-Erinnerung: 2 Stunden vor einem bestätigten Match an alle aktiven Mitglieder mit erinnerung_tipps, die noch nicht getippt haben und nicht Teilnehmer sind. Text bs: „Uskoro meč <A> protiv <B>. Daj svoj tip.“ Link /matches/<id>. Umsetzung über einen pg_cron-Job alle 15 Minuten, der Matches mit termin in 105 bis 120 Minuten findet, im Stil von match_erinnerungen_senden.
- Bingo-Linie: beim Abschluss durch den Cron, wenn in der Woche eine neue Linie erreicht wurde, eine Nachricht je Tag höchstens, nur mit erinnerung_saison. Text bs: „Bingo! Nova linija, +50 bodova.“
- Stufenaufstieg: einmal je Stufe, immer, unabhängig von den Schaltern. Text bs: „Čestitamo, sada si <Stufe>!“ Link /saison.
- Monatsabschluss: am 1. des Monats 10:00 Europe/Vienna an alle aktiven Mitglieder mit erinnerung_saison: Platz im eigenen Markt im abgelaufenen Monat und Punkte. Text bs: „Sezona <Monat>: bio/bila si <Platz>. u <Markt> sa <Punkte> bodova.“ Link /saison. Für Platz 1 je Markt zusätzlich der Satz „Pobjednik/pobjednica mjeseca!“.
- Bitte keine Nachricht an Mitglieder mit aktiv = false und keine doppelten Nachrichten, wenn ein Cron zweimal läuft.

C MONATSARCHIV
- Sicht saison_monate: markt, monat als Datum des Monatsersten, platz 1 bis 3 mit user_id, handle, anzeigename, punkte. Berechnet aus punkte, nur abgeschlossene Monate, nur aktive Mitglieder sichtbar wie saison_stand. Security wie saison_stand.
- /saison, Reiter Bodovi: unter dem Pokal der Märkte ein Abschnitt „Prošli mjeseci“ mit den letzten 3 Monaten je eigenem Markt, Platz 1 bis 3 mit Abzeichen Gold, Silber, Bronze. Admins sehen alle Märkte.
- Startseite: in der ersten Woche eines Monats zeigt die Saison-Karte eine Zeile „Prošli mjesec: <Platz>. mjesto“.

D ADMIN: KONTO LÖSCHEN
- Grund: Die Datenschutzerklärung verspricht Löschung auf Anfrage. Dafür fehlt eine Funktion.
- RPC mitglied_loeschen(p_user_id) nur für Admins. Nicht das eigene Konto, nicht den letzten Admin. Fehlercodes im bisherigen Stil, zum Beispiel EIGENES_KONTO, LETZTER_ADMIN, KEIN_RECHT.
- Reihenfolge: punkte, tipps, quiz_antworten, live_tage, schulung_fortschritt, push_abos, benachrichtigungen, kampagnen_teilnahmen, rangliste_wochen, offene match_wuensche löschen. Kommentare behalten, aber text leeren und user_id auf null, wie kommentare_sicht es für gelöschte ohnehin zeigt. Matches behalten für die Statistik; der Verweis auf das Mitglied wird entfernt und in der Anzeige steht „Bivši član“. Einladungscode des Handles löschen. Dann user_roles und profiles löschen. Zuletzt den Auth-Benutzer löschen; wenn das aus SQL nicht geht, über die bestehende Server-Route mit dem internen Token, so wie beim Push.
- Admin-Mitgliederliste: Knopf „Obriši račun“ mit Bestätigungsdialog, der den Handle wiederholt und sagt, dass es endgültig ist.
- Rechte-Test: Manager und Mitglieder können die Funktion nicht aufrufen.

E DATENSCHUTZTEXT
Auf der Seite /datenschutz die deutsche Fassung an drei Stellen ändern und bs und en entsprechend übersetzen. Der Satz „Maßgeblich ist die deutsche Fassung“ bleibt. Die Zeile „Schulung“ aus Teil F in Punkt 3 bleibt unverändert.

Punkt 3, die Zeile „Aktivität in der App“ ersetzen durch diese drei Zeilen:
- Aktivität in der App: Teilnahmen an Kampagnen samt Erfüllung, Match-Wünsche, Matches und Ergebnisse, Kommentare, Benachrichtigungen samt Lesestatus.
- Saison-Spiel: deine Antworten im täglichen Quiz, deine Tipps auf Matches, deine Bingo-Felder, deine Punkte mit Herkunft (Quiz, Tipp, Match, Kampagne, LIVE-Tag, Bingo, Schulung), daraus berechnete Stufe, Monatsplatz, Tagesserie und Abzeichen, sowie deine Einstellungen zu Erinnerungen.
- LIVE-Tage: Aus dem Creator-Network-Bericht der Agentur übernehmen wir je Tag, ob dein LIVE als gültig zählt, deine LIVE-Minuten, die Zahl deiner Matches sowie neue und aktive Fans. Diamanten übernehmen wir dafür nicht.

Punkt 5, den Satz „Andere Mitglieder sehen Handle, …“ ersetzen durch:
Andere Mitglieder sehen Handle, Anzeigename, Markt, Liga, Streamplan, deine Matches im Kalender, deinen Platz in der Rangliste sowie in der Saison deine Punkte, Stufe, deinen Monatsplatz und die Plätze 1 bis 3 vergangener Monate. Die Punkte deines Markts fließen in den Pokal der Märkte ein. Deine Quiz-Antworten, Tipps, deine Bingo-Karte und deinen Fortschritt in der Schulung sieht niemand außer dir und der Agentur; bei Tipps wird anderen nur der Anteil aller Tipps gezeigt.

Punkt 8, den letzten Satz ersetzen durch:
Match-, Kampagnen- und Saisondaten können anonymisiert für die Statistik der Agentur bleiben. LIVE-Tage und Punkte älter als 24 Monate löschen wir.

Stand: 3. November 2026

F TESTS
- Rechte-Check erweitern: Mitglied schreibt nicht in punkte mit quelle bingo; Mitglied ruft mitglied_loeschen nicht auf; Manager auch nicht; Mitglied ändert nur die eigenen Erinnerungsschalter.
- Vitest für die Bingo-Linien, also welche der 8 Linien bei welcher Feldbelegung erreicht sind, und für die Kartenauswahl, also gleiche Karte bei gleicher Woche und Mitglied.
- Ablauf-Test mit Testkonten: Felder erfüllen, Linie, volle Karte, Monatsarchiv, Konto löschen. Danach Testkonten und deren Daten vollständig entfernen, keine Benachrichtigungen an echte Admins, Push während des Tests pausiert wie zuletzt. Die Akademija-Inhalte der Agentur und die Daten des echten Admins bleiben unverändert.

Bitte die roadmap.md um Teil G ergänzen. Die Migration wartet wie immer auf Edins Freigabe. Danach alles in einem Durchgang bauen und am Ende kurz auflisten, was gebaut wurde, welche Cron-Jobs laufen und was offen ist.
