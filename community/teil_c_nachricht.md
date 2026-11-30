TEIL C von drei, der letzte Bauabschnitt: Match-Börse, Match-Detail, Kalender, Rangliste und die Admin-Seiten Matches, Extern, Rangliste. Teil A und B unverändert lassen, nur ergänzen. Alle Texte in bs, de, en über i18n. Fehlercodes aus den RPCs weiter als Klartext in der Nutzersprache übersetzen, Rechte-Fehler heißt wie bisher KEIN_RECHT.

BACKEND-ERGÄNZUNGEN, nur diese
1. Spalte match_wuensche.weitergegeben_am timestamptz null. RPC wunsch_weitergegeben(p_id uuid): nur Staff, Manager nur für Wünsche von Mitgliedern ihres Markts über darf_markt_verwalten, setzt weitergegeben_am = now(). Keine weiteren Tabellen oder Spalten.
2. RPC match_ergebnis erweitern: Creator dürfen nur bei status bestaetigt eintragen wie bisher. Staff darf zusätzlich bei status gespielt korrigieren. Bei Korrektur werden beide Creator benachrichtigt (art match, schluessel match_ergebnis_korrigiert, params handle, punkte_a, punkte_b).
3. Views, alle security_invoker = false mit Filter ist_aktiv(auth.uid()), keine Diamanten anderer ohne zahlen_freigabe:
   - boerse_sicht: offene, nicht abgelaufene Wünsche mit handle, anzeigename, liga_stufe, markt des Wunschstellers plus alle Wunschfelder.
   - kalender_sicht: Matches mit status bestaetigt oder gespielt, Felder id, termin, runden, status, creator_a, creator_b, handle_a, anzeigename_a, handle_b, anzeigename_b, markt_a, markt_b. Sichtbar für alle aktiven Mitglieder.
   - matches_sicht: wie kalender_sicht, aber alle Status, nur für Beteiligte und Staff, zusätzlich wunsch_id, freigegeben_von mit Handle, freigegeben_am, punkte_a, punkte_b, sieger, notiz, erstellt_am.
   - rangliste_monat_sicht: je Monat (date_trunc auf woche) und Mitglied Summe der Diamanten über die Wochen, platz nach Summe absteigend, Mitglieder ohne Diamantenwerte darunter nach bestem Wochenplatz. Diamanten-Summe nur bei eigener Zeile oder zahlen_freigabe, sonst null. Platz immer sichtbar.
4. Prüfen, dass match_erinnerungen_senden einen festen schluessel verwendet (zum Beispiel match_erinnerung) und dass tg_push_ausloesen auch für art match feuert.

MATCHES (/matches), Reiter Börse, Meine, Kalender
- Börse: Karten aus boerse_sicht mit Handle, Anzeigename, Liga, Runden, Volumen je Runde (Tausenderpunkt, Diamant-Symbol aus Lucide), Termin oder „flexibel“, Sprache als Chip, Hinweis gekürzt, Rest-Gültigkeit („noch 9 Tage“). Filter Markt, Volumen (bis 100k, 100k bis 300k, über 300k), Sprache. Eigene Wünsche in der Börse mit Chip „Dein Wunsch“ und ohne Annehmen-Knopf.
- „Annehmen“: Dialog mit Terminwahl (vorbelegt mit termin_wunsch, sonst morgen 20:00 Ortszeit), ruft wunsch_annehmen. Danach Hinweis „Match vorgeschlagen, ein Manager gibt frei“ und Sprung auf /matches/:id. Fehler EIGENER_WUNSCH, WUNSCH_NICHT_OFFEN, TERMIN_VERGANGEN als Klartext.
- Knopf „Wunsch stellen“ (Pink, fest unten rechts): Formular mit Runden (1 bis match_max_runden aus einstellungen), Volumen je Runde (Zahlenfeld mit Schnellwahl 100.000, 200.000, 500.000), Termin optional mit Schalter „flexibel“, Sprache bs/de/en/egal, Hinweis bis 500 Zeichen mit Zähler, Schalter „Gegner auch über TikTok suchen“ mit Erklärung „Wir fragen dann zusätzlich außerhalb der Agentur nach einem Gegner“. Ruft wunsch_anlegen. Gültigkeit laut wunsch_gueltig_tage anzeigen.
- Meine: zwei Blöcke. Eigene Wünsche mit Status-Chip (offen, angenommen, zurückgezogen, abgelaufen) und „Zurückziehen“ mit Rückfrage über wunsch_zurueckziehen. Eigene Matches aus matches_sicht mit Gegner, Termin, Runden, Status-Chip, Knöpfe „Ergebnis eintragen“ (nur bei bestaetigt, sonst ausgegraut mit Text „Erst nach Freigabe durch einen Manager“), „Absagen“ mit Grund über match_absagen.
- Kalender: kalender_sicht gruppiert nach Tag, kommende 30 Tage und vergangene 7 Tage, eigene Matches mit Cyan-Rand und Chip „Du“, Reiter-Zahl für kommende Matches. Antippen öffnet /matches/:id, für Nichtbeteiligte nur die Kalenderdaten ohne Detail.

MATCH-DETAIL (/matches/:id)
- Beide Creator als zwei Karten nebeneinander (Handle, Anzeigename, Liga), „gegen“ dazwischen. Termin in Ortszeit mit Wochentag, Runden, Status-Chip.
- Freigabe-Hinweis: „Wartet auf Freigabe durch einen Manager“ oder „Freigegeben von {handle} am {datum}“.
- Ergebnis: Punkte A und B, Sieger hervorgehoben in Cyan, Unentschieden als Text. Formular „Ergebnis eintragen“ für Beteiligte bei bestaetigt über match_ergebnis, der Server bestimmt den Sieger, kein Sieger-Feld im Formular.
- Notiz und Absage-Grund anzeigen.
- Staff sieht zusätzlich: „Freigeben“ (match_freigeben), „Ablehnen“ (match_absagen mit Grund), „Ergebnis korrigieren“ bei gespielt.

RANGLISTE (/rangliste), Reiter Diese Woche, Letzte Woche, Monat
- Woche und Monat aus rangliste_sicht beziehungsweise rangliste_monat_sicht. Liste mit Platz, Handle, Anzeigename, Liga. Diamanten nur wenn der View sie liefert, sonst Schloss-Symbol mit Tooltip „Dieses Mitglied zeigt seine Zahlen nicht“. Plätze 1 bis 3 mit dezenter Cyan-Markierung.
- Eigene Zeile oben fixiert mit Chip „Du“, zusätzlich an ihrer Position in der Liste.
- Reiter-Kopf zeigt die Woche als „KW 43, 20. bis 26. Okt.“ beziehungsweise den Monat.
- Leerer Zustand: „Noch keine Zahlen. Ein Admin trägt sie ein.“ Hinweis unter der Liste: „Deine Diamanten siehst nur du, solange die Zahlen-Freigabe im Profil aus ist.“

ADMIN MATCHES (/admin/matches), Staff
- Reiter Offen: Matches mit status vorgeschlagen, je Zeile beide Handles, Termin, Runden, Knöpfe „Freigeben“ und „Ablehnen“ mit Grund.
- Reiter Alle: Filter Status und Markt, Suche nach Handle, Sortierung nach Termin.
- „Match direkt anlegen“: zwei Handle-Felder mit Suche über die Profile, Termin, Runden, ruft match_anlegen. Fehler GLEICHER_CREATOR, MITGLIED_UNBEKANNT, RUNDEN_UNGUELTIG, TERMIN_VERGANGEN als Klartext.
- Manager sehen nur Matches mit mindestens einem Creator ihres Markts, Admin alle.

ADMIN EXTERN (/admin/extern), Staff
- Liste aller Wünsche mit extern_angefragt = true, Reiter Offen (weitergegeben_am null) und Weitergegeben. Manager nur Wünsche von Mitgliedern ihres Markts, Admin alle, Filter Markt.
- Je Zeile: Handle, Liga, Runden, Volumen je Runde, Termin oder flexibel, Sprache, Hinweis, gültig bis. Knopf „Als weitergegeben markieren“ über wunsch_weitergegeben.
- Knopf „Als Text kopieren“: eine Zeile je Wunsch im Format „@handle, {runden} Runden, {volumen} Diamanten je Runde, {termin oder flexibel}, Sprache {sprache}“, in die Zwischenablage. Danach Rückfrage „Alle kopierten als weitergegeben markieren?“.

ADMIN RANGLISTE (/admin/rangliste), nur Admin
- Wochenwahl nur Montage (Datumsfeld, das auf den Montag der gewählten Woche springt), Anzeige der vorhandenen Zeilen dieser Woche mit Quelle.
- Manuell: Tabelle mit Zeilen Handle (Suche über Profile), Platz, Diamanten optional, Zeilen hinzufügen und entfernen. Speichern ruft rangliste_eintragen mit p_quelle manuell.
- CSV: Datei oder Einfügen aus der Zwischenablage, Spalten handle, platz, diamanten, Trennzeichen Komma oder Semikolon, Kopfzeile optional, Handle mit oder ohne @. Vorschau als Tabelle, unbekannte Handles rot markiert mit Zähler, Speichern gesperrt solange unbekannte Handles da sind, zusätzlich die Server-Antwort ok = false mit Liste unbekannt anzeigen. Deutlicher Hinweis vor dem Speichern: „Der CSV-Import ersetzt alle Zeilen dieser Woche.“ Speichern ruft rangliste_eintragen mit p_quelle import.
- Fehler WOCHE_KEIN_MONTAG, ZEILEN_UNGUELTIG, HANDLE_DOPPELT als Klartext.
- Beschriftung der Quelle: „manuell“ und „Import“, kein Werkzeugname.

BENACHRICHTIGUNGEN
- Texte in bs/de/en für die Schlüssel wunsch_angenommen, wunsch_angenommen_manager, match_freigegeben, match_ergebnis, match_ergebnis_korrigiert, match_abgesagt, match_erinnerung in src/lib/benachrichtigung-text.ts, mit den vorhandenen Params. Links führen auf /matches/:id.

ADMIN-ÜBERSICHT
- Kacheln Matches, Extern und Rangliste werden echt, mit Zahl offener Vorschläge, offener externer Wünsche und der letzten eingetragenen Woche. Platzhalter entfernen.

QUALITÄT UND PRÜFUNG
- Alle Listen mit Lade-, Leer- und Fehlerzustand. 375 px ohne seitliches Scrollen, Knöpfe 44 px, Fokusring sichtbar. Pink nur für Hauptaktionen, Cyan für Status und Hervorhebung.
- Rechte-Tests erweitern: Creator kann fremde Matches nicht lesen (außer über kalender_sicht), kann matches, match_wuensche, rangliste_wochen nicht direkt schreiben, sieht fremde Diamanten ohne zahlen_freigabe weder in rangliste_sicht noch in rangliste_monat_sicht noch per direkter Tabellenabfrage. Eigenen Wunsch annehmen liefert EIGENER_WUNSCH. Ergebnis vor Freigabe liefert NICHT_BESTAETIGT. Manager erreicht /admin/rangliste nicht.
- Ablauf-Test mit drei temporären Konten (zwei Creator, ein Manager): Wunsch stellen, annehmen, freigeben, Ergebnis eintragen, jede Stufe erzeugt die richtigen Benachrichtigungen, Sieger kommt vom Server. CSV mit unbekanntem Handle wird in der Vorschau markiert und nicht gespeichert. Testkonten danach löschen.
- Am Ende kurz auflisten: alle neuen Seiten mit ihren RPCs und Views, die Backend-Ergänzungen als Migration, Testergebnis, offene Annahmen.
