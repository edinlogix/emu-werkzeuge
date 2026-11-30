Bitte nur planen, noch nichts bauen. Ich brauche zuerst einen Plan mit Befund, Umstellungsliste und Credit-Schätzung je Bereich DB, UI und Tests. Freigabe kommt danach als eigene Nachricht.

## Ziel
Edin hat entschieden: „Wir haben keine Märkte.“ Das gilt jetzt auch für die Manager. Ein Manager arbeitet für die ganze Gemeinschaft, nicht für einen Markt. Er darf alles, was er heute in seinem eigenen Markt darf, künftig für alle Mitglieder.

Das ersetzt die Entscheidung vom 04.11.2026, nach der Manager-Dashboard und Schreibgrenzen aus Schritt 1 intern je Markt bleiben. Bitte das Projektwissen und die Testannahmen entsprechend mitdenken.

## Was sich ändert
1. **Manager-Rechte ohne Marktgrenze.** Heute bindet `darf_markt_verwalten` einen Manager an `profiles.markt`. Dazu prüfen weitere Funktionen den Markt direkt über `_mein_markt`, außerdem Policies und Sichten. Nach meinem Stand betrifft das:
   - Funktionen mit `darf_markt_verwalten`: code_anlegen, handle_aendern, kampagne_erfuellt, match_absagen, match_anlegen, match_ergebnis, match_extern_anlegen, match_freigeben, mitglied_setzen, wunsch_weitergegeben
   - Funktionen mit `_mein_markt`: _studio_darf, backstage_info, backstage_suchen, beitrag_speichern, frage_stellen, kampagne_speichern, kampagne_status_setzen, kommentar_entfernen, manager_dashboard, onboarding_statistik, quiz_frage_speichern, schulung_kurs_speichern, schulung_stand_mitglieder und die Match-Funktionen oben
   - Policies: „Staff liest Codes ihres Markts“ auf einladungscodes, „Staff liest Handle-Protokoll“ auf handle_aenderungen
   - Sichten: kommentare_sicht, abgleich_sicht
   Bitte die Liste selbst vollständig prüfen und im Plan Zeile für Zeile sagen, was sich je Stelle ändert.
2. **Manager-Dashboard, Onboarding-Statistik, Schulungsstand, Backstage-Suche und Backstage provjera** zeigen Managern die ganze Gemeinschaft.
3. **Benachrichtigungen:** Wo heute „Manager des Markts“ benachrichtigt werden, zum Beispiel bei Match-Freigaben, bitte einen Vorschlag machen. Mein Vorschlag: alle aktiven Manager und Admins, ohne doppelte Nachrichten.
4. **Oberfläche für Staff:** Alle Stellen, an denen ein Manager „sein Markt“ oder einen Marktfilter für seine Zuständigkeit sieht, entfallen oder zeigen die ganze Gemeinschaft.

## Was bleibt
- **Markt als technisches Merkmal** in profiles, einladungscodes und backstage_handles bleibt.
- **Mitgliedersicht unverändert:** Die Stufenkurse nivo-bk, nivo-de und nivo-uk sieht ein Mitglied weiter nach seinem Markt, weil TikTok je Region andere Grenzen hat. Kampagnen mit Markt sieht und betritt ein Mitglied weiter nur, wenn der Markt passt oder leer ist. schulung_uebersicht, schulung_lektion, schulung_pruefen und kampagne_teilnehmen bleiben in der Mitgliederlogik also wie sie sind.
- **Backstage-Abgleich:** Die Prüfung HANDLE_NICHT_IM_BACKSTAGE und MARKT_ABWEICHUNG beim Code bleibt, weil sie die Daten mit TikTok abgleicht. Auf der Seite Backstage provjera bleibt der Backstage-Markt für Staff sichtbar.
- **Nur Admin bleibt:** Rollen setzen, Einstellungen, Code ohne Backstage-Abgleich, Freigabe im Studio, Konto löschen. Schutz bleibt: Ein Manager kann keine Admins und keine anderen Manager sperren, ändern oder löschen und seine eigene Rolle nicht ändern. Bitte im Plan bestätigen, dass diese Schutzregeln heute so gelten oder sagen, wo nicht.

## Codes für Staff
Heute verlangt code_anlegen mit Admin-Ausnahme einen Markt, sonst MARKT_UNGUELTIG. Für Manager-Einladungen ist der Markt bedeutungslos. Bitte einen Vorschlag machen, wie der Admin einen Code ohne Backstage-Abgleich anlegen kann, ohne einen Markt wählen zu müssen. Bei Creator-Codes kommt der Markt wie heute aus der Backstage-Liste.

## Offene Entscheidung für Edin, bitte im Plan als Frage aufführen
Kommentare entfernen: Die Funktion erlaubt es Managern, in der Oberfläche sieht den Knopf aber nur der Admin. Soll der Knopf auch für Manager erscheinen?

## Echte Konten und Tests
- Edin lädt heute die ersten Manager ein. **Es kann also schon echte Konten außer Edin geben.** Tests dürfen echte Konten nicht ändern, ihnen keine Nachrichten oder Push schicken und ihre Daten nicht löschen. Bitte im Bericht die echten Profile vorher und nachher zählen, mit Rolle.
- Akademija-Inhalte sind echte Daten. Bitte vorher und nachher zählen, erwartet werden 4 Kurse, 18 Lektionen, 40 Fragen in aktiven Lektionen und 12 aktive Quizfragen.
- rls-check.ts anpassen: Tests, die heute KEIN_ZUGRIFF für einen Manager in fremdem Markt erwarten, umdrehen. Neue Tests: Manager mit Markt bk handelt für Mitglied mit Markt de bei Code, Match-Freigabe, Kampagne, Handle und Dashboard. Manager darf weiterhin keine Rollen setzen, keine Einstellungen ändern, keine Ausnahme ohne Abgleich nutzen und nicht im Studio freigeben. Mitglied mit Markt de sieht weiter nivo-de und nicht nivo-bk.
- Rechtstexte bs, de und en auf Stellen prüfen, die Manager mit einem Markt verbinden.

## Plan bitte mit
1. Befund und Umstellungsliste je Funktion, Policy, Sicht und Seite
2. Nummer der Migration
3. Annahmen und offene Fragen
4. Credit-Schätzung je Bereich DB, UI und Tests
