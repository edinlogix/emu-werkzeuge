# Schritt 4: Manager als Wissensträger (Plan)

Plan-Karte von Lovable, 04.11.2026 11:04, Nachricht aimsg_01m6k06893eegs87rwj8ce38pp. Unverändert übernommen.

## Vorab: zwei Abweichungen zum genannten Ist-Stand
- **Migrationsnummer:** Es gibt schon `0017_schritt5_rechte_anon.sql`. Damit nimmt Schritt 5 nicht nur 0016 ein. In 0017 wurde neuen Schritt-5-RPCs das EXECUTE-Recht für anon entzogen. Schritt 4 wird deshalb **Migration 0018**, nicht 0017.
- **Admin-Ausnahme beim Uvod:** Die gibt es im Code noch nicht. `zumOnboarding` prüft heute nur `onboarding_am`, den Pfad, „übersprungen“ und „in dieser Sitzung gezeigt“. Für Admins wurde `onboarding_am` nur in der Datenbank gesetzt. Die Ausnahme für Admins (und Manager, siehe Annahme 9) kommt neu dazu.

## 1. Entscheidungen

**markt statt sichtbar_fuer.** `markt` (null heißt alle) deckt „Markt oder alle“ vollständig ab. Eine zweite Spalte würde zwei Wahrheiten erzeugen. Darum kommt keine Spalte `sichtbar_fuer`, und das Studio zeigt `markt` als „Sichtbar für“.

**status und aktiv.** `status` (entwurf, geprueft, freigegeben, abgelehnt) wird die einzige Wahrheit für die Sichtbarkeit. `aktiv` bleibt als abgeleitete Spalte erhalten. Nur ein Trigger setzt sie, auf `aktiv = (status = 'freigegeben')`, und nur dort wird sie geschrieben. So arbeiten alle bestehenden Filter (Übersicht, Lektion, Lernpfade, Uvod, Tagesquiz) unverändert weiter. Ein Admin-Schalter „deaktivieren“ setzt den Status auf `entwurf` zurück.
- Ausnahme `pocetak`: Der Kurs soll inaktiv bleiben, aber Quelle des Uvod sein. Er bekommt den neuen Status `archiviert` (inaktiv, Inhalt unverändert), und der Uvod liest seine Lektionen wie bisher.
- Übernahme der Daten: Was heute aktiv ist, wird `freigegeben`. Die 9 Entwürfe und 9 Platzhalterfragen werden `entwurf`, `pocetak` wird `archiviert`. Lektionen und Fragen erben den Status ihres Kurses, und die 12 echten Quizfragen werden `freigegeben`. Kein Text wird geändert.

**Bearbeiten nach der Freigabe.** Ein Manager darf freigegebene Inhalte ändern. Die Änderung setzt den Inhalt dann zurück auf `entwurf`, und er ist nicht mehr sichtbar, bis der Admin ihn erneut freigibt. Der Admin ändert ohne Statuswechsel.
Begründung: Mitglieder sehen nie etwas Ungeprüftes, und Manager bleiben trotzdem selbstständig. Es gibt keine Versionskopie, weil Paralleltabellen ausgeschlossen sind.

**Gelöschte Autoren.** Der Inhalt bleibt stehen, `autor_user_id` wird null, und die Autorenkarte zeigt „EMU Live“. Begründung: Lektionen sind Wissen der Agentur, und Lernfortschritt und Punkte anderer hängen daran. Fragen an Manager, die das gelöschte Mitglied gestellt hat, werden gelöscht. Seine Antworten als Manager bleiben, mit „EMU Live“ als Autor, damit die Fragen anderer beantwortet bleiben. Ablehnungskommentare an ihn werden gelöscht.

## 2. Datenbank (Migration 0018)

**Neue Spalten**
- `schulung_kurse`, `schulung_lektionen`, `schulung_fragen`, `quiz_fragen`: `autor_user_id uuid null`, `status text not null default 'entwurf'` (check auf die 5 Werte), `pruef_kommentar text null`, `geprueft_von uuid null`, `geprueft_am timestamptz null`.
- `schulung_lektionen`: `art text not null default 'lektion'` (lektion, video_tipp, fallbeispiel). Video-Tipps nutzen die vorhandene Prüfung von `video_url` (Loom, YouTube, Vimeo).
- `kampagnen`: `typ text not null default 'kampagne'` (kampagne, challenge, termin), `termin timestamptz null`, `link text null` (nur https).
- `profiles`: `zuletzt_aktiv_am timestamptz null`. Nur der Server setzt diesen Wert. Mitglieder bekommen kein Spaltenrecht.

**Neue Tabelle (eine Spalte reicht hier nicht)**
- `manager_fragen`: id, user_id, markt, text, anonym, status (offen, beantwortet, entfernt), antwort_text, antwort_von, beantwortet_am, erstellt_am. Frage und Antwort liegen in einer Zeile, weil es eine Antwort je Frage gibt. RLS ist an, Mitglieder haben keine Rechte auf der Basistabelle, Lesen geht nur über eine Sicht und alles Schreiben über RPC.

**Neue Sichten (owner-rights, Filter `ist_aktiv(auth.uid())`)**
- `manager_fragen_sicht`: zeigt beantwortete Fragen des eigenen Markts und die eigenen offenen Fragen. Bei `anonym` werden Fragesteller-ID und Handle für Nicht-Staff auf null gesetzt.
- `autoren_sicht`: user_id, Anzeigename, Handle, Markt und Rolle für Staff-Autoren.
- **Foto:** Profile haben kein Foto. Siehe Annahme 1.

**Neue RPCs (SECURITY DEFINER, fester search_path, nur authenticated)**
- `studio_kurs_speichern`, `studio_lektion_speichern`, `studio_frage_speichern`, `studio_quiz_speichern`: Manager arbeiten nur mit eigenen Inhalten im eigenen Markt, mit Markt nie null. Sonst kommt `KEIN_ZUGRIFF`, für Nicht-Staff `KEIN_RECHT`. Ein Manager setzt den Status nie selbst über `geprueft` hinaus.
- `studio_einreichen(art, id)`: entwurf wird zu geprueft (zur Prüfung eingereicht).
- `studio_pruefen(art, id, entscheidung, kommentar)`: nur für Admins. `freigegeben` oder `abgelehnt`, eine Ablehnung braucht einen Kommentar und benachrichtigt den Autor. Eine direkte Freigabe aus dem Entwurf ist erlaubt.
- Die bestehenden Admin-RPCs (`schulung_kurs_speichern` usw.) bleiben in ihrer Signatur. Ihr Aktiv-Schalter wird intern auf den Status abgebildet.
- `kampagne_speichern_typ` (neu, um die alte Signatur nicht zu brechen): legt typ, termin und link fest. Termine geben keine Punkte, `kampagne_erfuellt` lehnt sie mit `TYP_OHNE_PUNKTE` ab.
- `frage_stellen(text, anonym)`, `frage_beantworten(id, text)` (Manager eigener Markt, Admin alle), `frage_entfernen(id)` (Staff, Marktgrenze).
- `manager_dashboard(p_markt)`: liefert je Creator den Lernfortschritt, die Quizquote, gültige LIVE-Tage der letzten 7 Tage und `zuletzt_aktiv_am`, dazu die 10 am häufigsten falsch beantworteten Fragen. Es gibt keine Diamanten. Manager sehen nur den eigenen Markt, sonst `KEIN_ZUGRIFF`.
- `aktivitaet_melden()`: setzt `zuletzt_aktiv_am = now()` für `auth.uid()`, höchstens einmal je Stunde. Das Mitglieder-Tor ruft sie beim Laden auf. Das Mitglied gibt keinen Wert vor, darum schreibt es den Wert nicht selbst.
- Neue Benachrichtigungen: Inhalt abgelehnt, Inhalt freigegeben, neue Frage (an die Manager des Markts), Frage beantwortet. Alle laufen über `benachrichtigen` mit `schluessel`.

**Neue Fehlercodes:** `STATUS_UNGUELTIG`, `KOMMENTAR_FEHLT`, `NICHT_AUTOR`, `TYP_OHNE_PUNKTE`, `FRAGE_UNBEKANNT`, `MARKT_PFLICHT`, `TESTMARKT` (siehe Märkte).

**Kontolöschung:** `mitglied_loeschen` wird erweitert. Es löscht die eigenen `manager_fragen` und Ablehnungskommentare an das Mitglied, setzt `antwort_von` und `autor_user_id` auf null, und Teilnahmen an Challenges und Terminen fallen wie bisher über `kampagnen_teilnahmen`.

**Datenschutz Punkt 3:** In bs, de und en kommen zwei Ergänzungen dazu: der Zeitstempel der letzten Nutzung (wofür er dient und wer ihn sieht, nämlich die Manager des Markts) und die Fragen an Manager. Der Stand wird auf das Freigabedatum gesetzt.

## 3. Oberfläche
- `/studio` (nur Staff, unter „Više“): Reiter Lektionen, Video-Tipps, Fallbeispiele, Quiz, Challenges, Termine und „Na provjeri“ (Prüfliste nur für Admins). Die Editoren nutzen `KursEditor`/`AdminTeile` weiter, mit einem Status-Chip.
- `/studio/dashboard`: Marktfilter nur für Admins.
- `AutorKarte` in der Lektion, im Kurs, bei Quizerklärungen und in Antworten. Sie zeigt Initialen-Avatar, Name, Markt und Rolle, oder „EMU Live“.
- `/pitaj`: ein Formular mit dem Schalter „Anonym“, eine Liste der Antworten des Markts und eine Staff-Ansicht für offene Fragen.
- Kampagnenliste und -detail: Abzeichen für Challenge und Termin. Termine zeigen die Wiener Zeit, den Link und den Knopf „Prijavi se“.
- Alle Texte kommen ins Wörterbuch (bs, de, en), Fehler in `fehler.ts`.

## 4. Märkte UK und BK
- **UK als Testmarkt:** Eine neue Einstellung `testmaerkte = ["uk"]` (nur Wert, keine neue Spalte) sperrt `code_anlegen` für UK mit `TESTMARKT`. Ausgenommen sind Codes mit Testpräfix, die nur das Testskript anlegt. Die Admin-Maske blendet UK aus. Bestehende UK-Mitglieder bleiben unverändert.
- **nivo-uk, nur Bewertung:** Wenn UK und BK derselbe Markt sind, ist ein eigener UK-Kurs fachlich überholt. Mitglieder im Markt BK sehen ihn ohnehin nicht. Empfehlung für später: Inhalte vergleichen, Abweichendes in nivo-bk übernehmen, nivo-uk dann archivieren. In diesem Schritt bleibt der Kurs unverändert.

## 5. Nachtrag aus Schritt 5
1. Vitest zu Markdown: Tabelle wird dargestellt, https-Bild mit Alt-Text wird angezeigt, http-Bild wird nicht geladen, `<script>` und `<img onerror>` erscheinen als Text.
2. Vitest zur Uvod-Weiterleitung: ohne `onboarding_am` geht es zu /dobrodosli, mit `onboarding_am` nicht, Admin nie (neu), nach dem Überspringen keine Schleife.
3. Klicktest auf 375 px: /dobrodosli, Akademija mit Lernpfaden, /studio mit allen Reitern, Dashboard, /pitaj und Termin-Detail. Geprüft werden Überbreite, 44-px-Knöpfe und Konsolenfehler.

## 6. Tests
- `rls-check.ts`: jede neue RPC und Sicht in fünf Rollen (Creator, Manager eigener Markt, Manager fremder Markt, Admin, inaktives Mitglied). Dazu die Anonymität (Creator sieht den Fragesteller nicht, Staff sieht ihn), Status und Aktiv-Synchronisierung, Zurücksetzen nach Manager-Änderung, Ablehnung mit Benachrichtigung, keine Punkte für Termine, Dashboard ohne fremde Diamanten, `aktivitaet_melden` gedrosselt, Sperre für UK-Codes und Kontolöschung der neuen Daten.
- `test-schutz.ts`: das Aufräumen umfasst die neuen Testinhalte (Präfix), Fragen, Benachrichtigungen und Kampagnen vom Typ challenge und termin. Push wird pausiert und danach wieder aktiviert.
- Datenintegrität vorher und nachher: Prüfsummen über die Texte aller echten Kurse, Lektionen, Fragen und der 12 Quizfragen.

## 7. Risiken für echte Daten
- Die Status-Übernahme berührt alle echten Zeilen (nur `status` und `aktiv`). Sie wird durch Prüfsummen abgesichert, und die Zahl der aktiven Inhalte muss vorher und nachher gleich sein (4 Kurse, 12 Quizfragen).
- Fällt der Trigger zwischen Status und aktiv aus, könnte Inhalt verschwinden. Ein Test deckt das ab.
- `kampagne_erfuellt` bekommt eine Typprüfung. Bestehende Kampagnen sind `kampagne` und bleiben unverändert.

## 8. Offene Annahmen
1. Foto: Profile haben kein Foto, Uploads sind ausgeschlossen. Darum gibt es einen Initialen-Avatar und das EMU-Badge für „EMU Live“. Ein echtes Foto bräuchte Speicher und eine Spalte und käme später.
2. Neuer Status `archiviert` für `pocetak`, sonst müsste `pocetak` sichtbar oder der Uvod umgebaut werden.
3. Der Status `abgelehnt` ist ein eigener Wert. Eine Änderung danach setzt ihn auf `entwurf`.
4. Lektionen und Fragen haben einen eigenen Status. Sichtbar ist ein Inhalt nur, wenn er und sein Kurs freigegeben sind.
5. Manager-Inhalte haben immer einen Markt. Nur der Admin vergibt „alle“, wie bei Beiträgen.
6. Wochen-Challenges geben Punkte wie Kampagnen (+100 bei „erfüllt“), Termine keine.
7. Die Liste der häufig falsch beantworteten Fragen umfasst Tagesquiz und Akademija, über 30 Tage.
8. `zuletzt_aktiv_am` wird stündlich gedrosselt. Manager sehen nur den Tag, nicht die Uhrzeit.
9. Die Uvod-Ausnahme gilt für Admins und Manager.
10. Termine werden später auf Events umgestellt, wenn Schritt 3 gebaut ist. Jetzt geschieht nichts dafür.

## 9. Schätzung (Lovable-Credits)
- Datenbank: etwa 10 bis 12
- Oberfläche: etwa 12 bis 15
- Tests (Rechte, Vitest, Klicktest): etwa 6 bis 8
- Gesamt: etwa 28 bis 35
