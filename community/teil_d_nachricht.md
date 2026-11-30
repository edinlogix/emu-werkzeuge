TEIL D: externe Matches, Rechtstexte, Korrekturen aus der Prüfung vom 21.10.2026. Teil A bis C nur ergänzen und korrigieren, nichts neu bauen. Alle Texte bs, de, en. Spaltennamen und Funktionsnamen genau wie unten, nichts raten. Keine neuen Abhängigkeiten. Sparsam bleiben: eine Migration, gezielte Codeänderungen, keine Umbauten.

Bestehende Fakten, die du beachten musst:
- Tabellen matches (id, wunsch_id, creator_a, creator_b, termin, runden, status vorgeschlagen/bestaetigt/gespielt/abgesagt, freigegeben_von, freigegeben_am, punkte_a, punkte_b, sieger, notiz, erstellt_am), match_wuensche (id, user_id, runden, volumen_je_runde, termin_wunsch, sprache, hinweis, extern_angefragt, weitergegeben_am, status offen/angenommen/abgelaufen, erstellt_am, gueltig_bis), rangliste_wochen (woche, user_id, platz, diamanten, quelle manuell/import), einstellungen (schluessel, wert), profiles (user_id, handle, anzeigename, markt, liga_stufe, aktiv, sprache, streamplan, zahlen_freigabe).
- Hilfsfunktionen: ist_aktiv(uid), ist_staff(uid), ist_admin(uid), mein_markt(uid), darf_markt_verwalten(uid, markt), fehler(code), benachrichtigen(user_id, art, schluessel, params, link), einstellung_int(schluessel, default), handle_normalisieren(text).
- RPCs: match_anlegen(p_creator_a, p_creator_b, p_termin, p_runden), match_freigeben(p_id), match_absagen(p_id, p_grund), match_ergebnis(p_id, p_punkte_a, p_punkte_b), wunsch_anlegen(...), wunsch_annehmen(p_wunsch_id, p_termin), wunsch_weitergegeben(p_id), rangliste_eintragen(p_woche, p_zeilen, p_quelle), code_anlegen, beitrag_speichern, kampagne_speichern, kampagne_status_setzen.
- Views (security_invoker false, Filter ist_aktiv(auth.uid())): boerse_sicht, matches_sicht, kalender_sicht, rangliste_sicht, rangliste_monat_sicht, kommentare_sicht, mitglieder_sicht.
- Fehlercode für fehlende Rechte ist KEIN_RECHT, für fremden Markt KEIN_ZUGRIFF (beide schon in bs/de/en übersetzt).

A. EXTERNE MATCHES, Gegner außerhalb der Agentur
Hintergrund: Creator setzen beim Wunsch den Schalter „Gegner auch über TikTok suchen“. Der Manager gibt die Liste an den TikTok-Ansprechpartner weiter (/admin/extern). Kommt ein Gegner zurück, trägt der Manager ihn ein. Der Gegner hat kein Konto in der App.

Backend:
1. Tabelle matches: creator_b nullable. Neue Spalten extern_handle text null, extern_markt text null. Check-Constraint: genau eines von creator_b oder extern_handle ist gesetzt. extern_handle wird mit handle_normalisieren gespeichert (klein, ohne @).
2. Neue RPC match_extern_anlegen(p_creator_a uuid, p_extern_handle text, p_extern_markt text, p_termin timestamptz, p_runden integer, p_wunsch_id uuid default null) returns uuid, security definer, search_path public: nur Staff; Manager nur, wenn darf_markt_verwalten(v_uid, mein_markt(p_creator_a)), sonst KEIN_ZUGRIFF. p_creator_a muss ist_aktiv sein (MITGLIED_UNBEKANNT). Handle nach Normalisierung 2 bis 30 Zeichen aus a-z, 0-9, Punkt, Unterstrich, sonst HANDLE_UNGUELTIG (neuer Fehlertext bs/de/en). p_extern_markt Pflicht, 2 bis 10 Zeichen, groß geschrieben gespeichert. Runden und Termin prüfen wie in match_anlegen. Match mit status bestaetigt, freigegeben_von, freigegeben_am anlegen. Ist p_wunsch_id gesetzt: Wunsch muss p_creator_a gehören und status offen haben (WUNSCH_NICHT_OFFEN), wird auf angenommen gesetzt und das Match bekommt wunsch_id. Benachrichtigung an p_creator_a: art match, schluessel match_extern_freigegeben, params handle = externer Handle, termin, link /matches/:id.
3. Alle Match-RPCs müssen creator_b = null sicher behandeln. Achtung: „v_uid not in (v_m.creator_a, v_m.creator_b)“ ergibt mit null unbekannt und die Rechteprüfung greift dann nicht. In match_absagen und match_ergebnis ersetzen durch: v_beteiligt := (v_uid = v_m.creator_a) or (v_m.creator_b is not null and v_uid = v_m.creator_b); if not v_beteiligt and not v_staff then KEIN_RECHT. Benachrichtigungen nur an vorhandene Nutzer (unnest ... where u is not null). Sieger bei extern: punkte_a > punkte_b ergibt creator_a, punkte_b > punkte_a ergibt null; dafür neue Spalte matches.sieger_extern boolean not null default false, die match_ergebnis bei extern und punkte_b > punkte_a auf true setzt.
4. Views kalender_sicht und matches_sicht: handle_b = coalesce(pb.handle, m.extern_handle), anzeigename_b bleibt null bei extern, markt_b = coalesce(pb.markt, m.extern_markt), neue Spalten extern boolean (m.extern_handle is not null) und sieger_extern. Policy auf matches unverändert (creator_b null öffnet sie nicht, weil auth.uid() = null falsch ist).

Oberfläche:
- /admin/extern: je Wunsch Knopf „Gegner eintragen“. Formular: externer Handle (Pflicht, mit oder ohne @), Markt des Gegners (Textfeld mit Vorschlägen RO, HU, BK, DE, UK, TR), Termin (vorbelegt termin_wunsch oder morgen 20:00 Wien), Runden (vorbelegt aus dem Wunsch). Ruft match_extern_anlegen mit p_wunsch_id. Danach Hinweis „Match angelegt, Creator benachrichtigt“, Wunsch verschwindet aus Offen.
- /admin/matches, „Match direkt anlegen“: Schalter „Gegner außerhalb der Agentur“. Dann statt zweitem Handle-Feld mit Suche ein freies Handle-Feld plus Markt. Ruft match_extern_anlegen ohne p_wunsch_id.
- /matches/:id und Karten in Meine und Kalender: externe Gegner als Karte mit „@handle“, Chip „extern · RO“ in Cyan, kein Link auf ein Profil. Ergebnis eintragen darf nur der eigene Creator oder Staff. Bei sieger_extern Text „Gegner hat gewonnen“.
- Benachrichtigungstext match_extern_freigegeben in bs, de, en: „Gegner gefunden: @{handle}, Match am {termin}“.

B. RECHTSTEXTE
/impressum, /datenschutz und /regeln zeigen heute nur den Platzhalter („Kommt in Teil B/C“). Ersetze ihn durch echte Inhalte. Deutsch ist die maßgebliche Fassung und steht unten vollständig. Übersetze sie sinngemäß nach bs und en und setze in bs und en am Ende die Zeile „Maßgeblich ist die deutsche Fassung.“ (bs: „Mjerodavna je njemačka verzija.“, en: „The German version is authoritative.“). Struktur: Überschrift, Zwischenüberschriften fett, Absätze über TextMitLinks, Listen als Listen. Lege die Inhalte als eigene Dateien je Sprache an (zum Beispiel src/inhalte/rechtstexte.bs.ts, .de.ts, .en.ts), nicht ins Wörterbuch. Danach platzhalter.text, admin.teil_c und die Komponente Platzhalter.tsx entfernen, wenn sie nirgends mehr gebraucht werden.

DEUTSCHE FASSUNG /impressum

**Impressum**
Offenlegung gemäß § 5 E-Commerce-Gesetz (ECG) und § 25 Mediengesetz (MedienG).

**Medieninhaber und Diensteanbieter**
EMU Live Agentur
Inhaber: Edin Salkić (Einzelunternehmen)
Unterer Stadtplatz 11/Top 3-9
6330 Kufstein, Österreich

**Kontakt**
Telefon: +43 676 6240912
E-Mail: es@emu-live-agentur.at
Web: emu-live-agentur.at

**Unternehmensgegenstand**
Coaching, Beratung und Management von TikTok-LIVE-Creators sowie Handel mit Waren.

**UID und EORI**
UID-Nr.: ATU82276948
EORI-Nr.: ATEOS1000155697

**Gewerberechtliche Angaben**
Multimedia-Agentur (freies Gewerbe), GISA-Zahl 37791896
Handelsgewerbe mit Ausnahme der reglementierten Handelsgewerbe (freies Gewerbe), GISA-Zahl 36394760
Mitgliedschaft: Wirtschaftskammer Österreich (WK Tirol)
Aufsichtsbehörde: Bezirkshauptmannschaft Kufstein
Es gelten die Vorschriften der Gewerbeordnung (www.ris.bka.gv.at).

**Zweck dieser App**
EMU Zajednica ist die geschlossene Community-App der EMU Live Agentur für Creator des eigenen TikTok LIVE Creator Networks. Der Zugang erfolgt nur mit persönlichem Einladungscode.

**Online-Streitbeilegung**
Die Europäische Kommission stellt eine Plattform zur Online-Streitbeilegung bereit: ec.europa.eu/consumers/odr. Wir sind nicht verpflichtet und nicht bereit, an einem Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.

**Haftung für Inhalte und Links**
Die Inhalte dieser App wurden mit größter Sorgfalt erstellt. Für Richtigkeit, Vollständigkeit und Aktualität kann keine Gewähr übernommen werden. Für Inhalte verlinkter externer Seiten (zum Beispiel TikTok, WhatsApp) ist der jeweilige Anbieter verantwortlich. Beiträge und Kommentare von Mitgliedern geben deren eigene Meinung wieder.

**Urheberrecht**
Die Inhalte dieser App unterliegen dem österreichischen Urheberrecht. Das Logo „EMU Live Agentur“ sowie sämtliche Marken sind Eigentum ihrer jeweiligen Inhaber. TikTok ist eine Marke der TikTok Pte. Ltd.

DEUTSCHE FASSUNG /datenschutz

**Datenschutzerklärung**
Wir nehmen den Schutz deiner personenbezogenen Daten ernst und behandeln sie vertraulich nach der Datenschutz-Grundverordnung (DSGVO) und dem österreichischen Datenschutzgesetz (DSG).

**1. Verantwortlicher**
EMU Live Agentur, Inhaber: Edin Salkić, Unterer Stadtplatz 11/Top 3-9, 6330 Kufstein, Österreich. E-Mail: es@emu-live-agentur.at, Telefon: +43 676 6240912.

**2. Was diese App ist**
EMU Zajednica ist die interne Community-App für Creator, die Mitglied im TikTok LIVE Creator Network der EMU Live Agentur sind. Die Nutzung ist freiwillig und nur mit Einladungscode möglich.

**3. Welche Daten wir verarbeiten**
- Konto: E-Mail-Adresse, Passwort (nur verschlüsselt als Hash gespeichert), gewählte Sprache.
- Profil: TikTok-Handle, Anzeigename, Markt (zum Beispiel BK, DE, UK), Liga-Stufe, dein freiwilliger Streamplan.
- Leistungsdaten: Wochenplatz und Diamanten aus dem Creator-Network-Bericht der Agentur. Deine Diamanten sehen andere Mitglieder nur, wenn du die Zahlen-Freigabe in deinem Profil einschaltest. Standard ist aus.
- Aktivität in der App: Teilnahmen an Kampagnen, Match-Wünsche, Matches und Ergebnisse, Kommentare, Benachrichtigungen samt Lesestatus.
- Push: Wenn du Benachrichtigungen aufs Handy einschaltest, speichern wir die technische Adresse deines Browsers für Web-Push. Das kannst du jederzeit im Profil oder in den Browser-Einstellungen beenden.
- Technisch: Beim Aufruf der App verarbeitet unser Hosting-Dienstleister serverseitig technisch notwendige Daten wie IP-Adresse und Zeitpunkt in Protokollen.

**4. Zwecke und Rechtsgrundlagen**
Betrieb der Community, Organisation von Kampagnen und Matches, Information der Mitglieder: Art. 6 Abs. 1 lit. b DSGVO (Vertragsverhältnis zwischen dir und der Agentur) und Art. 6 Abs. 1 lit. f DSGVO (berechtigtes Interesse an einer funktionierenden Zusammenarbeit im Network). Push-Benachrichtigungen und die Zahlen-Freigabe: Art. 6 Abs. 1 lit. a DSGVO (Einwilligung, jederzeit widerrufbar).

**5. Wer deine Daten sieht**
Mitarbeiterinnen und Mitarbeiter der Agentur (Admin, Manager deines Markts) sehen deine Profil- und Aktivitätsdaten. Andere Mitglieder sehen Handle, Anzeigename, Markt, Liga, Streamplan, deine Matches im Kalender und deinen Platz in der Rangliste. Diamanten sehen sie nur mit deiner Freigabe. Eine Weitergabe an Dritte findet nicht statt, ausgenommen Auftragsverarbeiter (Hosting) und soweit die Zusammenarbeit mit TikTok es erfordert, zum Beispiel wenn du „Gegner auch über TikTok suchen“ wählst: dann geben wir deinen Handle, Runden, Volumen und Wunschtermin an den TikTok-Ansprechpartner der Agentur weiter.

**6. Hosting**
Die App und ihre Datenbank werden bei unserem Hosting-Dienstleister Lovable betrieben (Auftragsverarbeitung nach Art. 28 DSGVO). Push-Nachrichten werden über den Push-Dienst deines Browser-Herstellers zugestellt (zum Beispiel Apple, Google, Mozilla).

**7. Cookies und lokale Speicherung**
Die App setzt keine Tracking- oder Marketing-Cookies ein. Im lokalen Speicher deines Browsers liegen nur technisch notwendige Einträge: deine Anmeldesitzung, die Sprachauswahl und Anzeigeeinstellungen. Es findet keine Analyse deines Nutzungsverhaltens statt.

**8. Speicherdauer**
Deine Daten bleiben gespeichert, solange du Mitglied im Network bist. Nach dem Austritt wird dein Zugang gesperrt; Konto und Profildaten löschen wir auf Anfrage oder spätestens zwölf Monate nach dem Austritt, soweit keine gesetzlichen Aufbewahrungspflichten bestehen. Match- und Kampagnendaten können anonymisiert für die Statistik der Agentur bleiben.

**9. Deine Rechte**
Du hast das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch. Eine Einwilligung kannst du jederzeit mit Wirkung für die Zukunft widerrufen. Schreib dazu an es@emu-live-agentur.at. Du kannst dich außerdem bei der Österreichischen Datenschutzbehörde beschweren: Barichgasse 40–42, 1030 Wien, www.dsb.gv.at.

Stand: Oktober 2026

DEUTSCHE FASSUNG /regeln

**Regeln der EMU Zajednica**
Kurz und klar. Wer hier drin ist, ist Teil des Networks. Diese Regeln schützen dich, die anderen und die Agentur.

1. **Respekt.** Wir reden miteinander wie im Team. Keine Beleidigungen, keine Drohungen, kein Bloßstellen anderer Creator, weder hier noch in LIVEs.
2. **Deine Zugangsdaten gehören dir.** Niemand von EMU fragt dich jemals nach deinem TikTok-Passwort, nach Codes oder nach Geld. Gib Passwörter an niemanden weiter, auch nicht an „Support“ in Nachrichten.
3. **Ehrliches Spiel.** Keine Bots, keine Fake-Konten, keine gekauften Zuschauer, kein Betteln um Geschenke, keine Standbilder statt echtem LIVE. Was TikTok verbietet, ist auch hier verboten. Verstöße treffen das ganze Network.
4. **Matches sind Zusagen.** Wer ein Match annimmt oder freigegeben bekommt, ist pünktlich da. Wenn etwas dazwischenkommt, sag so früh wie möglich ab, über die App.
5. **Ergebnisse ehrlich eintragen.** Punkte so, wie sie waren. Bei Streit entscheidet der Manager.
6. **Interne Zahlen bleiben intern.** Ranglisten, Diamanten anderer, Kampagnenbedingungen und Beiträge sind nur für Mitglieder. Keine Screenshots nach außen.
7. **Kein Abwerben.** Wer andere Creator für fremde Agenturen anspricht, verliert den Zugang.
8. **Sperren.** Bei Verstößen kann die Agentur den Zugang zur App sperren. Beim Austritt aus dem Network endet der Zugang automatisch.

Fragen zu den Regeln beantwortet dein Manager oder der Support unter es@emu-live-agentur.at.

C. RANGLISTE
- Beim Öffnen von /rangliste ist der Reiter „Letzte Woche“ vorgewählt, weil die Zahlen immer für die abgeschlossene Woche kommen. „Diese Woche“ bleibt, Leertext dort: „Die Zahlen für diese Woche kommen am Montag.“
- rangliste_sicht und rangliste_monat_sicht: Spalte p.markt aufnehmen, Filter and p.aktiv ergänzen, neue Spalte zahlen_sichtbar boolean (r.user_id = auth.uid() or p.zahlen_freigabe). In rangliste_monat_sicht Platz je Monat und Markt vergeben (partition by monat, markt), zweites Sortierkriterium handle. Seite /rangliste filtert auf den Markt des angemeldeten Nutzers; Admins bekommen einen Markt-Reiter. In wettbewerb.ts sichtbar aus zahlen_sichtbar lesen, die Zweitabfrage freigaben() entfällt. Neuer Hinweistext rangliste.platz_hinweis bs/de/en: „Platz = dein Platz im TikTok-Netzwerk deines Markts“. Neuer Text rangliste.monat_hinweis: „Der Monat zählt alle Wochen, deren Montag in diesem Monat liegt“; Leerzustand im Monat-Reiter, wenn der erste Montag noch in der Zukunft liegt: „Die erste Woche dieses Monats beginnt am {montag}“.
- rangliste_eintragen: Löschschritt bei p_quelle = 'import' nur „delete ... where woche = p_woche and quelle <> 'manuell'“, und im on conflict manuelle Zeilen nicht überschreiben, wenn p_quelle = 'import' (where rangliste_wochen.quelle <> 'manuell'). Hinweistext admin.rl_ersetzt bs/de/en: „Der Import ersetzt alle Import-Zeilen dieser Woche. Manuelle Zeilen bleiben. Die tägliche Datenbrücke aktualisiert Import-Zeilen erneut.“
- Policy „Staff liest Rangliste roh“ auf rangliste_wochen auf ist_admin(auth.uid()) umstellen (die Admin-Seite ist ohnehin nur für Admins).
- CSV-Parser in rangliste-regeln.ts: Tabulator als drittes Trennzeichen erkennen; bei Komma als Trenner Felder in Anführungszeichen korrekt lesen („“ als Escape); bei Komma-Trenner und mehr als drei Spalten klare Fehlermeldung admin.rl_fehler_spalten bs/de/en: „Zahl mit Tausender-Komma in Anführungszeichen setzen oder Semikolon verwenden“. Hinweis admin.rl_csv_hinweis um „Tabulator (Einfügen aus Excel)“ ergänzen. Platzhalter des Textfelds über neuen Schlüssel admin.rl_csv_beispiel je Sprache (bs: handle;plasman;dijamanti, de: handle;platz;diamanten, en: handle;rank;diamonds, jeweils mit Beispielzeile @anna.live;1;250000).

D. MATCHES, KORREKTUREN
1. Manager-Marktgrenze: in match_freigeben, match_absagen (Staff-Zweig) und match_ergebnis (Korrektur-Zweig) nach der Staff-Prüfung: if not ist_admin(v_uid) and not (darf_markt_verwalten(v_uid, mein_markt(v_m.creator_a)) or (v_m.creator_b is not null and darf_markt_verwalten(v_uid, mein_markt(v_m.creator_b)))) then KEIN_ZUGRIFF. In match_anlegen dieselbe Prüfung gegen p_creator_a und p_creator_b. In matches.$id.tsx die Staff-Aktionen nur zeigen, wenn mindestens ein Creator im eigenen Markt ist (Admin immer). Im Anlegen-Dialog für Manager nur Profile des eigenen Markts anbieten.
2. Wunsch nach Absage: in match_absagen nach dem Update: if v_m.status = 'vorgeschlagen' and v_m.wunsch_id is not null then update match_wuensche set status = case when gueltig_bis >= now() then 'offen' else 'abgelaufen' end where id = v_m.wunsch_id and status = 'angenommen'. Wunschsteller informieren: schluessel wunsch_wieder_offen bs/de/en „Dein Match-Wunsch ist wieder offen“, link /matches (Reiter Meine).
3. Ablehnen statt Absagen: in match_absagen Schlüssel wählen: vorgeschlagen und Aufrufer nicht beteiligt ergibt match_abgelehnt, sonst match_abgesagt. Text match_abgelehnt bs/de/en: „@{handle} hat den Match-Vorschlag abgelehnt“.
4. Ergebnis erst nach Termin: in match_ergebnis vor der Punkteprüfung: if not v_korrektur and v_m.termin > now() then MATCH_NOCH_NICHT_GESPIELT (Text bs/de/en „Das Ergebnis kann erst nach dem Termin eingetragen werden.“). In matches.index.tsx und matches.$id.tsx den Knopf bis zum Termin deaktivieren mit Hinweis analog match.erst_nach_freigabe.
5. Gültigkeit und Wunschtermin: in wunsch_anlegen gueltig_bis = greatest(now() + make_interval(days => einstellung_int('wunsch_gueltig_tage', 14)), coalesce(p_termin_wunsch, now())). In boerse_sicht zusätzlich (termin_wunsch is null or termin_wunsch >= now()); wuensche_ablaufen setzt auch Wünsche mit termin_wunsch < now() auf abgelaufen. Börse-Karte: Restzeit auf den Wunschtermin beziehen, wenn gesetzt.
6. wunsch_annehmen: Manager beider Märkte (Steller und Annehmer) benachrichtigen, zusätzlich alle aktiven Admins.
7. Policy „Aktive lesen offene und eigene Wuensche“ auf match_wuensche: Nicht-Staff liest nur eigene Zeilen (ist_staff(auth.uid()) or (ist_aktiv(auth.uid()) and user_id = auth.uid())). Die Börse läuft über boerse_sicht. Spalte extern_weitergegeben_am nicht anfassen.

E. ZUGANG UND EINSTELLUNGEN
1. Policy „Aktive lesen Einstellungen“ aufteilen: Nicht-Admins lesen nur schluessel in ('app_name','standard_sprache','match_max_runden','wunsch_gueltig_tage'); Admins lesen alle außer intern_%. handle_new_user bleibt unberührt.
2. Gemerkter Einladungscode (konto.ts, code-eingeben.tsx, abmelden.ts): zusammen mit der E-Mail speichern ({ email, code }); automatisch nur einlösen, wenn user.email übereinstimmt; beim Abmelden löschen; bei CODE_UNGUELTIG, CODE_EINGELOEST, CODE_ABGELAUFEN, HANDLE_VERGEBEN den gemerkten Code löschen, Feld bleibt vorausgefüllt.
3. code_anlegen: vor dem Insert prüfen, ob für das Handle schon ein offener gültiger Code existiert (eingeloest_von is null and gueltig_bis >= now()), dann CODE_OFFEN (Text bs/de/en „Für dieses Handle gibt es schon einen offenen Code.“).
4. registrieren.tsx: Code bleibt optional (gewollt, für den Admin-Bootstrap). Untertitel registrieren.untertitel bs/de/en ändern in „Den Einladungscode von deinem Manager kannst du jetzt oder nach der Anmeldung eingeben.“ maxLength an beiden Codefeldern entfernen (Normalisierung und slice(0, 8) begrenzen schon). Texte validierung.code_format und auth.code_hinweis um „ohne 0, O, 1 und I“ ergänzen.
5. Einstellung „Standardsprache“ hat keine Wirkung: Feld aus admin.einstellungen.tsx und aus EINSTELLUNG_SCHLUESSEL entfernen, Schlüssel einst.standard_sprache aus dem Wörterbuch entfernen. Die DB-Zeile bleibt.

F. INHALTE
1. Trigger tg_beitrag_veroeffentlicht: keine doppelte Benachrichtigung nach „Zurück zum Entwurf“ und erneutem Veröffentlichen. Neue Spalte beitraege.benachrichtigt_am timestamptz null; Trigger sendet nur, wenn sie null ist, und setzt sie.
2. Feed: in start.tsx die zusammengeführte Liste nach id deduplizieren (Map über b.id). Cursor-Pagination nicht nötig.
3. TeilnahmeKnopf.tsx: bei status aktiv und heute > ende Hinweis kampagne.anmeldung_geschlossen bs „Prijave su zatvorene.“, de „Die Anmeldung ist geschlossen.“, en „Sign-up is closed.“ statt nichts.
4. benachrichtigungen.tsx: „Alle gelesen“-Knopf am exakten Zähler (ungeleseneQuery) festmachen, nicht an der auf 100 begrenzten Liste.
5. Beiträge und Kampagnen bleiben für alle Manager marktübergreifend (Entscheidung Edin steht aus), nichts ändern.

G. TEXTE
1. einladung.ts: einladung.text in de („Hallo! Wir laden dich in die EMU Zajednica ein. Registriere dich hier: {url} und gib den Code {code} ein.“) und en („Hi! We invite you to the EMU Zajednica. Register here: {url} and enter the code {code}.“). einladungsText(basisUrl, code, markt) nimmt den Markt und leitet die Sprache ab (bk → bs, de → de, uk → en, sonst bs); admin.codes.tsx übergibt code.markt.
2. Pluralformen: match.kommende_zahl, admin.rl_vorschau, admin.rl_gespeichert, glocke.ungelesen, match.gueltigkeit, extern.zeile auf die Doppelpunkt-Form umstellen (zum Beispiel „Mečevi: {anzahl}“, „Redova: {anzahl}“, „Runde: {runden}“), in allen drei Sprachen.
3. Textkorrekturen: profil.push_blockiert bs → „blokirano u pregledniku“; einst.match_max_runden de → „Maximale Runden je Match“; kampagne.preis de → „Gewinn“.
4. error-page.ts: renderErrorPage() im App-Design (Hintergrund #0B0B12, helle Schrift) mit Texten aus dem Wörterbuch in bs, darunter je eine Zeile de und en (fehlerseite.titel, fehlerseite.text, fehlerseite.neu_laden, nav.zur_startseite), lang="bs".

H. PWA UND PUSH
1. __root.tsx: ErrorComponent und NotFoundComponent providerfrei machen: Sprache aus gespeicherteSprache() ?? STANDARD_SPRACHE, Texte über uebersetzen(sprache, ...). Den Layout-Routen _authenticated/route.tsx und _authenticated/_mitglied/route.tsx errorComponent SeitenFehler geben.
2. iOS: in styles.css Klasse .sicherer-oberrand { padding-top: env(safe-area-inset-top); } und auf den Header in _mitglied/route.tsx (Header-Element, nicht das innere h-16-Div) sowie auf den Wurzel-Div von AuthRahmen.tsx setzen; Toaster in __root.tsx offset="calc(env(safe-area-inset-top) + 16px)".
3. push.ts, pushAbonnieren: Reihenfolge 1) pushUnterstuetzt und swErlaubt prüfen (swErlaubt aus pwa.ts exportieren; in der Vorschau Rückgabe „nur_veroeffentlicht“ mit Text bs/de/en „Nur in der veröffentlichten App verfügbar“), 2) sofort Notification.requestPermission(), 3) erst danach VAPID-Schlüssel holen und abonnieren. PushSchalter.tsx holt den Schlüssel schon im useEffect vorab.
4. push-senden.ts: nach Token- und Eingabeprüfung sofort Response.json({ ok: true, angenommen: ids.length }, { status: 202 }) zurückgeben und den Versand danach weiterlaufen lassen (waitUntil des Server-Kontexts, falls verfügbar, sonst nicht awaiten). Abgelaufene Endpunkte (404/410) sofort löschen. Fehlen die VAPID-Schlüssel oder sind sie ungültig: Status 503 mit { ok: false, fehler: "VAPID_FEHLT" } statt 200. In der Trigger-Funktion tg_push_ausloesen timeout_milliseconds auf 60000 erhöhen.
5. Logo-Link im Header der Mitglieder-Shell: min-h-11 ergänzen.

I. QUALITÄT
- Rechte-Tests ergänzen: Manager fremder Markt kann Match nicht freigeben, absagen, korrigieren oder anlegen (KEIN_ZUGRIFF); Fremder kann an externem Match kein Ergebnis setzen (creator_b null); Creator sieht fremde externe Matches nur im Kalender; Ergebnis vor Termin ergibt MATCH_NOCH_NICHT_GESPIELT; Absage eines vorgeschlagenen Matches öffnet den Wunsch wieder; Creator liest einstellungen nur die vier erlaubten Schlüssel; Creator liest match_wuensche nur eigene Zeilen; Import überschreibt manuelle Ranglistenzeilen nicht.
- Ablauftest extern: Wunsch mit extern_angefragt, Manager trägt Gegner ein, Creator bekommt die Benachrichtigung, Ergebnis eintragen, sieger_extern stimmt.
- Bestehende Tests anpassen, die altes Verhalten festschreiben: scripts/rls-check.ts (Ergebnis erst nach Termin) und src/test/teil-b.test.ts (Einladungssprache je Markt). Der Kommentar „immer auf Bosnisch“ in einladung.ts wird ersetzt.
- Am Ende kurz: Migration, neue und geänderte RPCs, Views und Policies, Testergebnis, Annahmen. Keine Spalten oder Tabellen löschen.
