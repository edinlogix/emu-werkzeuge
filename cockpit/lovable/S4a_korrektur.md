# EMU Cockpit · S4a Korrektur · Auftrag an Lovable

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf
Gesendet 05.10.2026 nach Codeprüfung von S4a (Commit aus Nachricht main:user#33).

## Nachricht

Korrektur S4a nach Codeprüfung. Datenbank nicht ändern. Deine Annahmen geprüft: absender_nutzer, absender_konten, v_absender_heute, die Antworten von f_kandidat_status, f_eingang_zuordnen und f_kandidat_anlegen, vorschlaege als Liste von Handles und ex_freigegeben in v_pipeline stimmen. Folgendes ist falsch und muss geändert werden:

1. `vorlagen` hat keine Spalte `id`. Der Schlüssel ist `code`. Die Abfrage mit `id` scheitert, deshalb erscheint keine Vorlage. `id` aus VORLAGEN_SPALTEN und aus dem Typ `Vorlage` entfernen. `code` überall als Schlüssel nehmen: Select-Werte, keys, `vorgewaehlt`, und in `vorlagen.tsx` `.eq("code", v.code)` beim Statuswechsel und beim Bearbeiten.
2. `v_pipeline` hat keine Spalte `premium`, sie heißt `premium_geparkt`. In PIPELINE_SPALTE und in der Kachel auf `/recruiting` ändern.
3. `v_kandidaten_liste` hat weder `absender` noch `seit`. Das Konto heißt `absender_konto`: in der Info-Spalte der Liste und in den Pipeline-Spalten verwenden. `seit` aus dem Typ entfernen. In allen drei Pipeline-Spalten „kontaktiert {datum}“ aus `kontaktiert_am` zeigen.
4. `v_kandidat_verlauf` hat die Spalten handle, am, typ, ereignis, status_alt, status_neu, grund_neu, wer, text, konto. Typ `Verlauf` und `verlaufText` anpassen: typ status zeigt „{status_alt} → {status_neu}“ mit grund_neu. Bei typ aktivitaet steht die Art in `ereignis` (backstage_dm, kontakt_zurueckgenommen, backstage_einladung). Bei typ notiz steht der Text in `text`.
5. „Beitritt gemeldet“ muss `p_status: 'beigetreten'` senden. Die Datenbank macht daraus die Meldung „Beitritt gemeldet“ samt Prüfaufgabe. `'beitritt_gemeldet'` endet heute mit „Unbekannter Status“.
6. `v_eingang_liste` hat keine Spalte `handle`, der zugeordnete Kandidat steht in `kandidat_handle`. Typ `Eintrag` und den Link bei bearbeiteten Einträgen ändern.
7. Vorlagen-Dialog: `sprache` als Auswahl mit bs, de, en, sq, bg. Die Datenbank erlaubt nur diese Werte.
8. K bei gesperrtem Kontakt: Den Sperrgrund als Toast zeigen statt still nichts zu tun. Fehlt der Anzeigename, Fokus ins Namensfeld. Fehlt der Absender, die Auswahl öffnen.
9. Tasten der Karte ignorieren, solange ein Auswahlfeld offen ist (Fokus in `[role=listbox]` oder `[role=option]`). Sonst löst ein Tippen in der offenen Vorlagenwahl K aus.
10. Kandidatenliste: Pfeil runter im Suchfeld oder ohne Fokus auf der Seite springt in die erste Zeile. Heute gehen die Pfeiltasten erst, wenn schon eine Zeile den Fokus hat.
11. `/vorlagen` für Recruiter und Manager ohne freigegebene Vorlage: „Noch keine freigegebene Vorlage. Der Inhaber gibt Vorlagen hier frei.“

Danach `bunx tsgo --noEmit`, Tests und Build. Melde nur die geänderten Dateien.
