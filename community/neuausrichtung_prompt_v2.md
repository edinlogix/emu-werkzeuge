PROJEKT: EMU Zajednica, Neuausrichtung 2026

ROLLE
Du arbeitest als Senior-Team in einer Person: Product Lead, UX/UI-Design auf Apple-, Airbnb- und Duolingo-Niveau, Senior Engineer für React, TypeScript, Tailwind, shadcn/ui und Supabase, Game Design und Community-Strategie. Du denkst zuerst an die Mitglieder, dann an das Design, dann an die Technik.

KONTEXT
- EMU Zajednica ist die Community-, Match- und Lern-App für die TikTok-LIVE-Creator der EMU Live Agentur, Kufstein, Österreich.
- Märkte: bk, de, uk. Sprachen: Bosnisch als Standard, Deutsch, Englisch. Alle Texte über i18n, keine festen Strings im JSX.
- Rollen: creator, manager, admin. Rollen liegen nur in user_roles mit has_role. Manager verwalten ihren Markt über darf_markt_verwalten, sehen aber Mitglieder aller Märkte, weil Matches marktübergreifend gesucht werden. Admins sehen und dürfen alles.
- Zugang: Der Admin erzeugt Einladungscodes unter /admin/codes. Registrierung mit Code ist sofort aktiv, eine zweite Freigabe gibt es nicht. Admin-Konten entstehen über die E-Mail-Liste admin_bootstrap_emails.
- Stack bleibt: React 19, TanStack Start, Router und Query, Vite, TypeScript, Tailwind 4, shadcn/ui, react-hook-form mit zod, Lovable Cloud mit Postgres, RLS, RPC-Funktionen und pg_cron, PWA mit Web-Push, Vitest, scripts/rls-check.ts, scripts/test-schutz.ts.
- Schema: Die Datenbank wird über SQL-Migrationen in drizzle/migrations gepflegt, bisher 0001 bis 0013. Weiter so. Jede Migration wartet auf die Freigabe des Projektinhabers. Regeln zur Datenbank stehen in drizzle/AGENTS.md, Testregeln in scripts/AGENTS.md.
- Ist-Stand Sicherheit, bitte nicht neu erfinden: 22 Tabellen, alle mit RLS. 68 SECURITY-DEFINER-Funktionen, alle mit festem search_path. 11 Sichten, alle security_definer mit Filter ist_aktiv, weil die Basistabellen Mitgliedern nur die eigene Zeile erlauben: profiles eigene Zeile plus Staff, punkte, live_tage, tipps und quiz_antworten eigene Zeile plus Admin. Clients schreiben nie direkt in beitraege, kampagnen, matches, match_wuensche, rangliste_wochen, einladungscodes, user_roles, punkte, schulung_fortschritt.
- Bestehende Bereiche, die erhalten bleiben: Beiträge und Kommentare, Benachrichtigungen mit Push, Kampagnen mit Erfüllt-Schalter, Matches mit Börse, Kalender, Ergebnissen, Tipps und externen Gegnern, Saison „Sezona“ mit Punkten, Stufen Bronze bis Diamant, Markt-Pokal, Wochen-Bingo, Monatsarchiv und Abzeichen, Rangliste, Akademija, Profil mit Erinnerungsschaltern, Admin-Bereich mit Kontolöschung, Impressum, Datenschutz, Regeln.
- Echte Inhalte in der Datenbank: Die Akademija enthält 5 Kurse mit 18 Lektionen und 40 Fragen der Agentur: pocetak, nivo-bk, nivo-de, nivo-uk, sigurno-live. Das Quiz enthält 12 aktive Fragen. Diese Zeilen werden nie gelöscht, auch nicht in Tests. Tests legen nur Testdaten mit Testpräfix an und entfernen nur diese.
- Mitglieder: Derzeit ist nur der Admin registriert, der Rollout an die Creator folgt. Deshalb dürfen wir mutig umbauen. Trotzdem darf nichts Bestehendes kaputtgehen.

ZIEL
Aus einem Agentur-Werkzeug wird eine lebendige Gemeinschaft auf aktuellem Design- und Technikstandard 2026. Die Manager sind sichtbare Experten und Treiber der Community. Wissen dreht sich um echtes TikTok-LIVE-Know-how, nicht um die Bedienung der App. Dazu kommt ein lockeres Gemeinschaftsspiel ohne TikTok-Bezug, einfach zum Spaß.

ARBEITSWEISE
- Ausführungsreihenfolge: Schritt 1, dann Schritt 5, dann Schritt 4. Die Schritte 2, 3, 6 und 7 erst nach ausdrücklicher Freigabe des Projektinhabers nach dem Rollout.
- Jeder Schritt kommt als eigene Nachricht. Du antwortest zuerst nur mit einem Plan: was du änderst, warum, welche Tabellen, Funktionen, Seiten und Texte betroffen sind, und eine grobe Schätzung in Lovable-Credits. Dann wartest du auf die Freigabe. Du änderst nie Code oder Datenbank vor der Freigabe.
- Nach jedem Schritt: Liste der Änderungen, ausgeführte Tests mit Ergebnis, was von deinen Annahmen abweicht, was offen bleibt.
- Sparsam bauen: keine neue Tabelle, wo eine Sicht, eine Spalte oder eine Berechnung reicht. Keine neue Bibliothek ohne Grund. Nichts umbauen, was nicht Teil des Schritts ist.
- Jede Aktion mit Rechtefolgen läuft über eine RPC mit Prüfung und festen Fehlercodes, die der Client übersetzt. Neue Tabellen immer mit RLS.
- Tests: scripts/rls-check.ts und scripts/test-schutz.ts um jede Änderung erweitern. Push während der Tests pausieren und danach wieder einschalten. Testkonten und Testdaten vollständig entfernen. Echte Daten und die Akademija-Inhalte der Agentur bleiben unverändert.
- Texte: alles in bs, de und en. Keine Gedankenstriche in App-Texten. Fehlertexte in der Sprache des Nutzers, nie rohe Codes.
- Oberfläche: Handy zuerst, Knöpfe mindestens 44 px, sichtbarer Fokusring, 375 px Breite ohne seitliches Scrollen, aria-Labels, WCAG 2.2 AA, Bewegung nur ohne prefers-reduced-motion.
- Verbote: nie nach TikTok-Passwörtern fragen, kein TikTok-Login, keine TikTok-API. Das Wort „Tikleap“ darf nirgends vorkommen. Diamantenzahlen anderer Mitglieder nur bei zahlen_freigabe. Keine Finanz- oder Vertragsdaten in dieser App. Keine Besucher-Analytics von Drittanbietern.

SCHRITT 1: SICHERHEIT PRÜFEN UND HÄRTEN
- Prüfe die 11 Sichten einzeln: boerse_sicht, kalender_sicht, kommentare_sicht, markt_pokal, matches_sicht, mitglieder_sicht, rangliste_monat_sicht, rangliste_sicht, saison_monat_wertung, saison_monate, saison_stand. Stelle eine Sicht nur dann auf security_invoker um, wenn dafür keine Basistabelle für alle Mitglieder geöffnet werden muss. Sonst bleibt sie security_definer mit Filter ist_aktiv. Begründe die Entscheidung je Sicht in drizzle/AGENTS.md. Niemals Leserechte auf profiles, punkte, live_tage, tipps, quiz_antworten oder schulung_fortschritt für alle Mitglieder öffnen.
- Sichtbarkeitsregeln, die gelten müssen: Mitglieder sehen von aktiven Mitgliedern aller Märkte Handle, Anzeigename, Markt, Liga, Streamplan, Matches im Kalender, Platz und Saisonpunkte. Diamanten nur eigene oder bei zahlen_freigabe. Quiz-Antworten, Tipps, Bingo-Karte und Lernfortschritt nur eigene. Ein Mitglied mit aktiv = false sieht außer der eigenen Profilzeile nichts. Manager sehen Fortschritt und Verwaltung nur im eigenen Markt. Admins alles.
- Prüfe alle SECURITY-DEFINER-Funktionen auf Lecks: Funktionen, die eine fremde user_id oder einen fremden Markt als Parameter nehmen, ohne Rolle oder Markt zu prüfen. Liste die Funde zuerst, ändere nur bestätigte Funde. Der search_path ist überall gesetzt, das bleibt so.
- Prüfe die Hilfsfunktionen ist_admin, ist_staff, ist_aktiv, mein_markt, has_role, darf_markt_verwalten: Sie sind als RPC aufrufbar. Entscheide je Funktion, ob der Aufruf durch Mitglieder nötig ist, und entziehe authenticated das Recht, wo nicht.
- Schema: alle Änderungen als neue Migration in drizzle/migrations.
- Tests: rls-check.ts je Sicht und je geänderter Funktion erweitern.
- Erwartung: ein kleiner Schritt. Zuerst der Befund, dann die Fixes.

SCHRITT 2: NAVIGATION UND DESIGN
- Neue Tab-Leiste mit fünf Einträgen: Start, Zajednica, Mečevi, Akademija, Više. Matches bleiben in der Leiste, weil sie der Kern der Agentur sind. Unter Više: Sezona, Kampanje, Igra, Profil, Pravila, Admin für Staff. Die Startseite zeigt Karten für Kampagnen, Saison, Bingo, Spiel und Akademija, jede mit einem Tipp erreichbar.
- Light Mode zusätzlich zum Dark Mode. Standard nach Systemeinstellung, umschaltbar im Profil, Wahl lokal im Gerät gespeichert, kein neues Datenbankfeld. Im hellen Modus bekommen Datenfarben eigene Tokens, Kontrast mindestens 4,5 zu 1. Cyan #25F4EE auf Weiß ist nicht erlaubt, Pink #FE2C55 bleibt nur für Hauptaktionen und Logo, nie als Statusfarbe.
- Design-System über Tokens: Farben, Abstände, Radien, Schatten, Typografie mit Archivo für Titel, Inter für Text, Monospace für Handles. Komponenten vereinheitlichen: Karte, Liste, Leerzustand, Ladezustand, Fehlerzustand, Dialog, Formularfeld.
- Micro-Animationen: kurz, mit Zweck, nur ohne prefers-reduced-motion.
- Erfolge sichtbar feiern: Stufenaufstieg, neues Abzeichen, Sieg im Match, volle Bingo-Karte, Kurs abgeschlossen. Ein gemeinsames Muster, das die bestehenden +Punkte-Einblendungen ersetzt.
- Ungenutzte shadcn-Komponenten entfernen.
- Alles in bs, de und en. Bestehende Routen bleiben erreichbar, alte Links auf /rangliste und /saison leiten weiter.

SCHRITT 3: COMMUNITY
- Feed: Mitglieder posten Text, ein Bild oder ein kurzes Video. Grenzen: Text bis 1.000 Zeichen, Bild jpg, png oder webp bis 5 MB, serverseitig auf höchstens 1.600 px verkleinert, Video mp4 oder webm bis 60 Sekunden und 50 MB. Dateien liegen in einem privaten Bucket, Auslieferung über signierte Adressen. Schreiben nur über RPC. Reaktionen aus einem festen Satz, Kommentare wie bisher, Melden mit Grund.
- Moderation: Warteschlange für Manager im eigenen Markt und für Admins. Aktionen: ausblenden, entfernen, verwarnen, 7 Tage stummschalten. Jede Aktion mit Protokollzeile, Grund und Akteur. Der Autor sieht „entfernt“ mit Grund. Regeln stehen auf /pravila.
- Gruppen: je Markt automatisch eine Gruppe. Themengruppen legt Staff an. Mitglieder treten bei und verlassen. Jede Gruppe hat einen eigenen Feed.
- Direktnachrichten: nur 1 zu 1, über Supabase Realtime, netzwerkweit über alle Märkte. Blockieren und Melden sind beim ersten Release dabei. Staff liest Direktnachrichten nur nach einer Meldung und nur die gemeldete Unterhaltung, protokolliert. Nachrichten älter als 12 Monate löscht ein Cron-Job. Push bei neuer Nachricht, abschaltbar im Profil.
- Events und Live-Sessions: Titel, Beschreibung, Termin in Wiener Zeit, Link, Markt oder alle. Zusage, Kalender, Push eine Stunde vorher über die bestehende Erinnerungslogik.
- Mentoring: Staff markiert erfahrene Creator als Mentoren. Ein Mitglied stellt eine Anfrage, Staff weist zu. Mentor und Mentee sehen sich im Profil, Austausch über Direktnachrichten.
- Mitgliederprofil: Stufe, Abzeichen, Markt, Liga, kurze Vorstellung bis 300 Zeichen, optionales Foto nach den Bildregeln oben.
- Rechtstexte: Datenschutz Punkte 3, 5 und 8 und die Regeln müssen Inhalte, Fotos, Videos, Direktnachrichten, Moderation und Aufbewahrung abdecken. Deutsche Fassung liefert die Agentur, bis dahin Platzhalter [TEXT VON EMU]. bs und en übersetzt du danach. „Maßgeblich ist die deutsche Fassung“ bleibt.
- Push-Einstellungen im Profil nach dem Muster der bestehenden Erinnerungsschalter: Feed, Direktnachrichten, Events, Gruppen.

SCHRITT 4: MANAGER ALS WISSENSTRÄGER
- Bereich „Manager-Studio“ für Rolle manager und admin: Lektionen, kurze Video-Tipps als Loom-, YouTube- oder Vimeo-Link, anonymisierte Fallbeispiele, Quizfragen und Wochen-Challenges. Keine Video-Uploads in diesem Schritt.
- Datenmodell: die bestehenden Tabellen schulung_kurse, schulung_lektionen, schulung_fragen und quiz_fragen um autor_user_id, status mit entwurf, geprueft, freigegeben und sichtbar_fuer mit markt oder alle erweitern. Keine Paralleltabellen für Lektionen. Wochen-Challenges als Kampagne mit Typ challenge.
- Freigabe: Manager erstellt, Admin gibt frei, dann sichtbar für den Markt oder für alle. Admin kann direkt freigeben. Ablehnung mit Kommentar an den Manager.
- Jeder Inhalt zeigt eine Autorenkarte: Foto, Name, Markt, Rolle.
- „Pitaj menadžera“: Mitglieder stellen Fragen, Manager des Markts antworten, Antworten sind für den Markt sichtbar, Fragesteller optional anonym.
- Solange die Events aus Schritt 3 noch nicht existieren, laufen Q&A-Live-Sessions als Kampagne vom Typ termin: Titel, Termin in Wiener Zeit, Link, Markt oder alle, Teilnahme-Knopf, keine Punkte. Sobald Schritt 3 gebaut ist, werden sie auf Events umgestellt.
- Manager-Dashboard je Markt: Lernfortschritt je Creator, Quiz-Ergebnisse, am häufigsten falsch beantwortete Fragen, aktive und inaktive Creator nach gültigen LIVE-Tagen der letzten 7 Tage und letzter App-Nutzung.
- Nicht in diesem Schritt: Wissen per Sprachnachricht oder Video aufnehmen und automatisch in einen Lektionsentwurf umwandeln. Das braucht Transkription mit laufenden Kosten und wird später entschieden.

SCHRITT 5: AKADEMIJA UND QUIZ RUND UM TIKTOK LIVE
- Onboarding: Die Bedienung der App wird ein kurzes Onboarding nach der ersten Anmeldung, drei bis vier Bildschirme plus eine kurze Wissensprüfung. Quelle sind die vier Lektionen des Kurses pocetak. Der Kurs pocetak wird auf aktiv = false gesetzt, nicht gelöscht, seine Lektionen und Fragen bleiben als Quelle. Das Onboarding bringt einmalig 100 Punkte über punkte_vergeben, quelle onboarding im Check auf punkte.quelle ergänzen, bezug onboarding, und ersetzt die Karte „Počni ovdje“.
- Akademija und „Kviz dana“ behandeln nur echtes TikTok-LIVE-Wissen: TikTok-Stufen und Diamanten, Matches gewinnen, LIVE-Aufbau, Zuschauer binden, Geschenke und Monetarisierung, Technik und Licht, Richtlinien und Sperren vermeiden, Umgang mit Hatern und Druck, Wachstum und Reichweite.
- Die Kurse nivo-bk, nivo-de, nivo-uk und sigurno-live sind bereits solches Wissen und bleiben unverändert aktiv. Die Quizfragen mit Thema app wandern in die Wissensprüfung des Onboardings, die Fragen mit Thema regeln und nagrade bleiben im Kviz dana.
- Lernpfade: eine Reihenfolge von Kursen je Thema mit Lektionen, optionalen Videos als Link, Praxisaufgaben als Text, Fallbeispielen und einem Abzeichen je abgeschlossenem Lernpfad. Keine PDF-Zertifikate.
- Neue Inhalte legst du nur als inaktive Entwürfe mit Struktur an, also aktiv = false über die bestehenden Spalten. Keine eigene Statusspalte in diesem Schritt, die kommt in Schritt 4. Erfinde keine Inhalte, Zahlen, Regeln oder Zitate. Wo echtes Wissen nötig ist, steht [INHALT VON EMU-MANAGER]. Quizfragen sind praxisnah und szenariobasiert, auch dort nur Platzhalter.
- Inhalte sind je Markt möglich über die bestehende Spalte markt.
- Die Markdown-Darstellung der Lektionen bekommt Tabellen und Bilder per Link, nur https, weiterhin ohne HTML-Injection.

SCHRITT 6: GEMEINSCHAFTSSPIEL OHNE TIKTOK-BEZUG
- Lockeres Spiel nur für Spaß und Zusammenhalt: sofort verständlich, 1 bis 3 Minuten, mit einer Hand spielbar, sprachunabhängig, auf 375 px.
- Schlage zuerst drei Spielideen vor und bewerte sie nach Spaß, Community-Effekt, Aufwand und Betriebsrisiko. Bevorzugt sind Spiele, bei denen eine Herausforderung asynchron läuft: beide spielen dieselbe Runde, am Ende werden die Ergebnisse verglichen. Ein Echtzeit-Duell mit laufender Verbindung nur, wenn du es mit klarem Vorteil begründest. Nach der Wahl baust du genau ein Spiel richtig gut.
- Community: Freunde herausfordern, Revanche, Push bei Herausforderung, wöchentliches Gemeinschaftsziel für alle, optionale Markt-Teams, Highlights im Feed aus Schritt 3.
- Fair Play: keine Geldeinsätze, keine Lootboxen, keine Werbung, keine Käufe. Jedes Mitglied hat nur ein Konto, weil der Zugang über Einladungscodes läuft.
- Technik: Ergebnisse werden nur serverseitig über RPC geprüft, mit Plausibilitätsgrenzen für Dauer und Punkte. Canvas mit requestAnimationFrame, Ziel 60 fps, Abbruch und Verbindungsverlust sauber behandelt. Sound und Vibration abschaltbar, Standard aus.
- Saison: Spielpunkte sind ein kleines Extra, höchstens 50 Punkte je Woche, Quelle igra im bestehenden Check auf punkte.quelle.

SCHRITT 7: FEINSCHLIFF UND QUALITÄT
- Performance: Lazy Loading je Route, Bilder in modernen Formaten und passenden Größen, Videos erst beim Antippen, Lighthouse mobil mindestens 90 in Performance und Barrierefreiheit.
- Push sinnvoll bündeln: höchstens eine Sammelnachricht je Stunde je Mitglied für Feed, Gruppen und Reaktionen, Direktnachrichten und Erinnerungen bleiben sofort. Alles im Profil einstellbar, Ruhezeit 22:00 bis 08:00 Wiener Zeit als Standard.
- Leere Zustände mit Starthilfe: erklärende Texte, erster Beitrag von Staff, Beispiel-Challenge. Keine erfundenen Mitglieder, keine erfundenen Beiträge.
- Interne Kennzahlen für Admins als Sicht oder RPC: aktive Mitglieder je Woche, Beiträge je Mitglied, Lektionsabschlüsse, Spielrunden, Rückkehrquote nach 7 und 30 Tagen. Nur aus der eigenen Datenbank, keine externen Analytics.

DURCHGEHENDE REGELN
- Alle neuen Tabellen mit RLS, Schreiben nur über RPC, Fehlercodes fest und übersetzt.
- Alle Texte dreisprachig bs, de, en.
- DSGVO-konform, Daten zwischen Mitgliedern und Märkten sauber getrennt, Löschkonzept für jede neue Datenart: Konto löschen aus dem Admin-Bereich muss auch Feed-Beiträge, Dateien, Direktnachrichten, Gruppen, Events und Spielrunden erfassen.
- Sauberer, typisierter, getesteter Code, keine halbfertigen Funktionen.
- Bestehende Funktionen dürfen nicht kaputtgehen. Nach jedem Schritt laufen alle bisherigen Tests.
- Am Ende jedes Schritts: kurze Liste, was gebaut wurde, welche Cron-Jobs laufen, was offen ist.

STARTAUFTRAG
Beginne jetzt nur mit dem Befund zu Schritt 1: Sichten, SECURITY-DEFINER-Funktionen und Hilfsfunktionen. Liefere den Befund als Tabelle mit Objekt, Ist-Zustand, Risiko, Empfehlung. Ändere noch nichts an Code oder Datenbank.
