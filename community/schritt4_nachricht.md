SCHRITT 4: MANAGER ALS WISSENSTRÄGER. Nur Plan, noch nichts bauen.

Ist-Stand nach Schritt 5 (Commit da5c2ee, live):
- Migrationen 0001 bis 0016. Rechteprüfungen 333/333, Vitest 110/110.
- Uvod, Lernpfade (Tabelle lernpfade, schulung_kurse.lernpfad_id), Abzeichen je Pfad und der Datenschutz-Zusatz sind live und mit einem echten Konto auf der Live-App getestet.
- Kontolöschung im Echtbetrieb bestätigt.
- Akademija: 14 Kurse, davon 4 aktiv (nivo-bk, nivo-de, nivo-uk, sigurno-live), pocetak inaktiv als Quelle des Uvod. 9 inaktive Kursentwürfe mit [INHALT VON EMU-MANAGER]. Quiz: 12 echte Fragen, 9 inaktive Platzhalter.

Inhalt von Schritt 4:
- Bereich „Manager-Studio“ für die Rollen manager und admin: Lektionen, kurze Video-Tipps als Loom-, YouTube- oder Vimeo-Link, anonymisierte Fallbeispiele, Quizfragen und Wochen-Challenges. Keine Video-Uploads in diesem Schritt.
- Datenmodell: schulung_kurse, schulung_lektionen, schulung_fragen und quiz_fragen um autor_user_id, status (entwurf, geprueft, freigegeben) und sichtbar_fuer (markt oder alle) erweitern. Keine Paralleltabellen. Wochen-Challenges als Kampagne mit Typ challenge.
- Zu sichtbar_fuer: Die Tabellen haben schon die Spalte markt, null heißt alle. Eine neue Spalte sichtbar_fuer nur, wenn markt nicht reicht, sonst markt weiterverwenden. Bitte im Plan entscheiden und begründen.
- Übergang von aktiv = false aus Schritt 5: Bitte im Plan festlegen, wie status und aktiv zusammenspielen, damit es keine zwei widersprüchlichen Wahrheiten gibt. Die 9 Entwürfe und 9 Platzhalterfragen werden zu status entwurf, die echten aktiven Inhalte zu freigegeben, ohne dass sich ihr Inhalt ändert. Uvod und Lernpfade zeigen weiterhin nur, was für Mitglieder sichtbar ist.
- Freigabe: Manager erstellt, Admin gibt frei, danach sichtbar für den Markt oder für alle. Admin kann direkt freigeben. Ablehnung mit Kommentar an den Manager, mit Benachrichtigung.
- Ein Manager bearbeitet nur eigene Inhalte und nur im eigenen Markt. Freigegebene Inhalte ändert nur der Admin, oder eine Änderung setzt sie zurück auf entwurf. Bitte im Plan entscheiden und begründen.
- Jeder Inhalt zeigt eine Autorenkarte mit Foto, Name, Markt und Rolle. Bestandsinhalte der Agentur ohne Autor zeigen „EMU Live“.
- „Pitaj menadžera“: Mitglieder stellen Fragen, die Manager des Markts antworten, Antworten sind für den Markt sichtbar, der Fragesteller kann optional anonym bleiben. Anonym heißt: für Mitglieder unsichtbar, für Staff sichtbar, wegen der Moderation.
- Q&A-Live-Sessions laufen als Kampagne vom Typ termin: Titel, Termin in Wiener Zeit, Link, Markt oder alle, Teilnahme-Knopf, keine Punkte. Wenn die Events aus Schritt 3 gebaut sind, werden sie auf Events umgestellt.
- Manager-Dashboard je Markt: Lernfortschritt je Creator, Quiz-Ergebnisse, die am häufigsten falsch beantworteten Fragen, aktive und inaktive Creator nach gültigen LIVE-Tagen der letzten 7 Tage und letzter App-Nutzung. Manager sehen nur den eigenen Markt, Admin alle. Keine Diamantenzahlen ohne zahlen_freigabe.
- Letzte App-Nutzung: Wenn dafür ein Zeitstempel je Mitglied gespeichert wird, bitte im Plan sagen, wo und wie er gesetzt wird, und den Datenschutz Punkt 3 um diesen Zeitstempel ergänzen. Mitglieder schreiben ihn nicht selbst.
- Nicht in diesem Schritt: Wissen per Sprachnachricht oder Video aufnehmen und automatisch in Lektionen umwandeln.

Rechte und Sicherheit wie in Schritt 1:
- Alles Schreiben über RPC mit festen, übersetzten Fehlercodes. Nicht-Staff erhalten KEIN_RECHT, Manager in einem fremden Markt KEIN_ZUGRIFF, Admin darf alles.
- Neue Tabellen nur, wo eine Spalte oder Sicht nicht reicht, immer mit RLS. Sichten bleiben security_definer mit Filter ist_aktiv. Interne Hilfsfunktionen bleiben ohne EXECUTE für authenticated und anon.
- Jede neue Datenart (Fragen an Manager, Antworten, Ablehnungskommentare, Teilnahmen) wird von der Kontolöschung im Admin-Bereich mit erfasst. Bei gelöschten Autoren bleibt der Inhalt stehen, mit Autor „EMU Live“, oder er wird entfernt. Bitte entscheiden und begründen.

Nachtrag aus Schritt 5, im selben Lauf:
1. Vitest Markdown: Tabellen werden dargestellt, https-Bilder mit Alt-Text werden angezeigt, http-Bilder werden nicht geladen, HTML wird nicht ausgeführt.
2. Vitest Uvod-Weiterleitung: ohne onboarding_am nach /dobrodosli, mit onboarding_am nicht, Admin nie, nach dem Überspringen keine Schleife. Bitte im Plan sagen, ob die Ausnahme für Admins heute schon im Code steht oder neu dazukommt.
3. Klicktest auf 375 px: /dobrodosli, Akademija mit Lernpfaden und alle neuen Bildschirme aus Schritt 4.

Märkte:
UK und BK sind derselbe Markt. Bis Mai 2025 lief alles über UK, seit Juli 2025 läuft alles über BK. UK bleibt deshalb dauerhaft Testmarkt. Bitte vorschlagen, wie echte Einladungscodes für UK verhindert werden, und bewerten, ob der Kurs nivo-uk inhaltlich noch gilt oder in nivo-bk aufgehen sollte. Nur bewerten, am Kurs nichts ändern.

Tests und Regeln:
- rls-check.ts und test-schutz.ts für jede neue RPC und jede Rollenkombination erweitern (creator, manager eigener Markt, manager fremder Markt, admin, inaktives Mitglied).
- Tests nur mit Test-E-Mail emu-ui-<tag>- oder emu-test-<tag>-…@example.com, Testmarkt UK, Push während der Tests pausiert, danach alles entfernen. Echte Inhalte bleiben unverändert.
- Alle Texte in bs, de und en, keine Gedankenstriche, kein TikTok-Login, keine Finanzdaten, „Tikleap“ nirgends.
- Handy zuerst, 44 px Knöpfe, WCAG 2.2 AA.

Im Plan bitte angeben: betroffene Tabellen, Spalten, Funktionen, Seiten und Texte, Migration 0017, neue Checks, Risiken für echte Daten, offene Annahmen als nummerierte Liste und eine grobe Schätzung in Lovable-Credits, getrennt nach Datenbank, Oberfläche und Tests. Dann auf die Freigabe warten, sie kommt als eigene Nachricht.
