# EMU Cockpit · S6 · Korrektur an Lovable

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf
Gesendet 05.10.2026 nach der Browserprüfung von S5 und S6.

## Befund aus der Browserprüfung

- Stichtag 04.10. (reines Datum) zeigt am 05.10. abends „Stand vorgestern“. Ursache: `relativ()` rundet Stunden
  (45 h → 2 Tage) und liest das reine Datum als UTC-Mitternacht.
- Heute-Liste des Inhabers zeigt alle 26 offenen Inaktiv-Alarme einzeln. Die Seite wird am Handy 7.600 px lang,
  die Aufgaben gehen unter. Die Alarme haben eine eigene Kachel und die Seite `/alarme`.

## Nachricht

Kleine Korrektur zu S6, die Datenbank bleibt unverändert. Nur diese zwei Stellen ändern.

**1. `src/lib/zeit.ts`, Funktion `relativ()`**
- Reines Datum im Format JJJJ-MM-TT (etwa der Stichtag „2026-10-04“) zählt Kalendertage in Wiener Zeit, nicht Stunden. Am 05.10. ergibt „2026-10-04“ also „gestern“, „2026-10-03“ „vorgestern“, „2026-10-05“ „heute“.
- Zeitstempel unter 24 Stunden bleiben wie bisher (Sekunden, Minuten, Stunden). Ab 24 Stunden ebenfalls Wiener Kalendertage zählen, damit 04.10. 08:00 am 05.10. um 23:00 „gestern“ heißt und nicht „vorgestern“.
- Ab 30 Tagen Monate, ab 365 Tagen Jahre wie bisher.

**2. `src/components/lage/LageReihen.tsx`, Komponente `HeuteListe`**
- Zeilen mit `quelle = 'alarm'` nicht einzeln zeigen. Stattdessen eine Sammelzeile direkt unter den Betriebs-Zeilen: Glocken-Symbol (BellRing), Text „{n} offene Alarme“ und daneben klein die Anzahl je `art`, lesbar über `lesbar(t, "creator.alarm", art)`, etwa „26 inaktiv“. Die ganze Zeile verlinkt auf `/alarme`.
- Ohne Alarm keine Sammelzeile. Aufgaben und Fristen bleiben einzeln wie bisher.
- Die Leer-Meldung „Heute nichts offen.“ erscheint nur, wenn auch keine Alarme offen sind.
- Neuer Text in `de.ts` „{n} offene Alarme“, in `bs.ts` „{n} otvorenih alarma“.
- Mein Tag (`MeinTagListe`) bleibt unverändert.

Abschluss: `bunx tsgo --noEmit`, Tests und Build fehlerfrei. Melde die geänderten Dateien.

Ergebnis: Commit ff8e853, 2,1 Credits. Code gegengelesen.

## Nachtrag

Die Lage zeigte „Stand in 1 Sekunde“, weil die Serveruhr der Browseruhr leicht vorausgeht. Nachricht: Werte bis
60 Sekunden zurück und bis 5 Minuten voraus zeigen „jetzt“ (`rtf.format(0, "second")`), sonst nichts ändern.
Ergebnis: Commit 3711a53, 0,5 Credits. Deutsch „jetzt“, Bosnisch „sada“.
