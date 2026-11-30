# Abschlusslauf „Chat-Feinschliff vor dem Rollout“ (Migration 0029)

Quelle: Lovable-Plan vom 10.11.2026, Plan-Auftrag umsg_01m7275k3yfaxsnxkgpmnptz05, Plan-Datei `.lovable/plan.md` im Commit 57689c97. 1 Credit. Noch nichts gebaut.

Basis: veröffentlichter Stand 7595bd09. Rein additiv, keine neuen Tabellen, kein neuer Cron-Job (bleiben 8), Rechtstexte unverändert, kein Markt.

## Befund (geprüft)
- `chat_stand()` (0028) liefert schon `dm_ungelesen` (Zahl der Unterhaltungen mit Ungelesenem); `src/lib/chat.ts` liest den Wert bereits ein, er wird aber nicht in Leiste und Reiter angezeigt.
- `chat_melden` (0027) und `dm_melden` (0028) legen nur die Meldung an, ohne Hinweis ans Team.
- `chat_senden` (0027) und `dm_senden` (0028) haben kein Sendelimit.
- Rechtetest `scripts/rls-check.ts` ruft am Anfang `pushPausieren` (leert `push_basis_url`) und `backstageSichern` auf und läuft dann mit leerer Backstage-Liste; am Ende wird beides wiederhergestellt.

## Punkt 1: Ungelesene Direktnachrichten anzeigen
- Datenbank: keine Änderung.
- Oberfläche: Zahl (ab 10 „9+“) am Eintrag „Chat“ der unteren Leiste und am Reiter „Poruke“; Quelle `chat_stand.dm_ungelesen`, neu geladen beim Öffnen und bei der vorhandenen DM-Klingel. aria-Label mit Zahl in bs/de/en. Keine eigene Farbe für Status: Brand-Pink nur, wenn als Hauptaktion zulässig, sonst neutrales Token (Standard: neutrales Token mit Kontrast 4,5:1).
- Dateien: Navigationsleiste, `src/routes/_authenticated/_mitglied/chat*.tsx` (Reiter), `src/lib/chat.ts` (kleiner Hook), Wörterbuch.
- Tests: Vitest für die Anzeigeregel (0 = nichts, 1..9, 10+ = „9+“).
- Credits: ca. 2.

## Punkt 2: Hinweis ans Team bei neuer Meldung
- Datenbank (0029): `chat_melden` und `dm_melden` per `create or replace` ergänzt um internen Aufruf `_meldung_melden()` (SECURITY DEFINER, nur service_role/postgres). Empfänger: alle aktiven Manager und Admins ohne Marktfilter, nie die meldende Person. Bündelung über `benachrichtigungen.schluessel = 'meldung:<user>:<30-Min-Fenster>'` mit `on conflict … do nothing`, also höchstens einer je 30 Minuten je Person. Text nur `{"k":"meldung_neu"}`, kein Nachrichtentext, Link `/chat?reiter=prijave`. Gleicher Testschutz wie Big Match: solange `intern_test_empfaenger` gilt, nur diese ids. Signaturen und Rückgaben bleiben gleich.
- Oberfläche: Text `meldung_neu` in bs/de/en; Ziel-Link öffnet Reiter „Prijave“.
- Tests: Rechtetest: ein Hinweis je Teststaff, zweite Meldung im Fenster erzeugt keinen weiteren, meldende Staffperson bekommt keinen, Text ohne Nachrichteninhalt, Creator kann `_meldung_melden` nicht aufrufen.
- Credits: ca. 3.

## Punkt 3: Sendelimit
- Datenbank (0029): interne Funktion `_sendelimit_pruefen(uid)` zählt eigene Zeilen in `chat_nachrichten` und `dm_nachrichten` der letzten 60 Sekunden; ab Grenze `fehler('ZU_SCHNELL')`. Aufgerufen in `chat_senden` und `dm_senden` nach der Stumm-Prüfung. Index auf `(user_id, erstellt_am)` beider Tabellen, falls nicht vorhanden.
- Empfehlung Wert: fest im Code (10 je Minute), gespiegelt in `src/lib/chat-regeln.ts`. Grund: keine neue Einstellung (13 bleiben 13), kein Admin-Fehlbedienungsrisiko, Änderung später per kleiner Migration.
- Oberfläche: Fehlertext `ZU_SCHNELL` in `src/lib/fehler.ts` und Wörterbuch bs/de/en; eingegebener Text bleibt im Feld.
- Tests: Rechtetest: 10 gemischte Nachrichten ok, 11. -> `ZU_SCHNELL` in beiden Bereichen; Vitest für die Konstante.
- Credits: ca. 2.

## Punkt 4: Rechtetest ohne Leeren und ohne Push-Pause
Warum bisher geleert / pausiert:
- Push: Testläufe erzeugen Benachrichtigungen, früher auch an echte Admins (Big Match, angenommene Wünsche, Pitaj). Der Push-Trigger feuert für jede Zeile; die Pause war der Sammelschutz. Nebenwirkung: auch echte Pushes von Edin fallen in dieser Zeit aus.
- Backstage: `backstage_handles_setzen` ersetzt immer die ganze Liste, die Tests der Lauf-2-Prüfungen setzen eigene Testlisten. Außerdem hängen Prüfungen am Zustand „leere Liste = keine Prüfung“ (Codes für Testkonten ohne Handle in der Liste).

Daran hängende Prüfungen: `backstage_handles_setzen` (normalisiert, zählt ungültige, ersetzt Liste), `LISTE_LEER`, `code_anlegen`/`handle_aendern` mit und ohne Abgleich, Abgleichsicht, Registrierung der Testkonten über Codes.

Umbau:
- Push: Pause entfällt. Ersatz: alle Staff-Fan-outs laufen schon unter `intern_test_empfaenger` (0023/0024/0027/0028, neu 0029); Erinnerungen nur mit `p_user_ids`; Testkonten haben keine `push_abos`, Push an sie geht ins Leere. Neue Prüfung im Test: nach dem Lauf keine Benachrichtigung an echte Konten seit Laufbeginn (über `echterStand`).
- Backstage: Liste bleibt echt. Testkonten-Handles beginnen mit dem Laufpräfix; Codes für Testkonten legt der Admin-Test mit `p_ohne_abgleich` an, Abgleich-Prüfungen nutzen Handles, die sicher nicht in der echten Liste stehen (negativ) bzw. einen einzelnen Testeintrag (positiv).
- Rest, der ohne Eingriff in die echte Liste nicht geht: (a) „`backstage_handles_setzen` ersetzt die ganze Liste“ und „normalisiert/zählt ungültige“ mit erfolgreichem Aufruf, (b) „leere Liste schaltet alle Prüfungen ab“. Die Fehlerfälle `LISTE_LEER` (leer, null, nur ungültig) laufen weiter, weil sie nichts schreiben.
- Standard für den Rest: Erfolgsfälle (a) und (b) werden im Rechtetest nicht mehr ausgeführt, nur noch die Fehlerfälle und die Rechteprüfung (kein EXECUTE für Clients). Alternative (Frage 2): optionaler Parameter `p_nur_test_praefix` an `backstage_handles_setzen`, der nur Zeilen mit Testpräfix ersetzt; additiv, aber neue Logik an einer echten Datenfunktion.
- Dateien: `scripts/rls-check.ts`, `scripts/test-schutz.ts` (CLI `pause` ohne Push-Pause und ohne Backstage-Ersatz, Sicherung bleibt nur als Notfallkopie), `scripts/AGENTS.md`.
- Credits: ca. 4.

## Migration 0029 nötig?
Ja, für Punkt 2 und 3 (Funktionsänderungen in `chat_melden`, `dm_melden`, `chat_senden`, `dm_senden`, zwei interne Funktionen, Index). Punkt 1 und 4 ohne Migration.

## Offene Fragen mit Standard
1. Zahl oder Punkt an „Chat“? Standard: Zahl, ab 10 „9+“.
2. Backstage-Rest (siehe Punkt 4): Standard ohne neuen Parameter, Erfolgsfälle entfallen im Test.
3. Zählt die Meldung im Sendelimit mit? Standard: nein, nur Nachrichten.
4. Bekommt Staff den Meldungshinweis auch als Push? Standard: ja, normaler Push-Weg der Benachrichtigung (kein neuer Schalter), gebündelt 30 Min.
5. Sollen Staff-Nachrichten vom Sendelimit ausgenommen sein? Standard: nein, gilt für alle.

## Credits
Punkt 1 ca. 2, Punkt 2 ca. 3, Punkt 3 ca. 2, Punkt 4 ca. 4, Prüfläufe ca. 2. Gesamt ca. 13.

## Weglassbar ohne Schaden
- Punkt 1 am Reiter „Poruke“ (Leiste reicht).
- Push für den Meldungshinweis (nur In-App).
- Punkt 4 komplett verschieben: bisheriger Ablauf mit Sichern/Wiederherstellen bleibt sicher, nur mit kurzer Push-Pause.

## Prüfungen
Alle App-Tests, Rechtetest, Typprüfung, Klicktest 375 px bs/de/en. Zählung vorher/nachher: 1 Profil, 463 Backstage, 0 Codes, 13 Einstellungen, Push an, kein `intern_test_empfaenger`; Edins Chat-Nachricht, Spielrunden und Punkte unverändert (dürfen nur durch eigene Nutzung steigen). Nicht veröffentlichen.
