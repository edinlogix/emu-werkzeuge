# Plan-Auftrag an Lovable: Konto selbst löschen

Stand 18.11.2026. **Gesendet im Plan-Modus am 18.11.2026** (Quelle: Edin im Chat „1 ja senden, 2 ja Satz freigegeben“, 18.11.2026). Datenschutz-Wortlaut Teil C freigegeben. Bau erst nach eigener Freigabe des Plans.

**Plan von Lovable 18.11.2026** (message umsg_01m7pvag9ef8kvrq1pax7meqyp, Plan 1 Credit, Plan-Commit 7eafd282): Migration 0035 rein additiv, Textgleich-Prüfung des übernommenen Löschteils, Link im Fuß über `AuthRahmen.tsx`, Seite über `RechtsSeite.tsx`, Login-Hinweis über `/login?geloescht=1`. Standards: nur aktive Admins zählen, „Stand“ 18. November 2026, Fußlink „Brisanje računa“ / „Konto löschen“ / “Delete account”. Schätzung Bau etwa 11 Credits: A 3, B 4, C 1, Tests 3.

**Gebaut 18.11.2026** (Edin: „ja, Bau starten“; Commit 163d6b8a, Migration 0035). Lovable: Rechtetest 8 neue Prüfungen bestanden, gesamt 578 bestanden und 6 alte fehlgeschlagen wegen echter Daten; App-Tests 245/245; Klicktest 375 px bs bestanden. Ein Test-Hinweis des Rechtetests ging kurz an den echten Admin usernaddy77, wieder entfernt. Eigene Prüfung Claude: 6 echte Profile und 6 Auth-Konten unverändert, Backstage-Liste 486, Push 1, Codes 6; Rechte: `_konto_entfernen` nur intern, `mein_konto_loeschen` nur angemeldet; Löschteil 44 Anweisungen wie vorher; Datenschutz-Satz wörtlich in de, bs, en, Stand 18. November 2026; /konto-loeschen in der Vorschau ohne Anmeldung lesbar. **Nicht veröffentlicht**, wartet auf Edins OK.

Auftrag: Edin im Chat „ja, Auftrag für Selbst-Löschen vorbereiten“, 18.11.2026. Anlass: Apple und Google verlangen, dass Mitglieder ihr Konto in der App selbst löschen können. Google verlangt zusätzlich eine öffentliche Seite, über die man die Löschung auch ohne Anmeldung anstoßen kann.

**Vor dem Senden:**
1. Edin gibt den Auftrag frei.
2. Edin sagt ausdrücklich Ja zum Wortlaut der Datenschutz-Sätze in Teil C. Ohne dieses Ja wird Teil C aus dem Auftrag gestrichen.

Befund im Code, 18.11.2026:
- `public.mitglied_loeschen(p_user_id)` löscht heute alles bis `auth.users`. Die Funktion ist nur für Admins und lehnt das eigene Konto mit `EIGENES_KONTO` ab.
- `drizzle/AGENTS.md` Zeile 9 sagt: Löschen nur per `mitglied_loeschen`, nicht für das eigene Konto.
- Öffentliche Seiten gibt es schon: `/datenschutz`, `/impressum`, `/regeln`.

---

## Text für Lovable (Plan-Modus)

Bitte erstelle einen Plan, noch nichts bauen.

**Ziel.** Jedes Mitglied kann sein Konto in der App selbst endgültig löschen. Dazu kommt eine öffentliche Seite, die erklärt, wie man das Konto löscht, auch ohne Anmeldung. Beides verlangen Apple App Store und Google Play.

**A. Datenbank, eine ergänzende Migration (nächste freie Nummer)**
1. Den Löschteil aus `mitglied_loeschen` in eine interne Funktion `_konto_entfernen(p_user_id uuid)` auslagern, SECURITY DEFINER, ohne EXECUTE-Recht für `authenticated` und `anon`. Inhalt genau wie heute, ab `set_config('emu.konto_loeschen', 'an', true)` bis `delete from auth.users`, nichts weglassen.
2. `mitglied_loeschen` behält alle Prüfungen: Admin, nicht das eigene Konto, nicht der letzte Admin. Danach ruft es `_konto_entfernen` auf. Das Verhalten für Admins bleibt gleich.
3. Neue RPC `mein_konto_loeschen(p_handle text)` für `authenticated`:
   - Angemeldet, sonst `NICHT_ANGEMELDET`.
   - `p_handle` ohne @ und ohne Leerzeichen, Groß- und Kleinschreibung egal, muss dem eigenen Handle entsprechen, sonst `HANDLE_FALSCH`.
   - Ist das Mitglied der letzte aktive Admin, dann `LETZTER_ADMIN`.
   - Sonst `_konto_entfernen(auth.uid())`.
4. `drizzle/AGENTS.md` anpassen: Die Löschung liegt in `_konto_entfernen`. Neue Tabellen mit Bezug zu Mitgliedern dort ergänzen, nicht mehr in `mitglied_loeschen`. Mitglieder dürfen nur sich selbst über `mein_konto_loeschen` löschen.
5. Kein Hinweis an das Team mit dem Handle der gelöschten Person. Nach der Löschung bleibt nichts zu dieser Person zurück, außer dass Matches anonym bleiben wie heute.

**B. Oberfläche**
1. Ganz unten auf `/profil` ein Abschnitt „Račun“ mit dem Knopf „Obriši račun“ in Warnfarbe, aber nicht auffällig.
2. Der Knopf öffnet einen Dialog mit Erklärung, einem Feld für den Handle und dem Knopf „Trajno obriši“. Dieser Knopf ist erst aktiv, wenn der Handle stimmt. Beim Löschen ein Ladezustand, kein doppeltes Absenden.
3. Nach dem Löschen: abmelden, lokale Sitzung und Push-Abo im Browser entfernen, weiter auf `/login` mit dem Hinweis „Tvoj račun je obrisan.“
4. Fehler anzeigen: `HANDLE_FALSCH` und `LETZTER_ADMIN` mit den Texten unten, alle anderen mit dem bestehenden allgemeinen Fehlertext.
5. Neue öffentliche Seite `/konto-loeschen`, ohne Anmeldung erreichbar, im Aufbau wie `/datenschutz`. Verlinken im Fuß von Login und Registrierung neben Impressum und Datenschutz, und aus Abschnitt 8 der Datenschutzerklärung.
6. Texte in bs, de, en, Wortlaut unten. Bosnisch ist maßgeblich für die Oberfläche.

**Texte**
- Abschnitt: „Račun“ / „Konto“ / “Account”
- Knopf: „Obriši račun“ / „Konto löschen“ / “Delete account”
- Dialog, Erklärung: „Ovim brišeš svoj račun u EMU Zajednici i sve svoje podatke u aplikaciji: profil, bodove, poruke, rezultate igre i napredak u Akademiji. Ovo se ne može poništiti. Tvoj TikTok račun i tvoje članstvo u mreži ostaju nepromijenjeni.“ / „Damit löschst du dein Konto in der EMU Zajednica und alle deine Daten in der App: Profil, Punkte, Nachrichten, Spielrunden und Fortschritt in der Akademija. Das lässt sich nicht rückgängig machen. Dein TikTok-Konto und deine Mitgliedschaft im Network bleiben unverändert.“ / “This deletes your EMU Zajednica account and all your data in the app: profile, points, messages, game rounds and Akademija progress. This cannot be undone. Your TikTok account and your membership in the network stay unchanged.”
- Dialog, Zusatz: „Ako se kasnije želiš vratiti, trebaš novi kod za pozivnicu od svog menadžera.“ / „Willst du später zurück, brauchst du einen neuen Einladungscode von deinem Manager.“ / “If you want to come back later, you need a new invitation code from your manager.”
- Feld: „Za potvrdu upiši svoj handle: @{handle}“ / „Zur Bestätigung gib deinen Handle ein: @{handle}“ / “To confirm, type your handle: @{handle}”
- Knopf im Dialog: „Trajno obriši“ / „Endgültig löschen“ / “Delete permanently”, dazu „Odustani“ / „Abbrechen“ / “Cancel”
- Erfolg auf `/login`: „Tvoj račun je obrisan.“ / „Dein Konto wurde gelöscht.“ / “Your account has been deleted.”
- `HANDLE_FALSCH`: „Handle se ne poklapa.“ / „Der Handle stimmt nicht.“ / “The handle does not match.”
- `LETZTER_ADMIN`: „Ti si zadnji admin. Prvo dodijeli ulogu admina nekom drugom.“ / „Du bist der letzte Admin. Gib die Admin-Rolle zuerst jemand anderem.“ / “You are the last admin. Give the admin role to someone else first.”

**Öffentliche Seite `/konto-loeschen`**
- Titel: „Brisanje računa u EMU Zajednici“ / „Konto in der EMU Zajednica löschen“ / “Delete your EMU Zajednica account”
- „U aplikaciji: 1. Prijavi se. 2. Otvori Profil. 3. Na dnu dodirni „Obriši račun“ i potvrdi svojim handleom. Račun se briše odmah.“ / „In der App: 1. Melde dich an. 2. Öffne dein Profil. 3. Tippe ganz unten auf „Konto löschen“ und bestätige mit deinem Handle. Das Konto wird sofort gelöscht.“ / “In the app: 1. Sign in. 2. Open your profile. 3. At the bottom, tap “Delete account” and confirm with your handle. The account is deleted immediately.”
- „Ne možeš se prijaviti? Pošalji e-mail na es@emu-live-agentur.at sa svojim TikTok handleom. Račun brišemo najkasnije u roku od mjesec dana.“ / „Du kannst dich nicht anmelden? Schreib eine E-Mail an es@emu-live-agentur.at mit deinem TikTok-Handle. Wir löschen das Konto innerhalb eines Monats.“ / “Can't sign in? Email es@emu-live-agentur.at with your TikTok handle. We delete the account within one month.”
- „Šta se briše: profil, prijava, bodovi, odgovori u kvizu, tipovi, rezultati igre, napredak u Akademiji, poruke u chatu i direktne poruke, prijave poruka, blokiranja i push obavještenja. Šta ostaje: odigrani mečevi ostaju u statistici, ali bez tvog imena.“ / „Was gelöscht wird: Profil, Anmeldung, Punkte, Quiz-Antworten, Tipps, Spielrunden, Fortschritt in der Akademija, Chat- und Direktnachrichten, Meldungen, Blockierungen und Push-Benachrichtigungen. Was bleibt: Gespielte Matches bleiben in der Statistik, aber ohne deinen Namen.“ / “What is deleted: profile, login, points, quiz answers, tips, game rounds, Akademija progress, chat and direct messages, reports, blocks and push notifications. What stays: matches you played stay in the statistics, but without your name.”

**C. Rechtstexte, nur wenn Edin den Wortlaut freigegeben hat**
Datenschutzerklärung Abschnitt 8 in `rechtstexte.de.ts`, `.bs.ts`, `.en.ts`. Deutsch ist maßgeblich. Wortlaut wörtlich nach Teil „Datenschutz-Sätze“ unten in dieser Datei. Schlusszeile „Stand“ auf den Tag der Veröffentlichung. Sonst keine Änderung an den Rechtstexten, `regeln_fassung` bleibt 1.

**Bewusst nicht**
- Kein Löschen fremder Konten durch Mitglieder.
- Keine Wartefrist und kein Papierkorb. Die Löschung ist sofort endgültig.
- Kein Hinweis an das Team mit dem Handle der gelöschten Person.
- Keine Änderung an den Pravila, an `mitglied_loeschen` für Admins und an der Admin-Oberfläche.

**Tests**
- Rechtetest mit Testkonten: Mitglied löscht sich selbst und alles ist weg, gleiche Prüfungen wie beim Admin-Löschen. Falscher Handle lässt das Konto stehen. Letzter Admin wird abgelehnt. `anon` kann die RPC nicht aufrufen. `_konto_entfernen` ist für `authenticated` nicht aufrufbar. Admin-Löschen fremder Konten funktioniert weiter.
- Nur Testkonten verwenden, die Backstage-Liste nicht leeren, Push nicht pausieren.
- Vitest für Dialog: Knopf erst bei richtigem Handle aktiv, Fehlertexte.
- Klicktest bei 375 px: Profil, Dialog, Weiterleitung auf `/login`, Seite `/konto-loeschen` ohne Anmeldung.

**Im Plan bitte angeben:** Credits je Teil A, B, C und Tests.

---

## Datenschutz-Sätze für Teil C, Wortlaut zur Freigabe durch Edin

Abschnitt 8, neuer Satz direkt nach „… soweit keine gesetzlichen Aufbewahrungspflichten bestehen.“

**DE:** Du kannst dein Konto jederzeit selbst löschen: in der App unter Profil, „Konto löschen“, oder per E-Mail an es@emu-live-agentur.at, wenn du dich nicht mehr anmelden kannst. In der App wird das Konto sofort gelöscht, auf eine E-Mail hin innerhalb eines Monats. Eine Anleitung findest du auch unter /konto-loeschen.

**BS:** Svoj račun možeš u svakom trenutku sam/a obrisati: u aplikaciji pod Profil, „Obriši račun“, ili e-mailom na es@emu-live-agentur.at ako se više ne možeš prijaviti. U aplikaciji se račun briše odmah, na e-mail u roku od mjesec dana. Uputstvo nalaziš i na /konto-loeschen.

**EN:** You can delete your account yourself at any time: in the app under Profile, “Delete account”, or by email to es@emu-live-agentur.at if you can no longer sign in. In the app the account is deleted immediately, after an email within one month. Instructions are also available at /konto-loeschen.

Schlusszeile: „Stand: [Tag der Veröffentlichung]“, Muster wie „10. November 2026“.

---

## Hinweise

- Das Empfehlungsprogramm, Datei `empfehlungsprogramm_plan_auftrag_lovable.md` Punkt 9, erweitert die Löschung. Wird dieser Auftrag zuerst gebaut, gehört die Erweiterung dort in `_konto_entfernen`, nicht in `mitglied_loeschen`.
- Nach dem Bau: Veröffentlichen nur mit Edins ausdrücklichem OK.
