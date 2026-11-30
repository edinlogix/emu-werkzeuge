# Plan-Auftrag an Lovable: Empfehlungsprogramm „Preporuči kreatora“

Stand 16.11.2026. Vorbereitet, NICHT gesendet. Erst Plan, dann Bau nach eigener Freigabe.

**Wartet auf Welle 1** (Quelle: Edin im Chat „3 warten bis Welle 1“, 16.11.2026). Senden erst, wenn Creator aus Welle 1 in der App sind, und dann Edin kurz fragen. Datenschutz-Wortlaut ist freigegeben und kommt mit in diesen Lauf.

Grundlage: `empfehlungsprogramm_entwurf_2026-11-16.md` mit Edins Entscheidungen vom 16.11.2026.

---

## Text für Lovable (Plan-Modus)

Bitte erstelle einen Plan, noch nichts bauen.

**Ziel.** Ein Empfehlungsprogramm „Preporuči kreatora“. Mitglieder empfehlen Freunde, die LIVE gehen wollen. Gezählt wird außerhalb der App im Empfehlungsprogramm von TikTok Backstage. Die App erklärt das Programm, nimmt Anfragen entgegen, zeigt jedem seine eigenen Empfehlungen und vergibt App-Punkte und ein Abzeichen. In der App fließt kein Geld und es gibt kein Formular, in dem Mitglieder fremde Handles eintragen.

**Datenbank, eine ergänzende Migration (nächste freie Nummer)**
1. Tabelle `preporuka_clanovi`: user_id (Schlüssel), status (offen, aufgenommen, abgelehnt, beendet), angefragt_am, geaendert_am, geaendert_von. Ein Mitglied sieht nur die eigene Zeile. Manager und Admin sehen und ändern alle.
2. Tabelle `preporuke`: id, preporucitelj (user_id), handle (klein, ohne @, eindeutig), status (prijavljen, pridruzen, cilj, zavrseno), status_am, erstellt_am, erstellt_von, geaendert_von. Ein Mitglied sieht nur Zeilen, in denen es preporucitelj ist, und nur handle, status, status_am. Anlegen und Ändern nur Manager und Admin.
3. Prüfungen beim Anlegen: preporucitelj hat Status aufgenommen. Handle ist nicht der eigene Handle des preporucitelj. Ein Handle kann nur einmal empfohlen werden.
4. Punkte über Trigger in `punkte`, quelle `preporuka`: 100 Punkte beim Wechsel auf pridruzen, 300 Punkte beim Wechsel auf cilj. Springt der Status direkt auf cilj, gibt es beide. Doppelte Vergabe ist über bezug `preporuka:<id>:pridruzen` und `preporuka:<id>:cilj` ausgeschlossen. Ein späterer Wechsel auf zavrseno nimmt keine Punkte weg.
5. Abzeichen `ambasador` in `meine_saison` über `abzeichen_eintrag('ambasador', Zahl der eigenen Empfehlungen mit Status cilj, 1)`.
6. Hinweise über `benachrichtigen` bei jedem Statuswechsel einer Empfehlung und bei Aufnahme oder Ablehnung der Anfrage. Schlüssel `preporuka:<id>:<status>` und `preporuka_clan:<user_id>:<status>`, Link `/preporuke`. Push nur mit dem Schalter `erinnerung_saison`.
7. Einstellung `preporuke` als jsonb: `{"fuer_alle": false, "cilj_sati": 15, "cilj_dana": 30}`. Admin kann sie in den Einstellungen ändern.
8. RPCs: `preporuke_zahtjev()` legt die eigene Anfrage an. `preporuke_moje()` liefert eigenen Status und eigene Empfehlungen. Für das Team: `preporuke_tim_liste()`, `preporuke_tim_clan(user_id, status)`, `preporuke_tim_unos(preporucitelj, handle, status)`, `preporuke_tim_status(id, status)`.
9. Die Kontolöschung löscht die eigene Zeile in `preporuka_clanovi` und alle `preporuke` mit diesem preporucitelj. Ist der Auftrag „Konto selbst löschen“ schon gebaut, gehört das in `_konto_entfernen`, sonst in `mitglied_loeschen`. Der bestehende Monats-Aufräumjob löscht `preporuke` mit status_am älter als 12 Monate. Kein neuer Cron-Job.

**Oberfläche**
1. Kachel „Preporuči kreatora“ auf der Startseite. Sichtbar, wenn `fuer_alle` an ist oder das Mitglied den Status offen oder aufgenommen hat. Manager und Admin sehen sie immer.
2. Seite `/preporuke` mit Einleitung, drei Schritten, Ziel, Punkten, Regeln und dem Knopf „Želim preporučivati“. Nach der Anfrage zeigt sie den Stand der Anfrage. Wer aufgenommen ist, sieht „Moje preporuke“: je Empfehlung Handle, Status und Datum, sonst nichts.
3. Teamansicht für Manager und Admin im bestehenden Teambereich: offene Anfragen annehmen oder ablehnen, Mitglied direkt aufnehmen, Empfehlung eintragen (Mitglied wählen, Handle, Status), Status ändern. Kein Markt sichtbar.
4. Admin-Einstellungen: Schalter `fuer_alle`, Felder Stunden und Tage für das Ziel.
5. Herkunft „preporuka“ in der Punkteliste der Saison.
6. Texte in bs, de, en, Wortlaut unten. Ziel-Text aus der Einstellung zusammengesetzt.

**Texte (bs maßgeblich für die Seite, de und en sinngemäß)**
- Kachel: „Preporuči kreatora“, Unterzeile „Poznaješ nekoga ko želi ići LIVE?“ / de „Kennst du jemanden, der LIVE gehen will?“ / en “Know someone who wants to go LIVE?”
- Einleitung: „Poznaješ nekoga ko želi ići LIVE na TikToku i trenutno nije ni u jednoj agenciji? Preporuči ga EMU-u.“ / de „Kennst du jemanden, der auf TikTok LIVE gehen will und gerade bei keiner Agentur ist? Empfiehl ihn EMU.“ / en “Know someone who wants to go LIVE on TikTok and is not with any agency right now? Refer them to EMU.”
- Überschrift „Kako ide“ / „So geht’s“ / “How it works”
  1. „Tim te uključi u program preporuka. Tada u TikToku dobijaš svoj link i QR kod za preporuku.“ / „Das Team nimmt dich ins Empfehlungsprogramm auf. Dann bekommst du in TikTok deinen Empfehlungslink und QR-Code.“ / “The team adds you to the referral programme. You then get your referral link and QR code in TikTok.”
  2. „Pošalji link osobi koju poznaješ i koja to želi.“ / „Schick den Link einer Person, die du kennst und die es will.“ / “Send the link to someone you know who wants it.”
  3. „Osoba se prijavljuje preko tvog linka. Kada se pridruži EMU-u, vidiš to ovdje pod „Moje preporuke“.“ / „Die Person meldet sich über deinen Link an. Sobald sie EMU beitritt, siehst du das hier unter „Meine Empfehlungen“.“ / “The person signs up through your link. Once they join EMU, you see it here under “My referrals”.”
- Ziel: „Preporuka je uspješna kada nova osoba u prvih {cilj_dana} dana nakon pridruživanja skupi {cilj_sati} sati LIVE-a.“ / „Eine Empfehlung ist erfolgreich, wenn die neue Person in den ersten {cilj_dana} Tagen nach dem Beitritt {cilj_sati} LIVE-Stunden sammelt.“ / “A referral is successful when the new person collects {cilj_sati} LIVE hours in the first {cilj_dana} days after joining.”
- Punkte: „Za tebe: 100 bodova kada se osoba pridruži i 300 bodova kada dostigne cilj. Za prvu uspješnu preporuku dobijaš značku „Ambasador“.“ / „Für dich: 100 Punkte, wenn die Person beitritt, und 300 Punkte, wenn sie das Ziel erreicht. Für die erste erfolgreiche Empfehlung bekommst du das Abzeichen „Ambasador“.“ / “For you: 100 points when the person joins and 300 points when they reach the goal. Your first successful referral earns you the “Ambasador” badge.”
- Überschrift „Pravila“ / „Regeln“ / “Rules”
  - „Preporučuj samo ljude koje poznaješ i koji to sami žele.“ / „Empfiehl nur Menschen, die du kennst und die es selbst wollen.“ / “Only refer people you know who want it themselves.”
  - „Samo kreatore koji trenutno nisu ni u jednoj agenciji.“ / „Nur Creator, die gerade bei keiner Agentur sind.“ / “Only creators who are not with any agency right now.”
  - „Samo osobe starije od 18 godina.“ / „Nur Personen ab 18 Jahren.“ / “Only people aged 18 or over.”
  - „Nikad ne reklamiraj u tuđim LIVE-ovima i nikad ne govori loše o drugim agencijama.“ / „Wirb nie in fremden LIVEs und sprich nie schlecht über andere Agenturen.“ / “Never advertise in other people's LIVEs and never speak badly about other agencies.”
  - „Nikome ne obećavaj novac ni zaradu.“ / „Versprich niemandem Geld oder Einnahmen.“ / “Never promise anyone money or earnings.”
- Knopf „Želim preporučivati“ / „Ich möchte empfehlen“ / “I want to refer”
- Nach der Anfrage: „Zahtjev je poslan. Tim će ti se javiti.“ / „Anfrage gesendet. Das Team meldet sich.“ / “Request sent. The team will get back to you.”
- Aufgenommen: „Uključen/a si u program. Svoj link nađi u TikToku.“ / „Du bist im Programm. Deinen Link findest du in TikTok.“ / “You are in the programme. Find your link in TikTok.”
- Abgelehnt: „Trenutno te ne možemo uključiti. Pitanja? Javi se svom menadžeru.“ / „Gerade können wir dich nicht aufnehmen. Fragen? Melde dich bei deinem Manager.“ / “We can't add you right now. Questions? Contact your manager.”
- Überschrift „Moje preporuke“ / „Meine Empfehlungen“ / “My referrals”, leer: „Još nemaš preporuka.“ / „Noch keine Empfehlungen.“ / “No referrals yet.”
- Status: „Prijavljen/a“, „Pridružen/a“, „Cilj postignut“, „Završeno“ / „Angemeldet“, „Beigetreten“, „Ziel erreicht“, „Beendet“ / “Signed up”, “Joined”, “Goal reached”, “Ended”
- Abzeichen „Ambasador“, Beschreibung „Tvoja prva preporuka je dostigla cilj.“ / „Deine erste Empfehlung hat das Ziel erreicht.“ / “Your first referral reached the goal.”

**Bewusst nicht**
- Keine Geldbeträge, keine Anteile, keine Diamanten oder LIVE-Stunden der empfohlenen Person, kein Markt.
- Kein Feld, in dem Mitglieder fremde Handles eintragen.
- Keine Änderung an den Pravila.

**Rechtstexte:** Datenschutz-Einfügungen A1 bis A6 wörtlich nach Datei `empfehlungsprogramm_datenschutz_entwurf_2026-11-16.md`, Wortlaut von Edin freigegeben am 16.11.2026. Sonst keine Änderung an den Rechtstexten, `regeln_fassung` bleibt 1.

**Tests:** Vitest für Punkte-Trigger, doppelte Vergabe, Prüfungen beim Anlegen und Sichtbarkeit. Rechtetest nur mit Testkonten, Backstage-Liste nicht leeren, Push nicht pausieren. Klicktest bei 375 px.

**Im Plan bitte angeben:** Credits je Teil (Datenbank, Oberfläche, Tests) und was sich ohne Schaden weglassen lässt.

---

## Später, nicht in diesem Lauf

- Stufe 2: Die Routine liest die Empfehlungsseite in Backstage und setzt den Status selbst.
- Cockpit: `emu.leads.geworben_von` füllen, wenn ein Geworbener als Lead angelegt wird.
