Schritt 5 der Neuausrichtung 2026: Akademija und Quiz rund um TikTok LIVE. Zuerst nur der Plan.

Rahmen: Auftrag „EMU Zajednica, Neuausrichtung 2026“ vom 04.11.2026 und das Projektwissen gelten. Schritt 1 ist abgeschlossen. Dieser Schritt ist der zweite in der Reihenfolge 1, 5, 4. Die Schritte 2, 3, 6 und 7 bleiben gesperrt.

Antworte zuerst nur mit einem Plan: was du änderst, warum, welche Tabellen, Spalten, Funktionen, Sichten, Seiten und Texte betroffen sind, und eine grobe Schätzung in Lovable-Credits, getrennt nach Datenbank, Oberfläche und Tests. Keine Änderung an Code oder Datenbank bis zur Freigabe. Die Freigabe kommt als eigene Nachricht.

SCHRITT 5: AKADEMIJA UND QUIZ RUND UM TIKTOK LIVE
- Onboarding: Die Bedienung der App wird ein kurzes Onboarding nach der ersten Anmeldung, drei bis vier Bildschirme plus eine kurze Wissensprüfung. Quelle sind die vier Lektionen des Kurses pocetak. Der Kurs pocetak wird auf aktiv = false gesetzt, nicht gelöscht, seine Lektionen und Fragen bleiben als Quelle. Das Onboarding bringt einmalig 100 Punkte über punkte_vergeben, quelle onboarding im Check auf punkte.quelle ergänzen, bezug onboarding, und ersetzt die Karte „Počni ovdje“.
- Akademija und „Kviz dana“ behandeln nur echtes TikTok-LIVE-Wissen: TikTok-Stufen und Diamanten, Matches gewinnen, LIVE-Aufbau, Zuschauer binden, Geschenke und Monetarisierung, Technik und Licht, Richtlinien und Sperren vermeiden, Umgang mit Hatern und Druck, Wachstum und Reichweite.
- Die Kurse nivo-bk, nivo-de, nivo-uk und sigurno-live sind bereits solches Wissen und bleiben unverändert aktiv. Die Quizfragen mit Thema app wandern in die Wissensprüfung des Onboardings, die Fragen mit Thema regeln und nagrade bleiben im Kviz dana.
- Lernpfade: eine Reihenfolge von Kursen je Thema mit Lektionen, optionalen Videos als Link, Praxisaufgaben als Text, Fallbeispielen und einem Abzeichen je abgeschlossenem Lernpfad. Keine PDF-Zertifikate.
- Neue Inhalte legst du nur als inaktive Entwürfe mit Struktur an, also aktiv = false über die bestehenden Spalten. Keine eigene Statusspalte in diesem Schritt, die kommt in Schritt 4. Erfinde keine Inhalte, Zahlen, Regeln oder Zitate. Wo echtes Wissen nötig ist, steht [INHALT VON EMU-MANAGER]. Quizfragen sind praxisnah und szenariobasiert, auch dort nur Platzhalter.
- Inhalte sind je Markt möglich über die bestehende Spalte markt.
- Die Markdown-Darstellung der Lektionen bekommt Tabellen und Bilder per Link, nur https, weiterhin ohne HTML-Injection.

Vorgaben für den Plan
- Je Punkt: betroffene Tabellen, Spalten, Funktionen, Sichten, Seiten, Texte.
- Datenmodell für Lernpfade: Vorschlag ist eine Tabelle lernpfade mit titel, beschreibung, markt, reihenfolge, aktiv und eine Spalte schulung_kurse.lernpfad_id. Wenn du eine sparsamere Lösung siehst, begründe sie.
- Onboarding: wie der Stand je Mitglied gespeichert wird, am besten ohne neue Tabelle, zum Beispiel über eine Spalte in profiles oder über schulung_fortschritt; wie die Karte „Počni ovdje“ abgelöst wird; was mit Mitgliedern passiert, die pocetak schon abgeschlossen haben, zum Beispiel der Admin.
- Quizfragen: genaue Liste, welche der 12 Fragen das Thema app haben und ins Onboarding wandern, und wie viele im Kviz dana bleiben. Der Tagessatz braucht weiterhin drei Fragen.
- Abzeichen je Lernpfad: wie es in die bestehende Abzeichenlogik passt.
- Admin: was sich unter /admin/akademija ändert, damit Lernpfade und Onboarding gepflegt werden können.
- Tests: rls-check.ts und Vitest, Push pausieren, Testkonten entfernen, die fünf Kurse mit 18 Lektionen und 40 Fragen und die 12 Quizfragen bleiben unverändert, pocetak wird nur deaktiviert.
- Texte in bs, de und en, keine Gedankenstriche.
