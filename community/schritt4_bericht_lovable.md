# Schritt 4, Bericht von Lovable (04.11.2026, 10:30 UTC)

Quelle: Lovable-Chat, Nachricht main:agent#00000000009825#don:GLNVGPYK. Teilbau, Tests offen.

Freigabe erhalten. Ich baue Schritt 4 jetzt mit deinen sechs Änderungen, UK bleibt ein echter Markt.

---

Schritt 4 ist **nur zum Teil fertig**. Die Datenbank mit Migration 0018 und der Kern des Manager-Studios sind gebaut. Die Typprüfung läuft ohne Fehler, aber die Tests habe ich noch nicht laufen lassen.

**Zählung aus Punkt 4 (vorher = nachher, Inhalte unverändert, per Prüfsumme bestätigt)**
- Kurse: 4 aktiv von 14 (4 freigegeben, 9 Entwurf, pocetak archiviert)
- Lektionen: 18 aktiv von 27 (18 freigegeben, 9 Entwurf)
- Akademija-Fragen in aktiven Lektionen: 40 von 49
- Quizfragen: 12 aktiv von 21 (12 freigegeben, 9 Entwurf)

**Was gebaut ist**
- Status entwurf, eingereicht, freigegeben, abgelehnt, archiviert. „Aktiv“ folgt automatisch daraus, es gibt also nur eine Wahrheit.
- Jeder Inhalt kennt jetzt seinen Autor.
- Manager bearbeiten nur eigene Inhalte im eigenen Markt. Sie reichen Inhalte ein, der Admin gibt frei oder lehnt mit Kommentar ab, der Manager wird benachrichtigt.
- Ändert ein Manager etwas Freigegebenes, fällt es auf Entwurf zurück und der Admin wird benachrichtigt. Vorher sieht der Manager einen Hinweis.
- Bei Punkt 5 hat das sauber geklappt: Wird eine Lektion oder eine ihrer Fragen geändert, fällt nur diese Lektion zurück, nicht der ganze Kurs.
- Lektionen haben jetzt die Art Lektion, Video-Tipp oder Fallbeispiel.
- Quizfragen haben jetzt einen Markt.
- Kampagnen kennen jetzt den Typ Challenge oder Termin, mit Termin und Link. Für Termine gibt es keine Punkte.
- „Pitaj menadžera“ funktioniert, auch anonym (für Mitglieder unsichtbar, für Staff sichtbar).
- Das Dashboard je Markt zeigt keine Diamanten.
- Die letzte App-Nutzung setzt der Server, höchstens einmal pro Stunde.
- Die Kontolöschung erfasst die neuen Daten. Inhalte bleiben stehen und zeigen dann „EMU Live“.
- Neue Seiten: das Studio mit den Reitern Inhalte, Prüfung und Übersicht, und die Seite „Pitaj menadžera“. Beide sind unter „Više“ verlinkt.
- Die Kurs-, Lektions- und Quiz-Editoren können Manager jetzt für ihre eigenen Inhalte nutzen.
- Die Uvod-Ausnahme gilt jetzt für Admins und Manager. Sie war vorher nicht im Code.
- UK bleibt ein normaler Markt und nivo-uk bleibt unverändert.

**Abweichungen vom Plan**
- Das Tagesquiz ist jetzt je Markt gleich, nicht mehr für alle gleich: Fragen für alle plus die Fragen des eigenen Markts.
- Akademija-Fragen haben keine eigene Freigabe, sie folgen dem Status ihrer Lektion.
- Im Dashboard sind „häufig falsch“ bei der Akademija die Fehlversuche je Lektion, weil Antworten dort nicht pro Frage gespeichert werden.
- Ändert ein Manager die Kursdaten selbst, fällt der ganze Kurs auf Entwurf zurück.
- Staff kann jetzt alle Akademija- und Quizinhalte lesen.
- Challenges laufen über die bisherige Kampagnen-Freigabe, nicht über die neue Prüfung.

**Offen**
- Autorenkarte in Lektion, Tagesquiz und Kampagne: Die Daten kommen schon an, angezeigt wird die Karte bisher nur bei „Pitaj menadžera“.
- Im Kampagnen-Editor fehlen noch die Felder Typ, Termin und Link. In Liste und Detail fehlt die Anzeige von Challenge und Termin.
- Datenschutz Punkt 3: Zeitstempel und Fragen an Manager sind noch nicht ergänzt.
- Rechte-Checks für alle Rollen, die zwei Vitests und der Klicktest auf 375 px sind noch nicht gelaufen. Deshalb gibt es keine neuen Testzahlen. Die bisherigen Stände (333/333 Rechteprüfungen, 110/110 App-Tests) sind seit dieser Änderung nicht neu geprüft.
- Push war nicht pausiert, weil keine Tests liefen. Es wurden keine Testdaten angelegt.

**Credits:** bisher etwa 20 (Datenbank etwa 9, Oberfläche etwa 11). Für die offenen Punkte inklusive Tests kommen etwa 10 bis 12 dazu.