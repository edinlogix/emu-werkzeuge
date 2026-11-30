# Nachtrag Schritt 4, Lauf 2 (Teil C + D), Bericht von Lovable (04.11.2026, Commit c6337d3)

Quelle: Lovable get_message response.summary, Lauf umsg_01m6kbc4n8ergbaqgsf24pwydx.

Lauf 2 (Teil C/D, Migration 0020) wurde umgesetzt; nichts wurde veröffentlicht. Teil C/D waren zuvor als Migration vorgeschlagen, dann vom Nutzer ausdrücklich genehmigt. Die echte `backstage_handles`-Liste wurde vor den Tests gesichert und danach wiederhergestellt: Rechtetest 0 → 0 Zeilen, Klicktest 0 → 0. **Da die echte Liste leer war, wurde die Wiederherstellung nicht mit nichtleeren Echtdaten erprobt.** Während der Tests verwendete man eigene Testlisten.

**Änderungen**
- Handle- oder E-Mail-Anmeldung: Bei Handle-Anmeldung löst der Server die E-Mail auf, verwendet die normale Supabase-Passwortanmeldung und gibt nur `access_token`/`refresh_token` zurück. E-Mail verlässt den Server nicht. Unbekanntes Handle, falsches Passwort und Sperre liefern dieselbe Fehlermeldung nach mindestens 1,5 Sekunden.
- Limits: 5 Versuche je Handle, danach 15 Minuten Sperre; 20 je IP in 15 Minuten. IP wird als nicht rückrechenbarer Prüfwert gespeichert, Einträge werden nach einem Tag bereinigt. Passwort-Mindestlänge für neue Passwörter: 10 Zeichen; bestehende Passwörter bleiben gültig. Passwort-Zurücksetzen akzeptiert Handle oder E-Mail.
- Backstage-Abgleich: `backstage_handles_setzen` ist nur für postgres/service_role ausführbar; leere Liste ergibt `LISTE_LEER`. `code_anlegen` prüft Handle und Markt (`HANDLE_NICHT_IM_BACKSTAGE`, `MARKT_ABWEICHUNG`); Admins können mit `p_ohne_abgleich` ausnehmen. Bei leerer Liste wird nicht geprüft. Code-Maske bietet Backstage-Suche.
- `handle_aendern`: Mitglieder erhalten `KEIN_RECHT`, Manager im fremden Markt `KEIN_ZUGRIFF`, Admin darf marktübergreifend ändern. Normalisierung, Prüfung gegen `^[a-z0-9._]{2,24}$` und Eindeutigkeit; Änderungen mit Alt-/Neuwert, Person und Zeit protokolliert. Neues Handle-Feld in der Mitgliederverwaltung.
- Neue Staff-Seite „Backstage provjera“ mit fehlenden, marktabweichenden, inaktiven und noch kontolosen Einträgen sowie Handle-Protokoll. Manager sehen nur den eigenen Markt; Mitglieder sehen die Seite und Marktdaten nicht. Fehlende Handles sperren oder deaktivieren keine Konten.
- Kontolöschung entfernt jetzt auch Handle-Protokoll und Anmeldezähler. Datenschutz Punkt 3 wurde in bs/de/en ergänzt.

**Tests und Endzustand**
- Rechteprüfung 382/382, App-Tests 127/127; Typprüfung und Build bestanden.
- 375-px-Klicktest ohne horizontales Scrollen für Handle-Login (falsch/richtig), E-Mail-Login, Handle-Passwortreset, Backstage-Seite, Handle-Korrektur, Codesuche und Creator-Zugriffssperre.
- Testkonten nutzten die Präfixe `emu-test-`/`emu-ui-` und `@example.com`, Test-Handles ohne Bindestriche, Markt `uk`; Push wurde pausiert und danach wieder eingeschaltet.
- Laut Abschlussprüfung blieb nur Edins Konto übrig. Push ist an; keine neue Nachricht an Edin (3 Nachrichten, letzte vom 3. November); seine 25 Punktezeilen mit 740 Punkten blieben unverändert; 8 Cron-Jobs. Akademija: 4 aktive Kurse, 18 aktive Lektionen, 12 aktive Quizfragen.

**Abweichungen/Entscheidungen und offene Punkte**
- Kein neuer Cron-Job: Anmeldezähler werden bei Anmeldungen bereinigt, damit es bei 8 Cron-Jobs bleibt.
- Staff-Konten erscheinen nicht unter „fehlt in Backstage“. Manager dürfen Admin-Handles nicht ändern (`KEIN_RECHT`); Handles mit offenem Code ergeben `CODE_OFFEN`. Inaktive Backstage-Einträge gelten bei Codes als vorhanden und erscheinen nur als Hinweis.
- Neu angelegte Tabelle `handle_aenderungen` dient dem verlangten Protokoll.
- Die echte Backstage-Liste ist noch leer; zum Befüllen fehlt eine Datenbrücke, die auf Freigabe und Exportformat wartet.
- Passwortreset für ein bekanntes Handle wurde wegen möglichem E-Mail-Versand an Testadressen nicht ausgeführt.
- `cf-connecting-ip` wurde nur im Dev-Server geprüft; die App wurde nicht veröffentlicht. E-Mail-Login nutzt nur Backend-Limits, nicht die neuen 5-/20er-Limits.
- Aus Lauf 1 bleibt der Pokal-Schalter in Administracija offen.

**Credits:** etwa 17 — Datenbank 5, Oberfläche 6, Tests 6.