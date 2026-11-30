Bitte nur planen, noch nichts bauen und nichts veröffentlichen. Ich brauche zuerst einen Plan mit Befund, Umstellungsliste und Credit-Schätzung je Baulauf. Die Freigabe kommt danach als eigene Nachricht, je Baulauf einzeln. Bitte keine Rückfrage als Pause stellen: offene Punkte schreibst du als Fragen in den Plan.

## Ziel

Edin hat die App angemeldet durchgesehen. Sie ist noch nicht so, wie er sie haben will. Sein Bild in seinen Worten:

1. Eine Community-App zeigt auf den ersten Blick keine Märkte.
2. Chat-Funktion.
3. Die Richtlinien sind Bestandteil des Onboardings.
4. Ein Spiel, das man aktiv spielt, mit Highscore.
5. Big-Match-Anfragen und einfache Match-Anfragen.
6. Kampagnen, die EMU selbst hat, und wichtige TikTok-Kampagnen.

Es gilt weiter die Gemeinschaftsregel: Wir sind eine Community, keine Märkte. Der Markt ist ein internes Merkmal, keine Wand und kein sichtbares Etikett.

Der Plan soll vier getrennte Bauläufe beschreiben. Jeder Baulauf muss für sich lauffähig sein und unter 20 Credits bleiben. Wenn ein Baulauf größer wird, teile ihn und sag es im Plan.

## Baulauf 1: Märkte aus dem Blick, Match-Einstieg, Kampagnen sichtbar, Datumsfehler

**Märkte in der Verwaltung entfernen.** Für Mitglieder ist der Markt schon unsichtbar. In der Verwaltung steht er noch:

- `/admin/mitglieder`: Filter „Sva tržišta / BK / DE / UK“ und das Etikett „BK“ an der Zeile.
- `/admin/codes`: Auswahl „Tržište: Iz Backstagea / BK / DE / UK“. Künftig kommt der Markt immer still aus dem Backstage-Abgleich. Schlage vor, was bei „Bez provjere u Backstageu“ intern gesetzt wird.
- `/admin/backstage`: Zeilentext „Backstage: BK“, „Backstage: DE“, „Backstage: UK“ und der Kacheltext mit „Handle i tržište“.
- Ungenutzte Wörterbuch-Schlüssel `admin.nur_eigener_markt*` entfernen.
- Suche selbst nach weiteren Stellen, auch auf Login, Registrierung und im Uvod, und liste sie im Befund.

Die Spalte markt bleibt in der Datenbank. Sie wird weiter für den Backstage-Abgleich und für die Zuordnung der nivo-Kurse gebraucht. Nur die Anzeige fällt weg.

Der Kurstext „S granicama koje važe za tvoju regiju.“ ist echter Akademija-Inhalt. Den änderst du nicht. Nenne nur die Fundstellen solcher Texte, EMU ändert Inhalte selbst.

**Zwei klare Match-Einstiege.** Auf der Startseite ganz oben und auf der Berza stehen zwei große Knöpfe: „Big Match“ und „Običan meč“. Heute gibt es nur ein Formular „Postavi želju“ und auf der Startseite gar keinen Match-Knopf. Schlage vor, wie sich die beiden Anfragen in den Daten unterscheiden, zum Beispiel ein Feld art an match_wuensche, und was beim Big Match zusätzlich abgefragt wird, zum Beispiel Wunschtermin, Gegnerwunsch und Notiz. Big-Match-Anfragen gehen an die Verwaltung unter `/admin/matches` und lösen dort einen Hinweis aus. Die einfache Anfrage bleibt so schlank wie heute.

**Kampagnen sichtbar.** Das Modul Kampanje gibt es. Schlage vor, wie eine laufende Kampagne als Karte oben auf der Startseite steht und wie man eigene EMU-Kampagnen von wichtigen TikTok-Kampagnen unterscheidet, möglichst über das bestehende Feld typ. Lege keine Kampagne an, Inhalte kommen von EMU.

**Reihenfolge der Startseite.** Heute: Akademija-Karte, Begrüßung, Kviz dana, Tipovi, Bingo, Feed. Schlage eine Reihenfolge vor, in der Match-Knöpfe und laufende Kampagne oben stehen und der Rest darunter ruhiger wird. Kein neues Design-System in diesem Lauf.

**Datumsfehler.** In der bosnischen Ansicht erscheint das Kurzdatum als „2026 M11 8“. Bekannte Stellen: Mečevi → Moji, Sezona → Dijamanti „Sedmica 45, 2. do M11 8“, Profil „Član od 2026 M10 20“, `/admin/backstage` „stanje 2026 M11 9“. Tausender stehen in der bosnischen Ansicht mit Komma, „1,260“ und „100,000“, richtig ist der Punkt. Bitte eine zentrale Formatfunktion für Datum und Zahl je Sprache, die nicht von den Sprachdaten des Geräts abhängt, und alle Aufrufe darauf umstellen.

## Baulauf 2: Richtlinien im Onboarding

- Der Uvod unter `/dobrodosli` bekommt einen festen Schritt „Pravila“: die Regeln in Kurzform mit Verweis auf die volle Fassung unter Pravila, dazu eine ausdrückliche Bestätigung. Gespeichert werden Zeitpunkt und Fassung der Regeln am Profil.
- Dazu kommen Pravilnik-Fragen in die Wissensprüfung des Uvod. Nimm die bestehenden Quizfragen mit Thema regeln als Quelle. Erfinde keine Regeln, Zahlen oder Zitate. Wo Text fehlt, steht der Platzhalter [TEXT VON EMU]. Keine Prozentsätze und keine Vergütung in den Texten.
- Rechtstexte: Die deutsche Fassung ist maßgeblich, bs und en sind Übersetzungen.
- Bestehende Konten werden nicht gesperrt. Schlage vor, wie ein Konto ohne Bestätigung behandelt wird, zum Beispiel über die bestehende Karte „Dovrši uvod“. Admin und Manager dürfen nie ausgesperrt werden.
- Bei einer neuen Fassung der Regeln soll eine erneute Bestätigung möglich sein. Beschreibe den Weg, baue ihn nur, wenn er klein ist.
- Der Admin-Reiter „Uvod“ zeigt, wer bestätigt hat.

## Baulauf 3: Spiel mit Highscore

- Ein Spiel, das man aktiv spielt: sofort verständlich, mit einer Hand, 375 px, sprachunabhängig, eine Runde höchstens 1 bis 3 Minuten.
- Schlage zuerst drei Spielideen vor und bewerte sie nach Spaß, Community-Effekt, Aufwand und Betriebsrisiko. Mein Ausgangsvorschlag ist ein Reaktionsspiel von 30 Sekunden. Nenne deine Empfehlung. Gebaut wird genau ein Spiel.
- Highscore: Wochenliste und ewige Bestenliste für die ganze Community. Keine Markt-Teams, keine Markt-Filter.
- Fair Play: keine Geldeinsätze, keine Lootboxen, keine Werbung, keine Käufe.
- Technik: Ergebnisse nur serverseitig über RPC mit Plausibilitätsgrenzen für Dauer und Punkte. Canvas mit requestAnimationFrame. Abbruch und Verbindungsverlust sauber. Ton und Vibration abschaltbar, Standard aus.
- Saisonpunkte: höchstens 50 Punkte je Woche, Quelle igra im bestehenden Check auf punkte.quelle.
- Schätze getrennt als Zusatz: Freunde herausfordern mit Revanche und Push, und ein wöchentliches Gemeinschaftsziel.
- Wo steht das Spiel in der Navigation und auf der Startseite? Es ersetzt nicht Kviz dana, Tipovi und Bingo. Sag im Plan, ob eines davon weichen sollte, damit die Startseite nicht voller wird.

## Baulauf 4: Chat

Schätze zwei Teile getrennt, damit Edin wählen kann:

- **Teil A, Gemeinschafts-Chat:** ein gemeinsamer Raum für alle Mitglieder, über Realtime, Text bis 1.000 Zeichen, zunächst ohne Dateien.
- **Teil B, Direktnachrichten:** nur 1 zu 1, für die ganze Community ohne Marktgrenze.

Für beide Teile gilt:

- Melden und Blockieren sind vom ersten Tag an dabei.
- Moderation durch Manager und Admins für die ganze Community: ausblenden, entfernen, verwarnen, 7 Tage stummschalten. Jede Aktion mit Protokollzeile, Grund und Akteur.
- Die Verwaltung liest Direktnachrichten nur nach einer Meldung und nur die gemeldete Unterhaltung, protokolliert.
- Nachrichten älter als 12 Monate löscht ein Cron-Job.
- Push bei neuer Nachricht, im Profil abschaltbar, gebündelt für den Gemeinschafts-Chat.
- Konto löschen aus dem Admin-Bereich erfasst auch Chat-Nachrichten und Spielrunden.
- Datenschutz und Regeln müssen den Chat abdecken. Die deutsche Fassung liefert EMU, bis dahin Platzhalter [TEXT VON EMU].
- Sag, wo der Chat in der unteren Leiste steht. Heute: Početna, Kampanje, Mečevi, Sezona, Više. Schlage die kleinste Änderung vor, kein Umbau der ganzen Navigation.

## Was bleibt

- Mitglieder-Logik, Punkte, Saison, Akademija-Inhalte, Backstage-Abgleich, Einladungscodes und alle bestehenden Routen bleiben, wie sie sind.
- Alle neuen Tabellen mit RLS, Schreiben nur über RPC, Fehlercodes fest und übersetzt, alle Texte in bs, de und en.
- Nach jedem Baulauf laufen alle bisherigen Tests.

## Echte Konten und Tests

- Es gibt ein echtes Konto: emu_live_agentur, Admin. Tests dürfen echte Konten nicht verändern, ihnen keine Nachrichten und keinen Push schicken und keine ihrer Daten löschen.
- Zähle vor und nach jedem Baulauf: echte Profile, aktive Kurse, Lektionen und Fragen in aktiven Lektionen, aktive Quizfragen. Erwartet heute: 1 Profil, 4 Kurse, 18 Lektionen, 40 Fragen, 12 aktive Quizfragen. Die Zahlen dürfen sich durch den Bau nicht ändern.
- Testdaten nur mit eigenen Testkonten und danach restlos aufräumen.

## Plan bitte mit

1. Befund je Baulauf: was heute da ist, was fehlt, Umstellungsliste mit Dateien und Routen.
2. Nummern der Migrationen je Baulauf, mit dem Hinweis, wo neue Tabellen oder Rechte eine Freigabe auslösen.
3. Die drei Spielideen mit Bewertung und deiner Empfehlung.
4. Annahmen und offene Fragen für Edin, nummeriert, jede mit deinem Vorschlag als Standard.
5. Credit-Schätzung je Baulauf und je Teil, also Lauf 1, Lauf 2, Lauf 3 mit Zusatz getrennt, Lauf 4 Teil A und Teil B getrennt.
6. Reihenfolge, die du empfiehlst, und was man weglassen kann, ohne dass der Rest leidet.
