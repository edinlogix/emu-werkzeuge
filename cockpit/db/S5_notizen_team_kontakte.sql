-- =====================================================================
-- EMU Cockpit · Stufe S5 Notizen, Aufgaben, Team, Kontakte · Datenbank (05.10.2026)
-- Volltext der Migrationen: select name, statements from supabase_migrations.schema_migrations
--                           where name like 'emu_cockpit_s5%' order by version;
-- =====================================================================

-- Vorab (Auftrag Edin 05.10.2026 „ja wiedervorlagen anlegen“): 32 Wiedervorlagen für Geantwortet und
-- 18 „Beitritt prüfen“ für Eingeladen, fällig 06.10.2026, zuständig Nadira (Akteur claude:auftrag-edin).

-- 1) emu_cockpit_s5_feiertage
--    emu.feiertage (Österreich 2025–2030, 78 Tage, Ostern per f_ostersonntag). f_werktage_plus überspringt
--    Wochenende und Feiertage (Fr 23.10. + 2 = Mi 28.10., weil 26.10. Nationalfeiertag).

-- 2) emu_cockpit_s5_kontakte_team
--    partner (art tiktok_poc/dienstleister/sonstige), partner_personen (ein Hauptkontakt, mindestens ein Kanal),
--    kunden (Kundennummer K-0001 per Sequenz, nicht änderbar), kunden_personen, beziehungen (nie auf sich selbst,
--    eindeutig je Paar und Art in beiden Richtungen), termine (Status geplant/stattgefunden/ohne_ergebnis/abgesagt),
--    team_mitglieder (ergänzt public.app_users, keine Vergütung), team_einstieg (5 Schritte je Person, Trigger).
--    Kein Löschen (f_kein_loeschen), nur deaktivieren; Beziehungen darf der Inhaber entfernen. Audit auf allen.
--    RLS: Partner Inhaber, Manager lesen TikTok-POCs; Kunden Inhaber + Buchhaltung; Termine wie Partner;
--    Beziehungen Inhaber + Manager lesen; Team lesen alle EMU-Rollen.

-- 3) emu_cockpit_s5_notizen_aufgaben
--    f_darf_bezug(typ, id) für RLS (nutzt die RLS der Bezugstabellen), f_darf_bezug_fuer(email, typ, id) für Zuständige.
--    notizen: sichtbarkeit team/inhaber, quelle, korrigiert_id; Typen frei/telefon/treffen/intern/warnung/briefing
--      (+ notiz, altbestand, system). Trigger setzt Autor und Zeit, Korrektur nur Autor oder Inhaber am selben Vorgang.
--      UPDATE/DELETE für authenticated entzogen, Trigger sperrt zusätzlich für alle.
--    aktivitaeten: richtung, ergebnis (Pflicht bei Anruf/Treffen), dauer_min, wiedervorlage_am, notiz_id, quelle.
--    aufgaben: beschreibung, prio a/b/c, regel_code (eine offene je Code und Bezug), abgebrochen_*, status (generiert),
--      quelle manuell/system/regel/migration, kein Löschen. Lesen: zuständig, angelegt, Inhaber oder Zugriff auf Bezug.
--    RPCs: f_aufgabe_anlegen (9 Parameter, alte 6 benannten passen weiter), f_aufgabe_erledigen(p_id, p_notiz),
--      f_aufgabe_verschieben, f_aufgabe_wieder_oeffnen (2 Minuten, Inhaber immer), f_aufgabe_abbrechen(p_id, p_grund),
--      f_aktivitaet_erfassen.
--    Views: v_aufgaben_offen (Spalten angehängt: beschreibung, prio, regel_code, bezug_name, zustaendig_name),
--      v_mein_tag (Aufgaben, offene Alarme, offene Einspruchsfristen), v_verlauf (N4 aus allen Quellen).

-- 4) emu_cockpit_s5_team_funktionen
--    Team-Bestand: Edin, Mica (Naida), Nadira (Lady Vibe, ab 15.09.), Alex (ab 04.10., Level_UP). Einstieg für Alex offen.
--    f_team_liste (Anmeldedaten nur Inhaber), f_team_zugang (legt app_users + team_mitglieder an; Login weiter im
--    Supabase-Dashboard durch Edin), f_team_austritt, f_einstieg_schritt, f_team_auslastung (nur Inhaber),
--    f_team_ergebnisse(monat) (Inhaber alle, sonst eigene Zeile, keine Geldbeträge, Altdaten als „unbekannt“).

-- 5) emu_cockpit_s5_suche
--    f_suche(q, je_gruppe) als aufrufende Person: Creator (auch alte Handles), Kandidaten, Bewerbungen, Partner
--    (auch über Personen), Kunden (auch Kundennummer), Notiztext mit niedrigem Rang. Trigramm-Indizes.

-- 6) emu_cockpit_s5_m12_gedaechtnis (M12)
--    Partner TikTok LIVE BK (Marianna Dimitriadou), DE (Max), UK (Wanzi Li), Nordics (Fanny Höglund, Astrid,
--    Marcus Sjölander); Dienstleister EA Steuerberatung, IONOS, Superchat (nur Inhaber). Kunden K-0001 LogiX GmbH,
--    K-0002 TikTok Information Technologies UK Limited (Stammdaten folgen mit M8). Termine Jour fixe BK 28.09.,
--    05.10. (mit Notion-Link und Zusammenfassung), 12.10. geplant. 6 Aufgaben aus den Meetings, 20 „Stand unklar“-Punkte.
--    Rückweg: Aufgaben mit quelle migration abbrechen, Partner deaktivieren.

-- 7) emu_cockpit_s5_ohne_zurueckgenommene
--    f_kontakt_zurueckgenommen(handle, am): kontaktiert → einladbar binnen 10 Minuten. f_team_auslastung,
--    f_team_ergebnisse und v_maschine_tage zählen solche Kontakte nicht mehr (vorher zählten die Abnahmetests bei Edin).

-- UI: S5a (Notizen, Aktivitäten, Aufgaben, Mein Tag, Aufgabenliste, Strg K) und S5b (Partner, Kunden, Personen,
-- Beziehungen, Termine, Team) am 05.10.2026 gebaut und im Code gegengelesen, Spaltennamen stimmen.
-- Korrektur Commit d81309a (1,8 Credits): Beziehungen zeigen Namen statt IDs. Browserprüfung 05.10.2026 nach der
-- Nachprüfung bestanden: Partner-Akte, Team (5 Reiter), Mein Tag, Aufgaben, Kunden, Termine, Creator-Akte, Strg K.
-- Team-Funktionen 05.10.2026: Liste mit Login-Status, Auslastung (Nadira 50 Aufgaben, 32 Wiedervorlagen, 207 Kontakte
-- heute), Ergebnisse Oktober (Nadira 918 kontaktiert, 6 geantwortet, 8 eingeladen, Quote 0,7 %), 64 bis 143 ms.

-- Tests 05.10.2026 (mit Rücknahme): Notiz als authenticated ändern/löschen → 42501, gefälschter Autor überschrieben,
-- Inhaber-Notiz für Recruiterin unsichtbar und nicht anlegbar, fremde Korrektur 42501, Mein Tag Nadira 50 Einträge,
-- Erledigen zweimal → „Schon erledigt am … von …“, Wieder öffnen ok. Suche: Edin „huda“ 27 ms (Creator + Kandidaten),
-- „tiktok“ Creator/Kandidat/Partner/Kunde getrennt, alter Handle findet Ultimate, Nadira nur Kandidaten, Alex
-- Kandidaten + Partner ohne Kunden. Advisor: keine neue Warnung im Schema emu.
