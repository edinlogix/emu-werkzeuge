# EMU Zajednica, feste Bauregeln

Community-, Match- und Lern-App für die TikTok-LIVE-Creator der EMU Live Agentur (Kufstein, Österreich). Nutzer: Creator (Netzwerkmitglieder), Manager, Admin. Handy zuerst, PWA.

## Leitsatz
- Wir sind eine Gemeinschaft, keine Märkte. Im Vordergrund stehen Turniere und Matches, Kampagnen, Infos, Schulungen und Spaß.
- Der Markt ist ein internes Merkmal für Staff und für den Abgleich mit TikTok Backstage. Er steuert im Hintergrund nur, welche Kampagnen ein Mitglied sieht und welchen Stufenkurs es bekommt. Mitglieder sehen den Markt nirgends und wählen ihn nie.
- Mitglieder sehen aktive Mitglieder, Beiträge, Fragen und Antworten, Ranglisten und Inhalte aller Märkte. Manager verwalten nur ihren Markt (darf_markt_verwalten); das ist eine Staff-Grenze, keine Grenze zwischen Mitgliedern. Admins alles.

## Backend
- Einziges Backend ist Lovable Cloud dieses Projekts. Nie fremde Datenbanken oder externe APIs anbinden.
- Schema als SQL-Migrationen in drizzle/migrations. Neue Tabellen und Spalten nur, wenn der Auftrag sie nennt oder keine Sicht, Spalte oder Berechnung reicht. Jede neue Tabelle mit RLS. Regeln in drizzle/AGENTS.md, Testregeln in scripts/AGENTS.md.
- Rollen nur in user_roles mit has_role(user_id, rolle) als SECURITY DEFINER. Nie Rollen in profiles speichern.
- Jede Aktion mit Rechtefolgen über RPC mit Prüfung. Clients schreiben nie direkt in beitraege, kampagnen, matches, match_wuensche, rangliste_wochen, einladungscodes, user_roles, punkte, schulung_fortschritt.
- Sichten sind security_definer mit Filter ist_aktiv, weil Basistabellen Mitgliedern nur die eigene Zeile erlauben. Umstellung auf security_invoker nur, wenn keine Basistabelle für alle Mitglieder geöffnet werden muss.
- Ein Mitglied mit profiles.aktiv = false liest außer seiner eigenen Profilzeile nichts.
- RPC-Fehler mit festen Codes (zum Beispiel CODE_UNGUELTIG, KEIN_RECHT, EIGENES_KONTO, LETZTER_ADMIN). Der Client übersetzt sie in Klartext.
- Cron-Jobs heißen emu-… und laufen in Europe/Vienna; bei fester Uhrzeit beide UTC-Stunden eintragen, die Funktion prüft die Wiener Zeit selbst.

## Oberfläche
- Sprachen bs (Standard), de, en. Alle Texte über i18n, keine festen Strings im JSX. Keine Gedankenstriche in App-Texten.
- Dark Mode und Light Mode über Tokens, Standard nach Systemeinstellung. Dunkel: Hintergrund #0B0B12. Brand-Pink #FE2C55 nur Hauptaktionen und Logo, nie als Statusfarbe. Cyan #25F4EE nur auf dunklem Grund; im hellen Modus eigene Datenfarben mit Kontrast mindestens 4,5 zu 1. Status: grün ok, gelb Hinweis, rot Fehler.
- Titel Archivo, Text Inter, Handles in Monospace.
- Knöpfe mindestens 44 px, Fokusring sichtbar, 375 px Breite ohne seitliches Scrollen, aria-Labels, WCAG 2.2 AA, Bewegung nur ohne prefers-reduced-motion.
- Tab-Leiste: Start, Zajednica, Mečevi, Akademija, Više. Unter Više: Sezona, Kampanje, Igra, Profil, Pravila, Admin für Staff.
- Logos in public/brand: emu-logo.png nur auf dunklem Grund, emu-badge.png überall.
- Fehlertexte zeigen die Ursache in der Sprache des Nutzers, nie rohe Codes oder englische Supabase-Meldungen.

## Verbote
- Nie nach TikTok-Passwörtern fragen, kein TikTok-Login, keine TikTok-API. Das Handle ist nur Text, klein, ohne @. Mitglieder ändern ihr Handle nie selbst; es muss mit dem Stand in TikTok Backstage übereinstimmen, Korrektur nur durch Staff.
- Das Wort „Tikleap“ darf nirgends vorkommen.
- Keine Diamantenzahlen anderer Mitglieder anzeigen, außer deren Profil hat zahlen_freigabe = true.
- Keine Finanz- oder Vertragsdaten in dieser App. Keine Besucher-Analytics von Drittanbietern.

## Echte Inhalte sind Daten der Agentur
- schulung_kurse, schulung_lektionen, schulung_fragen und quiz_fragen enthalten echte Inhalte: Kurse pocetak, nivo-bk, nivo-de, nivo-uk, sigurno-live und 12 Quizfragen. Diese Zeilen nie löschen oder umschreiben. Deaktivieren oder verschieben nur, wenn der Auftrag es sagt.
- Tests legen nur Testdaten mit Testpräfix an und entfernen nur diese samt Lektionen, Fragen, Fortschritt, Punkten, Dateien und Nachrichten. „Tabellen danach leer“ gilt nur für Testdaten.
- Fortschritt, Punkte, Beiträge und Nachrichten echter Mitglieder nie anfassen. Push während Tests pausieren, danach wieder einschalten.

## Arbeitsweise
- Neuausrichtung 2026 in sieben Schritten, jeder Schritt eine eigene Nachricht: zuerst Plan, dann Freigabe, dann bauen. Nie Code oder Datenbank vor der Freigabe ändern.
- Ausführungsreihenfolge: Schritt 1 Sicherheit, dann Schritt 5 Akademija und Onboarding, dann Schritt 4 Manager-Studio. Die Schritte 2, 3, 6 und 7 erst nach ausdrücklicher Freigabe des Projektinhabers nach dem Rollout. Nichts aus diesen Schritten vorziehen.
- Jeder Plan enthält eine grobe Schätzung in Lovable-Credits, getrennt nach Datenbank, Oberfläche und Tests.
- Bei Widerspruch zwischen Auftrag, diesem Projektwissen und dem Ist-Zustand im Code oder in der Datenbank: nachfragen statt raten, keine Annahme stillschweigend umsetzen.
- Löschkonzept für jede neue Datenart: Was ein Mitglied erzeugt (Beiträge, Dateien, Nachrichten, Gruppen, Events, Spielrunden, Fortschritt), muss mitglied_loeschen mit erfassen, und Aufbewahrungsfristen laufen über einen Cron-Job.
- Jede Migration wartet auf die Freigabe des Projektinhabers.
- Am Ende jedes Schritts kurz auflisten, was gebaut wurde, welche Tests liefen, welche Cron-Jobs laufen, was offen ist.
- Kleine, gezielte Änderungen. Nichts umbauen, was nicht Teil des Auftrags ist. Bestehende Funktionen dürfen nicht kaputtgehen.
