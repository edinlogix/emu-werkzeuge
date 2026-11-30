# EMU Cockpit · S3b · Auftrag an Lovable

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf
Senden nach Abnahme von S3a.

## Nachricht

Stufe S3b: LIVE-Performance, Teil 2. Die Datenbank ist fertig, ändere nichts daran. Bauregeln aus dem Project Knowledge. Alle Texte in `de.ts` und `bs.ts`.

**1. L4 Monatswerte** `/performance/monatswerte`, nur Inhaber
- Monat wählen, letzte 12 Monate, Standard Vormonat, in der Adresse `?m=JJJJ-MM`.
- Kopf: „{erfasst} von {gesamt} erfasst, {geprueft} geprüft“. Ist `gesperrt` wahr: „Monat abgeschlossen. Korrekturen kommen mit der Abrechnung.“ und alles nur lesen.
- Tabelle aus `v_monatswerte_liste` (monat): Creator (handle, name), Markt, Zustand (fehlt, erfasst, geprueft, nicht_gefunden als StatusPill), bonus_usd, match_diamanten, diamanten, stufe, level, live_tage, live_stunden, veraenderung_pct, quelle, notiz. Zum Vergleich klein daneben export_diamanten mit export_quelle und export_stand.
- Masseneingabe direkt in der Zeile: speichern bei onBlur und Enter, Enter springt in dieselbe Spalte der nächsten Zeile. Speichern = upsert in `monatswerte` mit onConflict `creator_id,monat`. Zustand per Auswahl (erfasst, geprueft, nicht_gefunden). Fehler als Toast, Zeile auf den letzten Stand zurück.
- „Creator hinzufügen“: Suche in `v_creator_liste` (handle, anzeigename), legt einen Monatswert mit leeren Werten an.

**2. L5 und C6 Ziele** `/ziele`, Inhaber und Manager
- Monat wählen, Standard aktueller Monat, `?m=JJJJ-MM`.
- Netzwerkziele aus `v_ziele_netzwerk` (monat) als Karten: kennzahl (diamanten, live_tage, live_stunden, aktive_creator, neue_creator), ebene und markt, wert, quelle (TikTok, EMU), eingang, ist mit ist_stand, fortschritt_pct, summe_ziele mit sichtbarer Abweichung zum Wert, freigegeben von creatorziele.
- Inhaber: Ziel anlegen, ändern und löschen direkt in `ziele_netzwerk` (Dialog: ebene, markt, kennzahl, wert, quelle, eingang, notiz). Bei kennzahl diamanten Knopf „Verteilen“: `rpc('f_ziele_verteilen', { p_ziel_id })`, Ergebnis als Toast.
- Hinweis, wenn im laufenden Monat ab dem Tag `ziel_frist_tag` (aus `einstellungen`) kein Netzwerkziel mit kennzahl diamanten existiert: „Kein Netzwerkziel für {Monat}. Ziel beim POC anfragen.“
- Creatorziele aus `v_ziele_creator` (monat): Creator (Link zur Akte), markt, manager_email, kennzahl, vorschlag, ziel (Eingabe in der Zeile), anreiz (Text), anreiz_geldwert (nur Inhaber), status, ist, fortschritt_pct. Speichern: `rpc('f_ziel_setzen', { p_monat, p_creator_id, p_kennzahl, p_ziel, p_anreiz, p_anreiz_geldwert })`.
- Inhaber: Mehrfachauswahl und „Freigeben“: `rpc('f_ziele_freigeben', { p_ids })`. Filter status, markt, manager.
- Unter der Tabelle: „Gegenüber Creatorn keine Bonus-Prozente und keine Schwellen der Fee Policy nennen.“
- Akte Reiter Ziele (ersetzt den Platzhalter): Creatorziele dieses Creators über alle Monate, „Ziel setzen“ für den laufenden Monat.

**3. L6 Alarme** `/alarme`, Inhaber und Manager
- Liste aus `v_alarme`, Standard offen = true, Umschalter „Erledigte zeigen“, Filter art, markt, manager in der Adresse.
- Spalten: Creator (Link zur Akte), Art, Details lesbar aus `details`:
  - rueckgang: „{prozent} % Ø/Tag gegenüber Vormonat ({diamanten} in {tage} Tagen, Vormonat {vormonat})“
  - inaktiv: „Keine neuen gültigen LIVE-Tage (Monat {gueltige_tage}, Vorwoche {vorwoche}). Vormonat {tage_vormonat} Tage.“
  - ohne_erstes_live: „{live_minuten} LIVE-Minuten seit Beitritt“
  - verstoss_offen: „{art}, Einspruch bis {frist}“
- Dazu periode, erstellt_am, manager_email, bei erledigten erledigt_grund und erledigt_von.
- Aktion „Erledigt“: `rpc('f_alarm_erledigen', { p_id })` mit 10 Sekunden Rückgängig wie bei den Creator-Aktionen.
- Inhaber: Knopf „Jetzt prüfen“: `rpc('f_alarme_jetzt_pruefen')`, Ergebnis als Toast (neu, erledigt, offen).
- Hinweis: „Aufgaben zu Alarmen kommen mit Stufe S5.“

**4. L8 Verstöße** `/verstoesse`, Inhaber und Manager für ihre Creator
- Kopf aus `v_verstoesse_monat` für den laufenden Monat: „Violative Creators {violative_creators} von {schwelle}“ als Ampel (rot ab schwelle, gelb ab schwelle minus 3), dazu „unklar {unklar}“ für fehlendes Sperrende.
- Liste aus `v_verstoesse`: Creator (Link), art, Sperre von bis mit sperre_tage, gifting_sperre, quelle, einspruch_frist (lokal formatiert, dazu „noch {tage_bis_frist} Tage“), status, Badges violative und sperrende_fehlt.
- „Verstoß erfassen“: insert in `verstoesse` mit creator_id (Suche in `v_creator_liste`, Manager sehen nur ihre), art (lmg, begging, standbild, mehrfachkonto, financial, sonstige), festgestellt_am, sperre_beginn, sperre_ende, gifting_sperre, quelle (violation_center, creator_meldung), notiz. Die Frist rechnet die Datenbank.
- Inhaber: Beleg hochladen in den Bucket `emu-dokumente` unter `verstoesse/{id}/{dateiname}`, danach `beleg_pfad` setzen. Ansehen per signierter URL.
- Status ändern per Auswahl (offen, eingereicht, stattgegeben, abgelehnt, kein_einspruch) und entscheidung_am. Bei status = verfristet nur lesen: „Frist verstrichen, nicht mehr änderbar.“ Fehler 42501 verständlich anzeigen.
- Regeltext: „Frist: Ende der Sperre oder der 4. des Folgemonats 23:59 UTC, das frühere Datum. Violative Creator: Gifting-Sperre von mindestens 7 Tagen wegen LMG im Kalendermonat.“

**5. Abschluss**
`bunx tsgo --noEmit` und Build fehlerfrei. Melde geänderte Dateien und offene Punkte.
