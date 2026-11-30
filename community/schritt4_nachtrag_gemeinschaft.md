Nachtrag zu Schritt 4: Fertigstellung, Gemeinschaftsregel, Anmeldung mit dem Handle und Abgleich mit TikTok Backstage. Zuerst nur ein kurzer Plan, nichts bauen.

Leitsatz des Projektinhabers, gilt ab jetzt für alle Schritte und kommt ins Projektwissen: Wir sind eine Gemeinschaft, keine Märkte. Im Vordergrund stehen Turniere und Matches, Kampagnen, Infos, Schulungen und Spaß. Der Markt ist ein internes Merkmal für Staff und für den Abgleich mit TikTok Backstage. Mitglieder sehen ihn nirgends und wählen ihn nie.

Ist-Stand nach deinem Bericht von 10:30 UTC und meinem Datenbankabgleich: Migration 0018 ist drin, Status und Aktiv sind in allen vier Tabellen konsistent, 4 Kurse, 18 Lektionen, 40 Fragen und 12 Quizfragen aktiv, pocetak archiviert, nur ein Auth-Konto, Push an, 8 Cron-Jobs, kein TESTMARKT. Die Manager-Bearbeitung läuft über die erweiterten Admin-RPCs schulung_kurs_speichern, schulung_lektion_speichern, schulung_frage_speichern, quiz_frage_speichern und kampagne_speichern statt über eigene studio-Funktionen. Das ist in Ordnung und bleibt so.

Antworte mit einem kompakten Plan, höchstens eine Seite: je Teil die betroffenen Tabellen, Spalten, Funktionen, Sichten, Seiten und Texte, Risiken für echte Daten, offene Annahmen als nummerierte Liste und Credits getrennt nach Datenbank, Oberfläche und Tests. Keine Änderung an Code oder Datenbank bis zur Freigabe. Die Freigabe kommt als eigene Nachricht.

TEIL A: SCHRITT 4 FERTIGSTELLEN, bereits freigegeben, im Plan nur bestätigen
1. Autorenkarte in Lektion, Tagesquiz und Kampagne anzeigen. Sie zeigt Name und Rolle, oder „EMU Live“. Kein Markt auf der Karte.
2. Kampagnen-Editor: Felder Typ, Termin in Wiener Zeit und Link, nur https. Liste und Detail zeigen Challenge und Termin, Termine mit Knopf „Prijavi se“ und ohne Punkte.
3. Datenschutz Punkt 3 in bs, de und en: Zeitstempel der letzten Nutzung mit Zweck, sichtbar für Manager und Admin, und die Fragen an Manager. Stand auf das Freigabedatum.
4. Die Abweichung „Tagesquiz je Markt“ wird zurückgenommen, siehe Teil B Punkt 4.

TEIL B: GEMEINSCHAFTSREGEL, neu, Entscheidung des Projektinhabers
Der Markt steuert im Hintergrund nur noch zwei Dinge: welche Kampagnen ein Mitglied sieht und welchen Stufenkurs es bekommt, nivo-bk, nivo-de oder nivo-uk. Beides erscheint ohne Markt-Hinweis, das Mitglied sieht einfach das Passende. Alles andere sieht die ganze Gemeinschaft. Konkret:
1. Markt für Mitglieder nirgends sichtbar: kein Etikett, kein Filter und keine Reiter nach Markt auf Rangliste, Saison, Beiträgen, Mitgliederliste, Profil, Autorenkarte, Kampagnen und Kursen. Keine Markt-Auswahl in Mitglieder-Masken. Die Spalte markt darf in Sichten bleiben, die Oberfläche zeigt sie Mitgliedern nicht. Staff sieht den Markt nur in Administracija, im Studio und im Dashboard. Bitte im Plan auflisten, wo die Oberfläche heute den Markt zeigt.
2. Beiträge: Standard markt null, also alle. Nur im Staff-Editor gibt es die Wahl „Nur für eine Region“. Manager dürfen „alle“ wählen; setzen sie eine Region, dann nur die eigene. Die Lesepolicy auf beitraege und die Sicht kommentare_sicht bleiben, weil null schon alle bedeutet.
3. Manager-Inhalte: Kurse, Lektionen, Video-Tipps, Fallbeispiele und Quizfragen stehen standardmäßig auf „alle“, auch bei Managern. Markt nie Pflicht, kein Fehlercode MARKT_PFLICHT. Manager-Schreibgrenze bleibt wie in Schritt 1: nur eigene Inhalte, und wenn ein Markt gesetzt ist, nur der eigene.
4. Tagesquiz: ein Satz für alle. Die Variante quiz_tagessatz(_datum, _markt) entfällt. Die Spalte quiz_fragen.markt wird entfernt oder bleibt ohne Wirkung, bitte im Plan sagen, was sauberer ist. Fragen mit regionalem Bezug nennen die Region im Text.
5. Pitaj menadžera: Fragen und Antworten sieht die ganze Gemeinschaft, jeder Manager darf antworten und entfernen, Benachrichtigung „neue Frage“ an alle Manager und Admins. Die Spalte manager_fragen.markt bleibt nur als Information. Anonymität unverändert.
6. Monatsrangliste: eine gemeinsame Wertung. saison_monat_wertung ohne Partition nach Markt, saison_monate mit Top 3 gesamt, meine_saison liefert platz_monat statt platz_monat_markt, monat_abschluss_senden ohne Markt im Text. Die Rangliste-Seite zeigt eine Liste, ohne Markt-Reiter und ohne Markt-Etikett. Die Wochenrangliste prüfen und genauso behandeln.
7. Markt-Pokal: nur ausblenden, nicht löschen. Eine Einstellung pokal_sichtbar mit Wert false. Sicht markt_pokal und Daten bleiben. Karte und Seite verschwinden, solange die Einstellung false ist.
8. Autorenkarte zeigt Name und Rolle. Der Datenschutztext spricht von „den Managern“, nicht von „den Managern des Markts“.
9. Manager-Dashboard bleibt je Markt, weil es die Backstage-Verantwortung spiegelt und kein Mitglied es sieht. Admin mit Marktfilter wie geplant. Die Manager-Schreibgrenzen aus Schritt 1 bleiben.
10. Unverändert in der Technik: Kampagnen-Markt und Teilnahme, Stufenkurse, Einladungscodes je Markt, Matches und Börse.

TEIL C: ANMELDUNG MIT DEM HANDLE, neu
1. Das Anmeldefeld heißt „TikTok-Handle oder E-Mail“. Enthält die Eingabe ein @ an anderer Stelle als am Anfang, ist es eine E-Mail und läuft wie bisher. Sonst ist es ein Handle.
2. Handle-Normalisierung überall gleich: Kleinbuchstaben, ein führendes @ wird entfernt, Leerzeichen am Rand entfernt. @Sakilii ist sakilii. Gilt bei Anmeldung, Codes, Registrierung, Staff-Änderung und Backstage-Liste. Die Regel ^[a-z0-9._]{2,24}$ bleibt.
3. Die Anmeldung mit Handle läuft serverseitig: Das Handle wird auf dem Server gegen profiles aufgelöst, die E-Mail verlässt den Server nie, die Antwort an das Gerät enthält nur die Sitzung. Die Fehlermeldung ist immer gleich, egal ob Handle oder Passwort falsch: „Handle oder Passwort stimmt nicht“. Bitte im Plan sagen, ob das als Server-Route wie push-senden oder als Edge Function läuft, und wie die Sitzung sicher ans Gerät kommt.
4. Drossel je Handle und je Gerät: nach 5 Fehlversuchen je Handle 15 Minuten Sperre, unabhängig vom Gerät; je IP ebenfalls begrenzen. Zähler in einer Tabelle mit RLS ohne Client-Rechte, bitte vorschlagen. Eine erfolgreiche Anmeldung setzt den Zähler zurück.
5. Passwort mindestens 10 Zeichen bei Registrierung, Passwortänderung und Zurücksetzen. Wenn die Auth-Einstellung von Lovable Cloud eine Mindestlänge kennt, bitte im Plan nennen, der Projektinhaber setzt sie dann. Bestehende Konten bleiben gültig, bis sie das Passwort ändern.
6. Mitglieder können ihr Handle nicht ändern. Das ist heute schon so, weil es kein Spaltenrecht und keine RPC dafür gibt, und bleibt so. Neu: RPC handle_aendern(p_user_id, p_handle) für Staff, Admin alle, Manager im eigenen Markt, mit Fehlercodes HANDLE_UNGUELTIG, HANDLE_VERGEBEN, KEIN_RECHT, KEIN_ZUGRIFF und der Prüfung aus Teil D. Bedienung im Admin-Bereich Članovi. Alte Handles werden nicht reserviert.
7. Registrierung bleibt mit E-Mail und Code, Passwort zurücksetzen bleibt per E-Mail. Die Seite zum Zurücksetzen nimmt Handle oder E-Mail an, antwortet aber immer gleich, damit niemand Handles abfragen kann.
8. Datenschutz: ein Satz, dass die Anmeldung mit Handle oder E-Mail möglich ist und Fehlversuche kurz gezählt werden.

TEIL D: ABGLEICH DER HANDLES MIT TIKTOK BACKSTAGE, neu
Die Handles in der App müssen mit dem Stand in TikTok Backstage über alle Märkte übereinstimmen. Die Liste kommt von außen: Die Sync-Routine des Projektinhabers ruft heute schon live_tage_eintragen als postgres auf und liefert künftig auch die aktuelle Backstage-Liste. Einladungscodes tragen bereits Handle und Markt, code_einloesen übernimmt das Handle in das Profil. Der Abgleich setzt deshalb beim Code an, nicht beim Mitglied.
1. Tabelle backstage_handles: handle als Primärschlüssel, normalisiert, markt, aktiv boolean, stand timestamptz. RLS an, kein Client-Recht, Lesen nur über Staff-Sicht oder RPC.
2. RPC backstage_handles_setzen(p_zeilen jsonb): ersetzt die Liste vollständig, EXECUTE nur für postgres und service_role wie bei live_tage_eintragen. Ein leerer Aufruf ist ein Fehler, damit die Liste nie versehentlich leer wird.
3. code_anlegen: das Handle muss in backstage_handles stehen und aktiv sein, sonst HANDLE_NICHT_IM_BACKSTAGE. Der Markt des Codes kommt aus der Liste; bitte im Plan vorschlagen, ob p_markt entfällt oder übereinstimmen muss. Admin darf mit p_ohne_abgleich true ausnahmsweise ohne Listeneintrag anlegen, Manager nie. Solange die Tabelle leer ist, prüft code_anlegen nichts, damit nichts bricht, bevor die Routine läuft.
4. handle_aendern aus Teil C prüft ebenfalls gegen die Liste, mit derselben Admin-Ausnahme.
5. Staff-Sicht abgleich_sicht und Seite „Backstage-Abgleich“ unter Administracija: Mitglieder, deren Handle nicht oder nicht mehr in der Liste steht; Backstage-Creator ohne Konto in der App; Mitglieder, deren Markt vom Backstage-Markt abweicht; Stand der Liste. Manager sehen den eigenen Markt, Admin alle.
6. Code-Maske: statt freier Eingabe eine Suche in der Backstage-Liste mit Handle und Markt. Mitglieder sehen davon nichts.
7. Kontolöschung: backstage_handles enthält keine Mitgliederdaten, nur Handles aus Backstage, nichts zu löschen. Datenschutz Punkt 3: ein Satz, dass das Handle mit der Creator-Liste der Agentur abgeglichen wird.

TESTS UND REGELN
- rls-check.ts: alle neuen und geänderten RPCs in fünf Rollen wie geplant. Dazu: Mitglied aus bk sieht eine Antwort aus de; Manager de beantwortet eine Frage aus bk; Monatsrangliste ohne Markt; Pokal unsichtbar bei pokal_sichtbar false; Handle-Anmeldung mit @Handle und Großschreibung; Drossel greift je Handle von zwei Geräten; Mitglied kann sein Handle nicht ändern; Manager im fremden Markt bekommt KEIN_ZUGRIFF bei handle_aendern; Passwort mit 9 Zeichen wird abgelehnt; code_anlegen mit unbekanntem Handle gibt HANDLE_NICHT_IM_BACKSTAGE, mit leerer Liste geht es, Admin-Ausnahme geht, Manager-Ausnahme gibt KEIN_RECHT; Client hat kein EXECUTE auf backstage_handles_setzen.
- Vitest: die zwei aus dem Nachtrag zu Schritt 5, dazu die Eingabe-Weiche Handle oder E-Mail und die Normalisierung.
- Klicktest 375 px: /dobrodosli, Akademija mit Lernpfaden, /studio, /pitaj, Anmeldung mit Handle, Rangliste, Code-Maske mit Suche.
- Testkonten nur emu-ui-<tag>- oder emu-test-<tag>-…@example.com, Testmarkt uk, Test-Handles in backstage_handles nur mit Testpräfix und nur während des Laufs, Push pausieren und danach einschalten, alles entfernen. Echte Inhalte, Quizfragen, Punkte und das Admin-Konto bleiben unverändert.
- Texte in bs, de und en, keine Gedankenstriche, „Tikleap“ nirgends, kein TikTok-Login.

Am Ende des Baus: Liste der Änderungen, Testzahlen, Abweichungen, offene Punkte, Credits je Teil.

Ergänzungen:
- Bau in zwei Läufen nach getrennter Freigabe: Lauf 1 Teil A und B, Lauf 2 Teil C und D. Der Plan deckt alle vier Teile ab.
- Fehlt ein Handle nach einem Sync in backstage_handles, wird das Konto nicht gesperrt oder deaktiviert. Es erscheint nur in der Abgleich-Seite, Staff korrigiert über handle_aendern.
- Die Handle-Anmeldung nutzt serverseitig die normale Supabase-Passwortanmeldung und gibt deren Sitzung zurück, kein eigenes Token-Format.
