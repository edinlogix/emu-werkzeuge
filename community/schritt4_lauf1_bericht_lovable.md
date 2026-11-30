# Nachtrag Schritt 4, Lauf 1 (Teil A + B), Bericht von Lovable (04.11.2026, Commit 36e6355)

Quelle: Lovable get_message response.summary, Lauf umsg_01m6k3fqh0f99s7bhtnhwbbxgn.

Lauf 1 (Teil A und B, Migration 0019) wurde abgeschlossen. Teil C und D wurden nicht umgesetzt. Die Vormerkung für Lauf 2 zur Sicherung und exakten Wiederherstellung von `backstage_handles` ist im Plan.

**Änderungen:** Autorenkarten ohne Markt wurden in Lektion, Tagesquiz und Kampagne ergänzt. Kampagnen unterstützen Typ, Wiener Termin, HTTPS-Link und passende Anmeldeanzeige. Datenschutztexte in bs/de/en wurden aktualisiert. Teil B macht Tagesquiz, Pitaj und Monatswertung gemeinschaftsweit; `quiz_fragen.markt` bleibt als deprecated bestehen. Beiträge gehen standardmäßig an alle, mit optionaler Regionsbeschränkung. Der Markt-Pokal ist über `pokal_sichtbar = false` ausgeblendet, seine Daten bleiben erhalten.

**Bestandszahlen vor und nach Migration 0019 unverändert:** 4 aktive Kurse, 18 aktive Lektionen, 40 Fragen in aktiven Lektionen und 12 aktive Quizfragen. Jeweils 9 Entwürfe.

**Mitgliedsansichten:** Marktfilter und -anzeigen wurden u. a. in Startseite, Saison/Rangliste, Diamantenansicht, Monatsarchiv, Mitgliederliste, Profil, Pitaj, Autorenkarte und Match-Börse bereinigt. Match-Karte, externe Gegner, Tipp-Karte und Match-Detail blieben unverändert, da dort nur das Land externer Gegner erscheint. Kampagnen und Kurse filtern weiter im Hintergrund.

**Tests:** Rechteprüfung 351/351; App-Tests 120/120; 375-px-Klicktest auf Willkommen, Akademija, Pitaj, Saison/Rangliste, Mitglieder, Profil, Start, Studio sowie Kampagnen- und Beitragseditor ohne Überbreite oder Konsolenfehler. Push wurde während des Tests pausiert und danach wieder eingeschaltet. Testkonten und Testdaten wurden entfernt; echte Inhalte, Quizfragen, Punkte und Admin-Konto blieben laut Vergleich unverändert.

**Abweichungen und offene Punkte:** Die Wochenrangliste zeigt eine gemeinsame Liste, aber importierte Wochenplätze bleiben marktbezogen und können doppelt vorkommen. Manager können eigene Beiträge für alle bearbeiten; Kommentare entfernen weiterhin nur Admins. Eine beim Klicktest an den echten Admin gesendete Testnachricht wurde gelöscht; die Bereinigung wurde dafür erweitert. Echte Agenturtexte erwähnen weiterhin „tvoje tržište“ und wurden nicht geändert. Der Pokal-Schalter ist noch nicht in Administracija verfügbar. Lauf 2 wartet auf separate Freigabe.

**Credits:** ca. 14 — Datenbank 3, Oberfläche 6, Tests 5.