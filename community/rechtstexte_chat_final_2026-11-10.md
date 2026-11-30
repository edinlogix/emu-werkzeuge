# Rechtstexte Chat, Direktnachrichten, Spiel: Wortlaut in drei Sprachen

Stand: 10.11.2026. Noch nicht in der App.

Entscheidungen Edin (Quelle: Edin im Chat „1 B, 2 Fassung 1 bleiben, 3 ja“, 10.11.2026):
1. Frist Moderationsprotokoll: Variante B, zwölf Monate, mit Bau am Monats-Aufräumjob.
2. Regel-Fassung bleibt 1.
3. Satz zum Spiel „Gift Catch“ kommt in die Datenschutzerklärung.

Deutsch ist maßgeblich. Bosnisch und Englisch sind sinngemäße Übersetzungen. Zieldateien: `src/inhalte/rechtstexte.de.ts`, `rechtstexte.bs.ts`, `rechtstexte.en.ts`.

Nötiger Bau zu Entscheidung 1: `live_tage_aufraeumen` löscht zusätzlich Zeilen in `chat_moderation_log` älter als 12 Monate, Zeilen in `chat_meldungen` mit `erledigt_am` älter als 12 Monate und Zeilen in `chat_sperren` mit `bis` älter als 12 Monate. Kein neuer Cron-Job.

---

# A. Datenschutzerklärung

## A1. Abschnitt 3, Punkt „Saison-Spiel“: Einschub nach „deine Bingo-Felder,“

**DE:** deine Runden im Spiel „Gift Catch“ mit Punkten, Dauer und Zeitpunkt,

**BS:** tvoje runde u igri „Gift Catch“ s bodovima, trajanjem i vremenom,

**EN:** your rounds in the game “Gift Catch” with score, duration and time,

## A2. Abschnitt 3: fünf neue Listenpunkte nach „Fragen an die Manager“

### Gemeinschafts-Chat

**DE:** Gemeinschafts-Chat: deine Nachrichten mit Text und Zeitpunkt unter deinem Handle. Alle aktiven Mitglieder sehen sie. Eine Nachricht hat höchstens 1000 Zeichen und enthält nur Text.

**BS:** Chat zajednice: tvoje poruke s tekstom i vremenom pod tvojim handleom. Vide ih svi aktivni članovi. Poruka ima najviše 1000 znakova i sadrži samo tekst.

**EN:** Community chat: your messages with text and time under your handle. All active members can see them. A message has at most 1000 characters and contains text only.

### Direktnachrichten

**DE:** Direktnachrichten: deine Nachrichten an ein anderes Mitglied mit Text und Zeitpunkt, sowie der Zeitpunkt, zu dem du eine Unterhaltung zuletzt gelesen hast. Diesen Zeitpunkt brauchen wir nur, um dir ungelesene Nachrichten anzuzeigen; die andere Person sieht ihn nicht. Direktnachrichten sehen nur du und die andere Person. Die Agentur liest Direktnachrichten nicht mit. Einzige Ausnahme ist eine Meldung, siehe nächster Punkt.

**BS:** Direktne poruke: tvoje poruke drugom članu s tekstom i vremenom, te trenutak kada si posljednji put pročitao/la razgovor. Taj trenutak nam treba samo da ti prikažemo nepročitane poruke; druga osoba ga ne vidi. Direktne poruke vidite samo ti i druga osoba. Agencija ne čita direktne poruke. Jedini izuzetak je prijava poruke, vidi sljedeću tačku.

**EN:** Direct messages: your messages to another member with text and time, and the time you last read a conversation. We need this time only to show you unread messages; the other person does not see it. Only you and the other person can see direct messages. The agency does not read direct messages. The only exception is a report, see the next item.

### Meldungen

**DE:** Meldungen: Wenn du eine Nachricht meldest, speichern wir, wer gemeldet hat, welche Nachricht, deinen freiwilligen Grund und den Zeitpunkt. Die Manager und der Admin sehen die Meldung und wer gemeldet hat; die gemeldete Person sieht das nicht. Bei einer gemeldeten Direktnachricht können die Manager und der Admin die gemeldete Nachricht und höchstens die 50 Nachrichten davor aus dieser Unterhaltung lesen. Jeder solche Zugriff wird protokolliert.

**BS:** Prijave poruka: kada prijaviš poruku, čuvamo ko je prijavio, koju poruku, tvoj dobrovoljni razlog i vrijeme. Menadžeri i admin vide prijavu i ko je prijavio; prijavljena osoba to ne vidi. Kod prijavljene direktne poruke menadžeri i admin mogu pročitati prijavljenu poruku i najviše 50 poruka prije nje iz tog razgovora. Svaki takav pristup se bilježi u protokolu.

**EN:** Reports: when you report a message, we store who reported, which message, your optional reason and the time. The managers and the admin see the report and who reported; the reported person does not. For a reported direct message, the managers and the admin can read the reported message and at most the 50 messages before it from that conversation. Every such access is logged.

### Blockieren und Moderation

**DE:** Blockieren und Moderation: Wenn du eine Person blockierst, speichern wir, wer wen blockiert hat, bis du die Blockierung aufhebst. Die Manager und der Admin können Nachrichten ausblenden oder entfernen, verwarnen und für 7 Tage stummschalten. Beim Entfernen wird der Text der Nachricht gelöscht. Zu jeder dieser Handlungen speichern wir in einem Protokoll, wer gehandelt hat, welche Handlung es war, den Grund, die betroffene Person und Nachricht und den Zeitpunkt. Bei einer Stummschaltung speichern wir zusätzlich das Ende und den Grund. Das Protokoll sehen nur die Manager und der Admin.

**BS:** Blokiranje i moderacija: kada blokiraš osobu, čuvamo ko je koga blokirao, dok ne ukineš blokadu. Menadžeri i admin mogu sakriti ili ukloniti poruke, opomenuti i utišati na 7 dana. Pri uklanjanju se tekst poruke briše. Za svaku od ovih radnji u protokolu čuvamo ko je postupio, koja je radnja bila, razlog, osobu i poruku na koju se odnosi i vrijeme. Kod utišavanja dodatno čuvamo kraj i razlog. Protokol vide samo menadžeri i admin.

**EN:** Blocking and moderation: when you block a person, we store who blocked whom until you remove the block. The managers and the admin can hide or remove messages, issue a warning and mute for 7 days. When a message is removed, its text is deleted. For each of these actions we keep a log entry with who acted, which action it was, the reason, the person and message concerned and the time. For a mute we also store its end and the reason. Only the managers and the admin can see the log.

### Hinweise zum Chat

**DE:** Hinweise zum Chat: Hinweise auf neue Nachrichten bekommst du nur, wenn du den Schalter „Chat“ in deinem Profil einschaltest. Standard ist aus. Ein Hinweis enthält keinen Nachrichtentext; bei einer Direktnachricht nennt er den Handle der absendenden Person.

**BS:** Obavještenja o chatu: obavještenja o novim porukama dobijaš samo ako u profilu uključiš prekidač „Chat“. Standardno je isključeno. Obavještenje ne sadrži tekst poruke; kod direktne poruke navodi handle osobe koja je poslala poruku.

**EN:** Chat notices: you receive notices about new messages only if you turn on the “Chat” switch in your profile. It is off by default. A notice contains no message text; for a direct message it names the sender's handle.

## A3. Abschnitt 4: Anfügen am Ende des Absatzes

**DE:** Gemeinschafts-Chat und Direktnachrichten: Art. 6 Abs. 1 lit. b DSGVO. Meldungen, Blockierungen, Moderation samt Protokoll und die Begrenzung der Zahl der Nachrichten je Minute: Art. 6 Abs. 1 lit. f DSGVO (berechtigtes Interesse an einer sicheren Gemeinschaft und am Schutz der Mitglieder). Hinweise zum Chat: Art. 6 Abs. 1 lit. a DSGVO (Einwilligung über den Schalter im Profil, jederzeit widerrufbar).

**BS:** Chat zajednice i direktne poruke: čl. 6 st. 1 tač. b GDPR. Prijave poruka, blokade, moderacija s protokolom i ograničenje broja poruka u minuti: čl. 6 st. 1 tač. f GDPR (opravdani interes za sigurnu zajednicu i zaštitu članova). Obavještenja o chatu: čl. 6 st. 1 tač. a GDPR (pristanak preko prekidača u profilu, koji se može povući u svakom trenutku).

**EN:** Community chat and direct messages: Art. 6(1)(b) GDPR. Reports, blocks, moderation including the log and the limit on the number of messages per minute: Art. 6(1)(f) GDPR (legitimate interest in a safe community and in protecting members). Chat notices: Art. 6(1)(a) GDPR (consent via the switch in your profile, which can be withdrawn at any time).

## A4. Abschnitt 5: Einfügen vor dem Satz „Eine Weitergabe an Dritte findet nicht statt“

**DE:** Deine Nachrichten im Gemeinschafts-Chat sehen alle aktiven Mitglieder. Deine Direktnachrichten sehen nur du und die andere Person; die Manager und der Admin lesen sie nur im Fall einer Meldung und nur im dort genannten Umfang. In den Bestenlisten des Spiels „Gift Catch“ sehen andere Mitglieder deinen Handle und deine Punkte.

**BS:** Tvoje poruke u chatu zajednice vide svi aktivni članovi. Tvoje direktne poruke vidite samo ti i druga osoba; menadžeri i admin ih čitaju samo u slučaju prijave i samo u tamo navedenom obimu. Na listama najboljih u igri „Gift Catch“ drugi članovi vide tvoj handle i tvoje bodove.

**EN:** All active members can see your messages in the community chat. Only you and the other person can see your direct messages; the managers and the admin read them only in case of a report and only to the extent described there. In the high-score lists of the game “Gift Catch”, other members see your handle and your score.

## A5. Abschnitt 8: Anfügen am Ende des Absatzes

**DE:** Nachrichten im Gemeinschafts-Chat und Direktnachrichten löschen wir zwölf Monate nach dem Senden. Einträge im Moderationsprotokoll, erledigte Meldungen und abgelaufene Stummschaltungen löschen wir nach zwölf Monaten. Spielrunden älter als zwölf Monate löschen wir, ausgenommen deine beste Runde. Löschen wir dein Konto, löschen wir auch deine Chat-Nachrichten, deine Direktnachrichten samt den zugehörigen Unterhaltungen, deine Meldungen, Blockierungen, Stummschaltungen und Spielrunden; im Moderationsprotokoll entfernen wir den Bezug zu deiner Person.

**BS:** Poruke u chatu zajednice i direktne poruke brišemo dvanaest mjeseci nakon slanja. Unose u protokolu moderacije, riješene prijave i istekla utišavanja brišemo nakon dvanaest mjeseci. Runde igre starije od dvanaest mjeseci brišemo, osim tvoje najbolje runde. Ako obrišemo tvoj račun, brišemo i tvoje poruke u chatu, tvoje direktne poruke zajedno s pripadajućim razgovorima, tvoje prijave, blokade, utišavanja i runde igre; u protokolu moderacije uklanjamo vezu s tvojom osobom.

**EN:** We delete messages in the community chat and direct messages twelve months after they were sent. We delete entries in the moderation log, resolved reports and expired mutes after twelve months. We delete game rounds older than twelve months, except your best round. If we delete your account, we also delete your chat messages, your direct messages together with the conversations they belong to, your reports, blocks, mutes and game rounds; in the moderation log we remove the link to you.

## A6. Schlusszeile

**DE:** Stand: [Tag der Veröffentlichung, Muster „10. November 2026“]

**BS:** Stanje: [dan objave, obrazac „10. novembar 2026.“]

**EN:** Last updated: [day of publication, pattern “10 November 2026”]

---

# B. Regeln der EMU Zajednica

Regeln 1 bis 7 bleiben wörtlich. Neu 8 und 9, die bisherige Regel 8 wird zu Regel 10 mit neuem Wortlaut. Fassung bleibt 1.

## Regel 8

**DE:** **Chat und Direktnachrichten.** Der Chat ist für alle da. Kein Spam, keine Werbung, keine Kettennachrichten, keine privaten Daten anderer. Alle Regeln hier gelten auch in Direktnachrichten. Wer dich blockiert, möchte keinen Kontakt; respektiere das.

**BS:** **Chat i direktne poruke.** Chat je tu za sve. Bez spama, bez reklama, bez lančanih poruka, bez tuđih privatnih podataka. Sva ova pravila vrijede i u direktnim porukama. Ko te blokira, ne želi kontakt; poštuj to.

**EN:** **Chat and direct messages.** The chat is for everyone. No spam, no advertising, no chain messages, no private data of others. All these rules also apply in direct messages. Someone who blocks you does not want contact; respect that.

## Regel 9

**DE:** **Melden statt streiten.** Stört dich eine Nachricht, melde sie in der App. Die Manager kümmern sich darum. Deine Direktnachrichten liest niemand von EMU mit; nur bei einer Meldung sehen die Manager den gemeldeten Teil der Unterhaltung.

**BS:** **Prijavi umjesto svađe.** Ako ti neka poruka smeta, prijavi je u aplikaciji. Menadžeri će se pobrinuti za to. Tvoje direktne poruke niko iz EMU-a ne čita; samo kod prijave menadžeri vide prijavljeni dio razgovora.

**EN:** **Report instead of arguing.** If a message bothers you, report it in the app. The managers will take care of it. Nobody at EMU reads your direct messages; only when a message is reported do the managers see the reported part of the conversation.

## Regel 10 (ersetzt die bisherige Regel 8 „Sperren“)

**DE:** **Folgen bei Verstößen.** Bei Verstößen kann die Agentur Nachrichten ausblenden oder entfernen, dich verwarnen, dich für 7 Tage im Chat und in Direktnachrichten stummschalten oder den Zugang zur App sperren. Beim Austritt aus dem Network endet der Zugang automatisch.

**BS:** **Posljedice prekršaja.** Kod prekršaja agencija može sakriti ili ukloniti poruke, opomenuti te, utišati te na 7 dana u chatu i u direktnim porukama ili blokirati pristup aplikaciji. Izlaskom iz mreže pristup automatski prestaje.

**EN:** **Consequences of violations.** In case of violations the agency can hide or remove messages, warn you, mute you for 7 days in the chat and in direct messages, or block your access to the app. When you leave the network, access ends automatically.

---

# C. Hinweise für den Einbau

- Wörter für „stummschalten“, „verwarnen“, „ausblenden“, „entfernen“, „melden“ in BS und EN an die Begriffe angleichen, die die App im Chat schon zeigt (Wörterbuch), falls sie abweichen. Der Sinn bleibt.
- Keine weiteren Änderungen an den Rechtstexten. `regeln_fassung` bleibt 1.
- Der bestehende Hinweis „Mjerodavna je njemačka verzija.“ bleibt.


---

## Nachtrag 10.11.2026: Herausforderungen im Spiel

Freigabe Edin im Chat am 10.11.2026: „2 ja, Wortlaut passt". Zwei Einfügungen in der Datenschutzerklärung. Fassung der Pravila bleibt 1, Stand-Datum bleibt 10. November 2026.

**Abschnitt 3, Punkt „Saison-Spiel", nach „… mit Punkten, Dauer und Zeitpunkt,"**
- de: deine Herausforderungen im Spiel mit Gegner, Punkten und Zeitpunkt,
- bs: tvoji izazovi u igri s protivnikom, bodovima i vremenom,
- en: your challenges in the game with opponent, score and time,

**Abschnitt 5, nach dem Satz zu den Bestenlisten von „Gift Catch"**
- de: Bei einer Herausforderung sieht die andere Person deinen Handle und deine Punkte dieser Runde.
- bs: Kod izazova druga osoba vidi tvoj handle i tvoje bodove te runde.
- en: In a challenge, the other person sees your handle and your score for that round.
