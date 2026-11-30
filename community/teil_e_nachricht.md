Teil E: Saison-Spiel „Sezona“ und neue Startseite

Ziel: Die App soll jeden Tag einen Grund zum Öffnen geben. Creator sammeln Punkte für Wissen, Tipps, Matches, Kampagnen und gültige LIVE-Tage. Punkte hängen nie an Diamanten, damit auch kleine Creator vorne mitspielen. Bitte alles in den drei Sprachen bs, de und en, bs ist Standard. In Texten keine Gedankenstriche. Gestaltung wie bisher, also dunkel, Pink als Akzent, Cyan für Daten, Archivo und Inter, die vorhandenen Tokens aus styles.css. Am Handy muss alles mit einer Hand bedienbar sein, Knöpfe mindestens 44 px.

A DATENBANK
Bitte eine Migration. Neue Tabellen mit RLS, Schreibrechte nur über SECURITY DEFINER-Funktionen mit festem search_path, Fehlercodes im bisherigen Stil.

A1 punkte
- Spalten: id, user_id, quelle, punkte, bezug, erstellt_am.
- quelle ist einer dieser Werte: quiz, quiz_bonus, tipp, match, match_sieg, kampagne, live_tag, admin.
- bezug ist ein eindeutiger Schlüssel je Ereignis, z. B. quiz:2026-10-22:17, tipp:<match_id>, live:2026-10-21.
- unique (user_id, bezug), damit nichts doppelt gezählt wird.
- Mitglieder lesen nur ihre eigenen Zeilen, Admins alle.
- Niemand schreibt direkt. Es gibt eine interne Funktion punkte_vergeben(user_id, quelle, punkte, bezug) mit on conflict do nothing. Ausführrecht nicht für anon und authenticated.

A2 Stufen und Monat
- Die Stufen hängen an der Summe aller Punkte, sie bleiben also für immer:
  - Bronze ab 0
  - Silber ab 500
  - Gold ab 2.000
  - Platin ab 5.000
  - Diamant ab 10.000
- Gewertet wird jeden Monat, Monat in Europe/Vienna: Punkte im laufenden Monat, Platz im eigenen Markt.
- Sicht saison_stand: user_id, handle, anzeigename, markt, punkte_gesamt, punkte_monat, stufe, platz_monat_markt. Nur aktive Mitglieder. Sichtbar für alle Mitglieder, wie rangliste_sicht.
- Sicht markt_pokal: markt, punkte_monat, mitglieder_mit_punkten.
- RPC meine_saison(). Sie liefert:
  - die eigenen Werte aus saison_stand;
  - Punkte bis zur nächsten Stufe;
  - die Serie, also aufeinanderfolgende Tage bis heute oder gestern mit mindestens einem Punkte-Ereignis außer admin;
  - die Abzeichen.
- Abzeichen werden berechnet, nicht gespeichert:
  - prvi_kviz: erstes Quiz beantwortet
  - kviz_majstor: 30 richtige Antworten
  - prvi_tip: erster richtiger Tipp
  - prorok: 10 richtige Tipps
  - prvi_mec: erstes gespieltes Match
  - deset_live: 10 gültige LIVE-Tage in einem Monat
  - serija_7: Serie von 7 Tagen
  - serija_30: Serie von 30 Tagen
  - Je Abzeichen: Schlüssel, erreicht ja oder nein, Fortschritt als Zahl und Ziel.
- Einstellungen, vom Admin bearbeitbar, mit Vorgabe „Bald bekannt“ in drei Sprachen:
  - saison_preis_text: Preis für Platz 1 im Monat je Markt
  - team_preis_text: Preis für den Markt mit den meisten Punkten

A3 Quiz
- Tabelle quiz_fragen: id, thema, frage, antworten, richtig, erklaerung, aktiv, erstellt_am.
  - frage ist jsonb mit bs, de und en.
  - antworten ist jsonb mit je einer Liste von 3 Antworten für bs, de und en.
  - richtig ist der Index 0 bis 2.
  - erklaerung ist jsonb mit bs, de und en.
- Mitglieder lesen quiz_fragen nicht direkt, sonst sähen sie die Lösung. Nur Admins lesen und schreiben.
- Tabelle quiz_antworten: user_id, datum, frage_id, antwort, richtig, erstellt_am. Primärschlüssel (user_id, datum, frage_id). Mitglieder lesen nur eigene.
- RPC quiz_heute():
  - liefert die 3 Fragen des Tages ohne Lösung, mit der eigenen Antwort, falls schon gegeben;
  - Tag in Europe/Vienna, die Auswahl ist für alle gleich und fest, z. B. order by md5(datum || id) unter den aktiven Fragen;
  - gibt es weniger als 3 aktive Fragen, liefert sie so viele wie da sind.
- RPC quiz_antworten(frage_id, antwort):
  - nur für eine Frage aus dem heutigen Satz, nur einmal;
  - gibt richtig, den Index der richtigen Antwort und die Erklärung zurück;
  - vergibt +10 bei richtig, bezug quiz:<datum>:<frage_id>;
  - sind alle Fragen des Tages richtig, zusätzlich +20, bezug quizbonus:<datum>.
- Bitte die 12 Startfragen am Ende dieser Nachricht als Daten einspielen.

A4 Tipps auf Matches
- Tabelle tipps: match_id, user_id, tipp ('a' oder 'b'), erstellt_am. Primärschlüssel (match_id, user_id).
- RPC tipp_abgeben(match_id, tipp). Erlaubt nur, wenn alle diese Bedingungen gelten:
  - Status bestaetigt;
  - termin liegt in der Zukunft;
  - der Tippende ist nicht selbst Teilnehmer;
  - der Tippende ist aktives Mitglied.
  Bei externen Matches ist a unser Creator und b der externe Gegner. Ändern bis zum Termin erlaubt, danach gesperrt.
- Sicht oder RPC tipp_stand(match_id): Anzahl der Tipps und Anteil für a in Prozent, dazu der eigene Tipp. Die Anteile erst zeigen, wenn man selbst getippt hat oder der Termin vorbei ist.
- Wenn ein Ergebnis eingetragen wird, bitte im bestehenden match_ergebnis oder per Trigger beim Wechsel auf gespielt:
  - jeder richtige Tipp +50, bezug tipp:<match_id>;
  - jeder interne Teilnehmer +100, bezug match:<match_id>;
  - der Sieger zusätzlich +50, bezug sieg:<match_id>.
  Bei externen Matches bekommt nur unser Creator diese Punkte. Wird ein Ergebnis korrigiert, die Sieg- und Tipp-Punkte dieses Matches neu berechnen: alte Zeilen mit diesem bezug löschen, neu vergeben.

A5 Kampagnen
- Neue Spalte kampagnen_teilnahmen.erfuellt_am, nullable.
- Admin-RPC kampagne_erfuellt(kampagne_id, user_id, erfuellt boolean). Setzt oder löscht erfuellt_am und vergibt oder entfernt +100, bezug kampagne:<kampagne_id>.

A6 LIVE-Tage aus dem EMU-Cockpit
- Tabelle live_tage: user_id, tag, gueltig, live_minuten, matches, neue_fans, aktive_fans, aktualisiert_am. Primärschlüssel (user_id, tag). Keine Diamanten.
- Mitglieder lesen nur eigene Zeilen, Admins alle.
- RPC live_tage_eintragen(p_zeilen jsonb):
  - Eingabe ist eine Liste mit handle, tag, gueltig, live_minuten, matches, neue_fans und aktive_fans.
  - Zuordnung über lower(profiles.handle), nur aktive Profile.
  - Schreibt per Upsert und gibt eingetragen und unbekannte_handles zurück.
  - Ausführrecht nur für service_role und postgres, nicht für anon und authenticated. Ich rufe sie täglich aus unserer Datenbrücke auf.
- Trigger: Wenn gueltig true ist, +20 vergeben, bezug live:<tag>. Wird ein Tag nachträglich ungültig, die Punkte dieses bezug wieder löschen.

B STARTSEITE /start NEU
Reihenfolge von oben nach unten:
1. Saison-Karte, das Herzstück.
   - Inhalt: „Zdravo <Anzeigename>“, Stufen-Abzeichen mit Farbe je Stufe, Fortschrittsbalken zur nächsten Stufe mit „noch X bis Gold“.
   - Drei kleine Werte: Punkte diesen Monat, Platz im Markt, Serie mit Flammen-Symbol.
   - Dazu Abzeichen x von 8.
   - Tippen führt zu /saison.
   - Steigt die Stufe, beim nächsten Öffnen einmal eine kurze Feier-Animation. Bei prefers-reduced-motion ohne Bewegung.
2. Kviz dana.
   - Drei Fragen nacheinander, je drei Antwortknöpfe.
   - Nach dem Tippen sofort grün oder rot, die richtige Antwort markiert, die Erklärung darunter und „+10“ als kurze Einblendung.
   - Nach der dritten Frage das Ergebnis, bei 3 von 3 „+20 Bonus“.
   - Ist alles beantwortet, zeigt die Karte das Ergebnis und „Sutra nova pitanja“.
3. Tipp-Karte.
   - Die nächsten bis zu 3 bestätigten Matches mit Termin, Avataren oder Initialen und Handles.
   - Zwei Knöpfe „Tip <Handle A>“ und „Tip <Handle B>“, danach der Anteilsbalken.
   - Gibt es kein Match, ein freundlicher Hinweis mit Link zur Match-Börse.
4. Aktive Kampagne, falls eine läuft: kurze Karte mit Titel, Enddatum und Teilnahme-Knopf, so wie bisher auf /kampagnen.
5. Pokal der Märkte.
   - BK, DE und UK mit Punkten des Monats als Balken, der eigene Markt hervorgehoben.
   - Darunter team_preis_text klein.
6. Darunter wie bisher der Feed mit Beiträgen.

Leere Zustände und Ladezustände bitte überall. Fehlertexte wie bisher über die Fehlercodes.

C NEUE SEITE /saison
- Der Menüpunkt „Rangliste“ in der unteren Navigation heißt jetzt „Sezona“, Symbol Trophy. Er führt auf /saison.
- Die Seite hat zwei Reiter:
  - „Bodovi“ ist neu.
  - „Dijamanti“ ist die bisherige Rangliste unverändert, mit Woche, Vormonat und Monat.
  - /rangliste leitet auf /saison mit Reiter Dijamanti um.
- Inhalt im Reiter Bodovi:
  1. Eigene Saison-Karte groß.
  2. Stufenleiter mit allen 5 Stufen, die eigene markiert.
  3. Monatsrangliste nach Punkten im eigenen Markt. Top 20 und, falls man nicht dabei ist, der eigene Platz darunter. Darüber saison_preis_text.
  4. Pokal der Märkte.
  5. Abzeichen-Gitter: 8 Felder, erreichte farbig, offene grau mit Fortschritt wie 4 von 10.
  6. „So bekommst du Punkte“ als Liste:
     - Quiz richtig +10, alle drei +20
     - Tipp richtig +50
     - Match gespielt +100, Sieg +50
     - Kampagne erfüllt +100
     - gültiger LIVE-Tag laut TikTok +20
     Dazu der Hinweis „LIVE-Tage kommen einmal täglich aus Backstage, jeweils für den Vortag“.

D ADMIN
- /admin/quiz:
  - Liste der Fragen mit Thema, aktiv-Schalter und Anzahl Antworten bzw. Anteil richtig.
  - Formular zum Anlegen und Bearbeiten: Frage, 3 Antworten, richtige Antwort und Erklärung.
  - bs ist Pflicht. Für de und en ist das Feld leer erlaubt, dann wird bs angezeigt.
- Kampagnen-Admin, Teilnehmerliste: Schalter „Erfüllt“ je Teilnehmer, ruft kampagne_erfuellt auf.
- Admin-Übersicht: neue Kachel „Punkte heute“ mit Summe und Anzahl aktiver Spieler.
- Einstellungen: Felder für saison_preis_text und team_preis_text in drei Sprachen.

E TESTS
- Rechte-Check erweitern:
  - Ein Mitglied liest quiz_fragen nicht.
  - Ein Mitglied schreibt nicht in punkte, live_tage und tipps.
  - Ein Mitglied kann live_tage_eintragen nicht aufrufen.
  - Ein Mitglied tippt nicht auf ein eigenes Match.
  - Ein Mitglied tippt nicht nach dem Termin.
  - Eine zweite Quiz-Antwort auf dieselbe Frage wird abgelehnt.
- Vitest für die Stufen-Berechnung und die Serie.
- Ablauf-Test mit Testkonten: Quiz, Tipp, Ergebnis, Punkte, Korrektur des Ergebnisses.
- Wichtig: Testkonten danach vollständig löschen, samt Punkten, Tipps und Benachrichtigungen. Niemals echte Konten verwenden und keine Benachrichtigungen an echte Admins erzeugen.

F STARTFRAGEN FÜR DAS QUIZ
Die Antwort mit * ist richtig. Thema in Klammern.

1 (regeln)
bs: Smiješ li u LIVE-u prikazivati statičnu sliku ili video u petlji? | Da, ako je kvalitetno | *Ne, to se smatra lažnim LIVE-om | Samo noću | Erklärung: Statična slika i snimak u petlji krše pravila za LIVE i mogu umanjiti nagrade.
de: Darfst du im LIVE ein Standbild oder ein Video in Schleife zeigen? | Ja, wenn es gut aussieht | *Nein, das gilt als unechtes LIVE | Nur nachts | Erklärung: Standbild und Schleife verstoßen gegen die LIVE-Regeln und können Rewards kürzen.
en: May you show a still image or a looping video in your LIVE? | Yes, if it looks good | *No, it counts as fake LIVE | Only at night | Explanation: Still images and loops break the LIVE rules and can reduce rewards.

2 (regeln)
bs: Od koje godine smiješ ići LIVE i primati poklone? | 16 | *18 | 21 | Erklärung: Za LIVE i poklone na TikToku moraš imati najmanje 18 godina.
de: Ab welchem Alter darfst du LIVE gehen und Geschenke bekommen? | 16 | *18 | 21 | Erklärung: Für LIVE und Geschenke auf TikTok musst du mindestens 18 Jahre alt sein.
en: From what age may you go LIVE and receive gifts? | 16 | *18 | 21 | Explanation: You must be at least 18 for LIVE and gifts on TikTok.

3 (nagrade)
bs: Šta broji nova misija Content Engagement? | Broj pratilaca | *Aktivne članove Fan Cluba | Broj videa | Erklärung: Nova sedmična misija broji aktivne članove tvog Fan Cluba. Zato se isplati njegovati Fan Club.
de: Was zählt die neue Content-Engagement-Mission? | Die Zahl der Follower | *Aktive Fan-Club-Mitglieder | Die Zahl der Videos | Erklärung: Die neue Wochenmission zählt aktive Mitglieder deines Fan Clubs. Fan-Club-Pflege lohnt sich.
en: What does the new Content Engagement mission count? | Number of followers | *Active Fan Club members | Number of videos | Explanation: The new weekly mission counts active members of your Fan Club. Caring for it pays off.

4 (nagrade)
bs: Od koliko minuta se LIVE dan računa kao važeći? | 10 minuta | *25 minuta | 60 minuta | Erklärung: Za Scaled LIVE Rewards važeći LIVE dan počinje od 25 minuta.
de: Ab wie vielen Minuten zählt ein LIVE-Tag als gültig? | 10 Minuten | *25 Minuten | 60 Minuten | Erklärung: Für Scaled LIVE Rewards zählt ein LIVE-Tag ab 25 Minuten.
en: From how many minutes does a LIVE day count as valid? | 10 minutes | *25 minutes | 60 minutes | Explanation: For Scaled LIVE Rewards a LIVE day counts from 25 minutes.

5 (regeln)
bs: Ko je odgovoran za goste u tvom LIVE-u s više gostiju? | Svaki gost za sebe | *Ti kao domaćin | TikTok | Erklärung: Domaćin odgovara za ono što gosti rade u njegovom LIVE-u.
de: Wer haftet für die Gäste in deinem Multi-Gast-LIVE? | Jeder Gast für sich | *Du als Host | TikTok | Erklärung: Der Host haftet für das, was Gäste in seinem LIVE tun.
en: Who is responsible for guests in your multi-guest LIVE? | Each guest for themselves | *You as the host | TikTok | Explanation: The host is responsible for what guests do in their LIVE.

6 (regeln)
bs: Smiješ li u LIVE-u moliti za novac ili vršiti pritisak za poklone? | Da, ako je za dobar cilj | *Ne, to krši pravila | Samo u matchu | Erklärung: Prošnja i emocionalni pritisak krše pravila i mogu dovesti do kazne.
de: Darfst du im LIVE um Geld bitten oder Druck für Geschenke machen? | Ja, für einen guten Zweck | *Nein, das verstößt gegen die Regeln | Nur im Match | Erklärung: Betteln und emotionaler Druck verstoßen gegen die Regeln und können bestraft werden.
en: May you beg for money or pressure viewers for gifts in your LIVE? | Yes, for a good cause | *No, it breaks the rules | Only in a match | Explanation: Begging and emotional pressure break the rules and can be penalised.

7 (nagrade)
bs: Koliko dugo možeš uložiti prigovor na umanjenje nagrada? | 7 dana | 30 dana | *180 dana | Erklärung: Prigovor je moguć do 180 dana, preko detalja transakcije.
de: Wie lange kannst du gegen eine Kürzung der Rewards Einspruch einlegen? | 7 Tage | 30 Tage | *180 Tage | Erklärung: Ein Einspruch ist bis 180 Tage möglich, über die Transaktionsdetails.
en: How long can you appeal a reward reduction? | 7 days | 30 days | *180 days | Explanation: You can appeal for up to 180 days via the transaction details.

8 (nagrade)
bs: Računaju li se LIVE-ovi u kojima si samo gost za Per-LIVE misije? | Da | *Ne, broje se samo LIVE-ovi koje sam/a vodiš | Samo vikendom | Erklärung: Za misije se broje samo LIVE-ovi koje sam/a hostaš.
de: Zählen LIVEs, in denen du nur Gast bist, für die Per-LIVE-Missionen? | Ja | *Nein, nur selbst gehostete LIVEs zählen | Nur am Wochenende | Erklärung: Für die Missionen zählen nur LIVEs, die du selbst hostest.
en: Do LIVEs where you are only a guest count for Per-LIVE missions? | Yes | *No, only LIVEs you host count | Only on weekends | Explanation: Only LIVEs you host yourself count for the missions.

9 (nagrade)
bs: Do koliko posto LIVE nagrada mogu donijeti Scaled LIVE Rewards? | 13 % | *53 % | 100 % | Erklärung: Do 40 % kroz Per-LIVE misije i do 13 % kroz sedmične misije, ukupno do 53 %.
de: Bis zu wie viel Prozent der LIVE-Rewards bringen Scaled LIVE Rewards? | 13 % | *53 % | 100 % | Erklärung: Bis 40 % über Per-LIVE-Missionen und bis 13 % über Wochenmissionen, zusammen bis 53 %.
en: Up to what share of LIVE rewards can Scaled LIVE Rewards bring? | 13 % | *53 % | 100 % | Explanation: Up to 40 % from Per-LIVE missions and up to 13 % from weekly missions, 53 % in total.

10 (nagrade)
bs: Kada se ocjenjuju sedmične misije? | Svaki dan | *Ponedjeljkom za prethodnu sedmicu | Na kraju mjeseca | Erklärung: Sedmične misije se obračunavaju ponedjeljkom za prošlu sedmicu.
de: Wann werden die Wochenmissionen ausgewertet? | Jeden Tag | *Montags für die Vorwoche | Am Monatsende | Erklärung: Die Wochenmissionen werden montags für die Vorwoche abgerechnet.
en: When are the weekly missions evaluated? | Every day | *On Mondays for the previous week | At the end of the month | Explanation: Weekly missions are settled on Mondays for the previous week.

11 (aplikacija)
bs: Kako u EMU Zajednici dolaziš do matcha? | Pišem bilo kome u DM | *Postavim želju za match na berzi | Čekam da me TikTok pozove | Erklärung: Na berzi matcheva postaviš želju, a tim ti pronađe partnera.
de: Wie kommst du in EMU Zajednica zu einem Match? | Ich schreibe irgendwem per DM | *Ich stelle einen Match-Wunsch in die Börse | Ich warte auf TikTok | Erklärung: In der Match-Börse stellst du einen Wunsch, das Team findet einen Partner.
en: How do you get a match in EMU Zajednica? | I DM anyone | *I post a match request on the board | I wait for TikTok | Explanation: You post a request on the match board and the team finds a partner.

12 (aplikacija)
bs: Za šta u Sezoni dobijaš najviše bodova? | Tačan odgovor u kvizu | *Odigran match | Važeći LIVE dan | Erklärung: Odigran match donosi 100 bodova, pobjeda još 50.
de: Wofür gibt es in der Saison die meisten Punkte? | Richtige Quiz-Antwort | *Gespieltes Match | Gültiger LIVE-Tag | Erklärung: Ein gespieltes Match bringt 100 Punkte, ein Sieg weitere 50.
en: What earns the most points in the Season? | A correct quiz answer | *A played match | A valid LIVE day | Explanation: A played match brings 100 points, a win another 50.

Bitte die roadmap.md um Teil E ergänzen. Die Migration wartet wie immer auf Edins Freigabe. Danach bitte alles in einem Durchgang fertig bauen und am Ende kurz auflisten, was gebaut wurde und was offen ist.
