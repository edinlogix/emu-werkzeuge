<!-- Quelle: Lovable, Planmodus, Nachricht umsg_01m70yxpdpf9n95d0kce24t3ke, 09.11.2026. Kosten 1 Credit. In Lovable als .lovable/plan.md abgelegt, Commit 214a1409. Nichts gebaut, nichts veröffentlicht. -->

# Plan: Community-App nach Edins Durchsicht (4 Bauläufe)

Nur Plan. Jeder Baulauf braucht eine eigene Freigabe-Nachricht, jede Migration ebenfalls. Nichts wird veröffentlicht.

## Befund allgemein (geprüft)

- Untere Leiste heute: Početna, Kampanje, Mečevi, Sezona, Više (`_mitglied/route.tsx`).
- Letzte Migration: 0022. Neue Nummern ab 0023.
- `punkte.quelle` erlaubt heute: quiz, quiz_bonus, tipp, match, match_sieg, kampagne, live_tag, admin, schulung, schulung_kurs, bingo (kein `igra`).
- `kampagnen.typ` erlaubt heute: kampagne, challenge, termin.
- Datumsfehler, Ursache: alle Formate nutzen `Intl` mit `bs-BA` (`GEBIETSSCHEMA`, `ZAHL_SCHEMA`). Fehlen dem Gerät bzw. Browser die bosnischen Sprachdaten, fällt `Intl` auf die Rohform „2026 M11 8" und auf englische Tausender „1,260" zurück. Betroffen: `src/lib/zeit.ts` (7 Formatierer), `rangliste-regeln.ts` (2), `match-regeln.ts` (`zahl`), `benachrichtigung-text.ts` (1).
- `admin.nur_eigener_markt`, `_matches`, `_wuensche` stehen nur noch im Wörterbuch (je bs/de/en), kein Aufruf.

## Baulauf 1: Märkte aus dem Blick, Match-Einstieg, Kampagnen, Datum (unter 20 Credits, deshalb geteilt in 1a und 1b)

### 1a ohne Datenbank: Märkte ausblenden und Datum/Zahl
Umstellungsliste (Dateien mit Marktbezug laut Suche, im Bau Zeile für Zeile geprüft):
- `admin.mitglieder.tsx`: Marktfilter und `MarktChip` an der Zeile entfernen.
- `admin.codes.tsx`: Marktauswahl entfernen. Mit Abgleich kommt der Markt still aus Backstage (heute schon so bei leerem `p_markt`). Ohne Abgleich setzt der Server weiter fest `bk` (Migration 0022, „BK ist unser Anker"), Vorschlag: so lassen.
- `admin.backstage.tsx`: „Backstage: BK/DE/UK" und „Handle i tržište" ersetzen durch „U Backstageu" bzw. „Handle". `MARKT_ABWEICHUNG` bleibt als Fehlermeldung ohne Marktnamen.
- Weitere Fundstellen, im Bau zu bereinigen oder zu belassen: `admin.index.tsx`, `admin.matches.tsx`, `admin.extern.tsx` (externer Gegner hat `extern_markt`, Vorschlag: Feld bleibt intern, Anzeige weg), `admin.quiz.tsx`, `admin.beitraege.index.tsx`, `admin.kampagnen.index.tsx` und `KampagneEditor.tsx` (Kampagnen-Zielgruppe nach Markt ist fachlich nötig, siehe Frage 2), `BeitragEditor.tsx`, `studio.tsx`, Akademija-Admin (`AdminTeile.tsx`, `AdminPfadeUvod.tsx`, `admin.akademija.*`), `MarktChip.tsx`, `MarktPokal.tsx` (Pokal bleibt versteckt, nicht anfassen).
- Mitgliederseiten mit `markt` im Code (`start.tsx`, `saison.tsx`, `kampagnen.index.tsx`, `matches.$id.tsx`, `MatchKarte.tsx`, `ExternGegner.tsx`, `TippKarte.tsx`, `SaisonTeile.tsx`): prüfen, ob etwas sichtbar ist; erwartet nur interne Nutzung. Login, Registrierung, `/code-eingeben`, `/dobrodosli`: in der Suche keine Treffer in diesen Routen; im Bau per Klicktest bestätigt.
- Akademija-Inhalte wie „S granicama koje važe za tvoju regiju." nicht ändern; im Bau nur Fundstellen per Datenbankabfrage auflisten.
- Wörterbuch: die drei `admin.nur_eigener_markt*`-Schlüssel und alle danach ungenutzten Markt-Texte entfernen.
- Neues Modul `src/lib/format.ts`: `datumKurz`, `datumLang`, `datumZeit`, `uhrzeit`, `wochentag`, `zahl`. Datum über `Intl` mit `timeZone` nur für die Teile (Tag, Monat, Jahr), zusammengesetzt nach eigenen Mustern je Sprache (bs „8. 11. 2026.", de „8.11.2026", en „8 Nov 2026"), Monatsnamen aus dem Wörterbuch, Tausender bs/de mit Punkt, en mit Komma. Alle Aufrufe in zeit.ts, rangliste-regeln.ts, match-regeln.ts, benachrichtigung-text.ts darauf umstellen. Vitest mit festen Erwartungswerten.

### 1b mit Migration 0023: Match-Einstiege und Kampagnen
- `match_wuensche.art text not null default 'einfach' check (art in ('einfach','big'))`, bestehende Zeilen damit `einfach`. Zusatz für Big Match: `gegner_wunsch text` (frei, Handle oder Name, max 60), Notiz nutzt das bestehende `hinweis`, Wunschtermin das bestehende `termin_wunsch` (bei Big Match Pflicht).
- RPC zum Anlegen des Wunschs bekommt `p_art`, `p_gegner_wunsch`; bei `big` Benachrichtigung an alle aktiven Manager und Admins (ein Eintrag je Person, Schlüssel gegen Doppelte).
- UI: `WunschDialog.tsx` mit zwei Modi; zwei große Knöpfe „Big Match" und „Običan meč" auf `/start` ganz oben und auf der Berza (`matches.index.tsx`). `/admin/matches`: Big-Match-Filter und Zähler-Hinweis oben.
- Kampagnen: `kampagnen.quelle text not null default 'emu' check (quelle in ('emu','tiktok'))` statt `typ` zu verbiegen, weil `typ` schon „Art der Aktion" bedeutet (kampagne, challenge, termin). Abzeichen „EMU" bzw. „TikTok" auf Karte und Detail, Auswahl im `KampagneEditor`. Keine Kampagne wird angelegt.
- Freigabe nötig: neue Spalten (Migration 0023), Rechte unverändert (Schreiben weiter nur über RPC).

### Startseite neu (Reihenfolge)
1. Begrüßung kompakt mit den zwei Match-Knöpfen
2. Laufende Kampagne als Karte (höchstens eine, TikTok-Kampagne vor EMU bei Gleichstand nach Ende-Datum, Link „Sve kampanje")
3. „Dovrši uvod"/Akademija-Karte nur wenn offen
4. Kviz dana
5. Tipovi und Bingo zusammengeklappt als eine Zeile „Ova sedmica"
6. Feed

## Baulauf 2: Richtlinien im Onboarding (Migration 0024)

- Heute: `/dobrodosli` mit Wissensprüfung aus `pocetak` (4 Fragen, ab 3 richtig), `onboarding_am`, Karte „Dovrši uvod". Regeln als Rechtstext in `src/inhalte/rechtstexte.*.ts`, deutsch maßgeblich.
- Neu: Schritt „Pravila" vor der Prüfung: Kurzfassung aus dem bestehenden Regeltext (de maßgeblich, bs/en übersetzt, fehlender Text als [TEXT VON EMU]), Link auf `/regeln`, Kästchen „Pročitao/la sam i prihvatam pravila".
- Profilspalten `regeln_bestaetigt_am timestamptz`, `regeln_fassung text`; Konstante `REGELN_FASSUNG` im Code und in `einstellungen.regeln_fassung`. RPC `regeln_bestaetigen(p_fassung)`.
- Prüfung: Pravilnik-Fragen aus `quiz_fragen` mit Thema regeln werden zusätzlich gezogen (Vorschlag 1 von 4 Fragen, siehe Frage 6), keine neuen Inhalte erfunden.
- Bestehende Konten: nicht gesperrt; Karte „Dovrši uvod" zeigt „Potvrdi pravila", solange Fassung fehlt oder alt ist. Staff nie ausgesperrt, sieht nur den Hinweis.
- Neue Fassung: Admin erhöht `regeln_fassung` in Einstellungen, alle sehen die Karte wieder (klein, wird gebaut).
- Admin-Reiter „Uvod": Spalte „Pravila potvrđena" mit Datum und Fassung.
- `mitglied_loeschen` nicht betroffen (Spalten am Profil).

## Baulauf 3: Spiel mit Highscore (Migration 0025)

### Drei Ideen (1 bis 5, 5 = best; bei Risiko 5 = geringstes Risiko)

| Idee | Spaß | Community | Aufwand | Risiko |
|---|---|---|---|---|
| A Reaktion 30 s: Herzen/Diamanten antippen, Bomben meiden | 4 | 3 | 5 | 4 |
| B „Gift Catch" 60 s: Figur unten wischen, fallende Geschenke fangen, Tempo steigt | 5 | 4 | 4 | 4 |
| C Memory/Muster-Folge (Simon) | 3 | 2 | 4 | 5 |

Empfehlung: B. Einhändig mit Daumen wischen, passt zum LIVE-Thema ohne Text, eine Runde 45 bis 90 Sekunden, Punkte steigen glatt, darum gut plausibel prüfbar. A ist die günstigere Ausweichlösung.

### Technik
- Tabelle `spiel_runden (id, user_id, gestartet_am, beendet_am, punkte, dauer_ms, status)`. RPC `spiel_start()` legt eine Runde mit Serverzeit an; `spiel_ende(id, punkte, dauer_ms)` prüft: Runde offen und eigene, Dauer zur Serverzeit plausibel (± 5 s), Punkte höchstens Obergrenze je Sekunde, höchstens 30 Runden je Tag. Abbruch oder Verbindungsverlust: Runde verfällt ohne Wertung.
- Sichten `spiel_woche_sicht`, `spiel_ewig_sicht` (owner-rights, `ist_aktiv`-Filter, bestes Ergebnis je Mitglied, Handle, kein Markt).
- Saisonpunkte: Quelle `igra` zum Check hinzufügen; Wochenbestwert gibt Punkte, Summe höchstens 50 je Woche (z. B. 10 Punkte je neuem Wochenrekord, Deckel 50) über `punkte_vergeben`.
- Canvas mit requestAnimationFrame, Pause bei `visibilitychange`, Ton/Vibration in Einstellungen am Gerät, Standard aus. Keine Käufe, Einsätze, Werbung.
- `mitglied_loeschen` und Kontolöschung erfassen `spiel_runden`. Aufbewahrung: Runden älter als 12 Monate löschen, gebündelt in einen bestehenden Cron (kein neuer Job).
- Navigation: Više → „Igra" (Punkt schon im Projektwissen vorgesehen), auf der Startseite eine Zeile in „Ova sedmica" neben Tipovi und Bingo. Vorschlag: nichts entfällt, weil Tipovi/Bingo zusammengeklappt werden.

### Zusatz (getrennt geschätzt, nicht im Grundlauf)
- Freunde herausfordern mit Revanche und Push.
- Wöchentliches Gemeinschaftsziel (Summe aller Punkte, Fortschrittsbalken).

## Baulauf 4: Chat (Teil A Migration 0026, Teil B Migration 0027)

### Gemeinsam für beide Teile
- Tabellen: `chat_meldungen`, `chat_blockierungen`, `chat_sperren (bis, grund)`, `chat_moderation_log (akteur, aktion, grund, ziel)`. Alles RLS, Schreiben nur über RPC, feste Fehlercodes (`STUMM`, `ZU_LANG`, `BLOCKIERT`, `KEIN_RECHT`).
- Moderation Manager und Admin: ausblenden, entfernen, verwarnen (Benachrichtigung), 7 Tage stumm; jede Aktion mit Protokollzeile.
- Cron: Nachrichten älter als 12 Monate löschen, in den bestehenden Monats-Aufräumjob eingebunden (Anzahl Cron-Jobs bleibt 8, siehe Frage 12).
- Push: Profilschalter `erinnerung_chat` (neue Profilspalte), Gemeinschafts-Chat höchstens ein Push je 30 Minuten je Person über `benachrichtigungen.schluessel`.
- `mitglied_loeschen` erfasst Chat-Nachrichten, Meldungen, Blockierungen.
- Datenschutz und Regeln: Abschnitt Chat mit [TEXT VON EMU].
- Navigation: kleinste Änderung: „Kampanje" wandert unter Više (bleibt über die Startseiten-Karte erreichbar), an seine Stelle kommt „Chat". Alternativ Chat unter Više (siehe Frage 13).

### Teil A Gemeinschafts-Chat
- Tabelle `chat_nachrichten (id, user_id, text ≤ 1000, erstellt_am, ausgeblendet_am, entfernt_am)`, Realtime mit Policy nur für aktive Mitglieder, Laden in Seiten zu 50, Route `/chat`.

### Teil B Direktnachrichten
- Tabellen `dm_unterhaltungen (a, b)`, `dm_nachrichten`. Lesen nur Beteiligte. Staff liest nur gemeldete Unterhaltung über RPC `dm_gemeldet_lesen(meldung_id)`, jeder Aufruf protokolliert. Realtime über privates Thema je Person (Doorbell), Route `/chat/$id`, Einstieg über Mitgliederliste.

## Migrationen und Freigaben

| Lauf | Migration | Neu | Freigabe nötig weil |
|---|---|---|---|
| 1a | keine | nur Oberfläche | nur Baulauf |
| 1b | 0023 | Spalten an match_wuensche, kampagnen; RPC-Änderung | neue Spalten |
| 2 | 0024 | Spalten an profiles, Einstellung, RPC | neue Spalten |
| 3 | 0025 | Tabelle spiel_runden, Sichten, Check punkte.quelle | neue Tabelle und Rechte |
| 4A | 0026 | Chat-Tabellen, Realtime, Profilspalte | neue Tabellen, Realtime-Rechte |
| 4B | 0027 | DM-Tabellen, Doorbell-Policy | neue Tabellen, Lesezugriff Staff |

## Annahmen und offene Fragen (Vorschlag = Standard)

1. Code ohne Backstage-Abgleich: Markt bleibt fest `bk`. Standard: ja.
2. Kampagnen-Editor: Zielgruppe nach Markt bleibt nötig, damit Kampagnen gezielt laufen. Standard: Feld bleibt nur im Editor, heißt „Zielgruppe" mit „Svi" als Standard.
3. Kampagnen-Herkunft über neue Spalte `quelle` (emu/tiktok) statt `typ`. Standard: ja; Alternative wäre `typ` um `tiktok` zu erweitern, verliert aber challenge/termin.
4. Big Match: Wunschtermin Pflicht, Gegnerwunsch und Notiz optional. Standard: ja.
5. Big-Match-Hinweis an alle aktiven Manager und Admins. Standard: ja.
6. Uvod: eine von vier Prüfungsfragen aus Thema regeln, Bestehen weiter ab 3 richtig. Standard: ja.
7. Konten ohne Regelbestätigung: nur Karte, keine Sperre. Standard: ja.
8. Datumsmuster bs „8. 11. 2026.", kurz ohne Jahr „8. 11.". Standard: ja.
9. Spiel: Idee B „Gift Catch". Standard: ja.
10. Spielpunkte: 10 je neuem Wochenrekord, höchstens 50 je Woche. Standard: ja.
11. Highscore zeigt Handle und Punkte, keine Diamanten. Standard: ja.
12. Kein neuer Cron-Job; Aufräumen in bestehende Monatsjobs. Standard: ja.
13. Chat in der unteren Leiste an Stelle von Kampanje. Standard: ja.
14. Chat-Push gebündelt höchstens alle 30 Minuten. Standard: ja.
15. Direktnachrichten nur an aktive Mitglieder, Blockieren wirkt beidseitig. Standard: ja.

## Credit-Schätzung

| Lauf | DB | UI | Tests | Summe |
|---|---|---|---|---|
| 1a Märkte und Datum | 0 | 5 | 3 | 8 |
| 1b Match-Einstiege, Kampagnen, Startseite | 3 | 5 | 3 | 11 |
| 2 Richtlinien im Uvod | 3 | 4 | 3 | 10 |
| 3 Spiel Grundlauf | 4 | 8 | 4 | 16 |
| 3 Zusatz Herausfordern | 3 | 3 | 2 | 8 |
| 3 Zusatz Gemeinschaftsziel | 1 | 2 | 1 | 4 |
| 4A Gemeinschafts-Chat mit Moderation | 6 | 6 | 5 | 17 |
| 4B Direktnachrichten | 5 | 5 | 4 | 14 |

## Reihenfolge und Weglassbares

Empfohlen: 1a, 1b, 2, 3, 4A, später 4B. Weglassbar ohne Schaden: beide Zusätze zu Lauf 3, Teil 4B, die Startseiten-Neuordnung (Match-Knöpfe gehen auch ohne).

## Prüfungen je Lauf

- Vorher und nachher zählen: echte Profile 1, aktive Kurse 4, Lektionen 18, Fragen in aktiven Lektionen 40, aktive Quizfragen 12.
- Alle bisherigen Rechte- und App-Tests, neue Tests für die neuen Regeln, 375-px-Klicktest. Testkonten `emu-test-<tag>-…@example.com`, Push pausiert und danach wieder an, Testdaten restlos entfernt, das echte Konto emu_live_agentur bekommt weder Nachricht noch Push.
