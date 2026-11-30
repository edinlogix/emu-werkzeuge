# Entwurf Rechtstexte: Chat und Direktnachrichten

Stand: 10.11.2026. Entwurf für Edin, noch nicht in der App. Deutsch ist die maßgebliche Fassung; Bosnisch und Englisch folgen nach der Freigabe des Wortlauts.

Grundlage: bestehende Texte in `src/inhalte/rechtstexte.de.ts` (Stand 4. November 2026) und das tatsächliche Verhalten der App nach Lauf 4A, 4B und Feinschliff (Quelle: eigene SELECT-Prüfung der Funktionen, Sichten und Fremdschlüssel, 10.11.2026).

Das ist ein Entwurf nach dem Stand der Technik der App, keine Rechtsberatung.

---

## Teil 1: Datenschutzerklärung

### 1.1 Abschnitt „3. Welche Daten wir verarbeiten": fünf neue Punkte

Einfügen nach dem Punkt „Fragen an die Manager":

> **Gemeinschafts-Chat:** deine Nachrichten mit Text und Zeitpunkt unter deinem Handle. Alle aktiven Mitglieder sehen sie. Eine Nachricht hat höchstens 1000 Zeichen und enthält nur Text.

> **Direktnachrichten:** deine Nachrichten an ein anderes Mitglied mit Text und Zeitpunkt, sowie der Zeitpunkt, zu dem du eine Unterhaltung zuletzt gelesen hast. Diesen Zeitpunkt brauchen wir nur, um dir ungelesene Nachrichten anzuzeigen; die andere Person sieht ihn nicht. Direktnachrichten sehen nur du und die andere Person. Die Agentur liest Direktnachrichten nicht mit. Einzige Ausnahme ist eine Meldung, siehe nächster Punkt.

> **Meldungen:** Wenn du eine Nachricht meldest, speichern wir, wer gemeldet hat, welche Nachricht, deinen freiwilligen Grund und den Zeitpunkt. Die Manager und der Admin sehen die Meldung und wer gemeldet hat; die gemeldete Person sieht das nicht. Bei einer gemeldeten Direktnachricht können die Manager und der Admin die gemeldete Nachricht und höchstens die 50 Nachrichten davor aus dieser Unterhaltung lesen. Jeder solche Zugriff wird protokolliert.

> **Blockieren und Moderation:** Wenn du eine Person blockierst, speichern wir, wer wen blockiert hat, bis du die Blockierung aufhebst. Die Manager und der Admin können Nachrichten ausblenden oder entfernen, verwarnen und für 7 Tage stummschalten. Beim Entfernen wird der Text der Nachricht gelöscht. Zu jeder dieser Handlungen speichern wir in einem Protokoll, wer gehandelt hat, welche Handlung es war, den Grund, die betroffene Person und Nachricht und den Zeitpunkt. Bei einer Stummschaltung speichern wir zusätzlich das Ende und den Grund. Das Protokoll sehen nur die Manager und der Admin.

> **Hinweise zum Chat:** Hinweise auf neue Nachrichten bekommst du nur, wenn du den Schalter „Chat" in deinem Profil einschaltest. Standard ist aus. Ein Hinweis enthält keinen Nachrichtentext; bei einer Direktnachricht nennt er den Handle der absendenden Person.

### 1.2 Abschnitt „4. Zwecke und Rechtsgrundlagen": ein Satz dazu

Anfügen am Ende des Absatzes:

> Gemeinschafts-Chat und Direktnachrichten: Art. 6 Abs. 1 lit. b DSGVO. Meldungen, Blockierungen, Moderation samt Protokoll und die Begrenzung der Zahl der Nachrichten je Minute: Art. 6 Abs. 1 lit. f DSGVO (berechtigtes Interesse an einer sicheren Gemeinschaft und am Schutz der Mitglieder). Hinweise zum Chat: Art. 6 Abs. 1 lit. a DSGVO (Einwilligung über den Schalter im Profil, jederzeit widerrufbar).

### 1.3 Abschnitt „5. Wer deine Daten sieht": zwei Sätze dazu

Einfügen vor dem Satz „Eine Weitergabe an Dritte findet nicht statt":

> Deine Nachrichten im Gemeinschafts-Chat sehen alle aktiven Mitglieder. Deine Direktnachrichten sehen nur du und die andere Person; die Manager und der Admin lesen sie nur im Fall einer Meldung und nur im dort genannten Umfang.

### 1.4 Abschnitt „8. Speicherdauer": ein Absatz dazu

Anfügen:

> Nachrichten im Gemeinschafts-Chat und Direktnachrichten löschen wir zwölf Monate nach dem Senden. Löschen wir dein Konto, löschen wir auch deine Chat-Nachrichten, deine Direktnachrichten samt den zugehörigen Unterhaltungen, deine Meldungen, Blockierungen und Stummschaltungen; im Moderationsprotokoll entfernen wir den Bezug zu deiner Person.

**Offene Entscheidung zur Frist des Moderationsprotokolls.** Die App löscht das Protokoll, erledigte Meldungen und abgelaufene Stummschaltungen heute nicht nach Zeit. Der Text muss zur App passen. Zwei Wege:

- **Variante A, ohne Bau:** Zusatz „Das Moderationsprotokoll, Meldungen und Stummschaltungen bleiben gespeichert, solange du Mitglied bist."
- **Variante B, empfohlen, braucht einen kleinen Bau:** Zusatz „Einträge im Moderationsprotokoll, erledigte Meldungen und abgelaufene Stummschaltungen löschen wir nach zwölf Monaten." Dazu müsste der Monats-Aufräumjob diese drei Tabellen mit aufräumen. Lovable schlägt die gleiche Frist vor.

### 1.5 Schlusszeile

> Stand: [Datum der Veröffentlichung]

### 1.6 Wahlweise: Spiel „Gift Catch"

Lovables offener Punkt aus Lauf 3. Nur mit Edins Ja. Im Punkt „Saison-Spiel" in Abschnitt 3 nach „deine Bingo-Felder" ergänzen:

> deine Runden im Spiel „Gift Catch" mit Punkten, Dauer und Zeitpunkt,

und in Abschnitt 8:

> Spielrunden älter als zwölf Monate löschen wir, ausgenommen deine beste Runde.

---

## Teil 2: Pravila (Regeln der EMU Zajednica)

Heute acht Regeln; Regel 8 ist „Sperren". Vorschlag: zwei neue Regeln davor, die letzte Regel wird erweitert. Die Regeln 1 bis 7 bleiben wörtlich.

**8. Chat und Direktnachrichten.**
> Der Chat ist für alle da. Kein Spam, keine Werbung, keine Kettennachrichten, keine privaten Daten anderer. Alle Regeln hier gelten auch in Direktnachrichten. Wer dich blockiert, möchte keinen Kontakt; respektiere das.

**9. Melden statt streiten.**
> Stört dich eine Nachricht, melde sie in der App. Die Manager kümmern sich darum. Deine Direktnachrichten liest niemand von EMU mit; nur bei einer Meldung sehen die Manager den gemeldeten Teil der Unterhaltung.

**10. Folgen bei Verstößen.** (ersetzt die bisherige Regel 8 „Sperren")
> Bei Verstößen kann die Agentur Nachrichten ausblenden oder entfernen, dich verwarnen, dich für 7 Tage im Chat und in Direktnachrichten stummschalten oder den Zugang zur App sperren. Beim Austritt aus dem Network endet der Zugang automatisch.

### Fassung der Regeln

Die App kennt eine Regel-Fassung, aktuell 1. Bisher hat noch niemand die Fassung 1 bestätigt, auch Edins Konto nicht. Zwei Wege:

- **Empfohlen:** Text vor dem Rollout ändern und bei Fassung 1 bleiben. Dann bestätigen alle Mitglieder von Anfang an den vollständigen Text, und niemand muss zweimal bestätigen.
- **Alternative:** Fassung 2 freigeben. Nur sinnvoll, wenn schon Mitglieder die Fassung 1 bestätigt haben.

---

## Teil 3: Was nach Edins Freigabe passiert

1. Edin gibt den Wortlaut frei oder ändert ihn.
2. Übersetzung nach Bosnisch und Englisch; Bosnisch liest Edin gegen.
3. Entscheidung Variante A oder B zur Frist und Entscheidung zum Spiel-Satz.
4. Auftrag an Lovable: Texte in `rechtstexte.de.ts`, `rechtstexte.bs.ts`, `rechtstexte.en.ts` einsetzen, bei Variante B den Aufräumjob erweitern. Geschätzt 3 bis 5 Credits.
5. Veröffentlichen nach Edins Go.
