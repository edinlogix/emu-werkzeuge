-- =====================================================================
-- EMU Cockpit · Stufe S7 Dokumente, Verträge, Vorlagen, Medien · Datenbank (06.10.2026)
-- Volltext: S7_1_dokumente.sql bis S7_6_m11_daten.sql in diesem Ordner, oder
--   select name, statements from supabase_migrations.schema_migrations where name like 'emu_cockpit_s7%' order by version;
-- Auftrag Edin 05.10.2026 ~23:50: „weiter“ (nach S6).
-- =====================================================================

-- 1) emu_cockpit_s7_dokumente (DOK1)
--    emu.dokumente: Bezug creator/partner/kunde/team/firma, Typen vertrag, vereinbarung, kyc, lohnverrechnung,
--    eingangsrechnung, bescheid, steuer (neu, für EAR und Jahresabschluss), tiktok_unterlage, sonstiges.
--    Datei, Bezug und Upload-Angaben unveränderlich. Löschen nur als Markierung mit Grund (f_dokument_loeschen).
--    Aufbewahrung per Trigger: Typen aus einstellungen.aufbewahrung_typen, 7 Jahre ab Jahresende (BAO § 132),
--    Verträge ohne Ende gesperrt, Frist wird nie kürzer, Typwechsel aus der Aufbewahrung gesperrt.
--    RLS: Inhaber alles, Manager nur tiktok_unterlage und sonstiges an eigenen Creatorn (einstellungen.dokument_typen_manager).
--    f_dokument_anlegen liest Mime und Größe aus storage.objects, Doppel-Hinweis über SHA-256 mit p_bestaetigt.
--    Speicher emu-dokumente: Pfad {bezug_typ}/{bezug_id}/…, Manager laden nur unter creator/{eigener Creator}/ hoch.
--    v_dokumente mit bezug_name und loeschbar.

-- 2) emu_cockpit_s7_vertraege (DOK2)
--    emu.vertraege: Arten laut Spezifikation, Ende nicht vor Beginn, Verlängerung nur mit Ende, kein Löschen, nur Inhaber.
--    v_vertraege: kuendigen_bis, frist_art, naechste_frist, tage_bis_frist, warnung (einstellungen.vertrag_warnung_tage 30).
--    f_vertrag_verlaengern, f_vertrag_auslaufen schreiben eine Inhaber-Notiz und erledigen die Fristaufgabe.
--    Eine angelegte Creator-Vereinbarung oder ein VIP-Vertrag erledigt „Vereinbarung fehlt“ automatisch.
--    aufgaben.art um vertrag erweitert.

-- 3) emu_cockpit_s7_regeln_verlauf
--    Nachtlauf neu mit Schritt Verträge (f_vertraege_fortschreiben: automatisch verlängern, sonst beenden).
--    f_regel_aufgaben: VERTRAG_ENDET:{id}:{frist}, einmal je Vertrag und Frist, fällig 7 Tage vor der Frist.
--    v_verlauf: dokument (hochgeladen, geloescht) und vertrag (angelegt).

-- 4) emu_cockpit_s7_vorlagen (DOK3)
--    vorlagen: art, version, platzhalter, pruef_treffer, geaendert_von, geaendert_am. Trigger: jede Inhaltsänderung legt
--    die alte Fassung in vorlagen_versionen ab, Version +1, zurück auf Entwurf. Freigabe nur ohne Reizwort
--    (einstellungen.vorlagen_reizwoerter, Prüfung mit und ohne Akzente, nur Arten aus vorlagen_pruef_arten).
--    vorlagen_vorschlaege: Team schlägt vor, f_vorschlag_entscheiden übernimmt oder lehnt ab. Kein Löschen von Vorlagen.

-- 5) emu_cockpit_s7_medien_import (DOK4, M11)
--    emu.medien: Pfad relativ zu Desktop\EMU Live Agentur, Vorschau im Bucket emu-medien (2 MB, Bilder),
--    Freigabe entwurf/freigegeben/nicht_verwenden (Sperre nur mit Grund), Rechtevermerk Pflicht, datei_status.
--    f_medium_freigabe; f_medien_dateien_pruefen für die Dateiprüfung am Rechner (nur service_role).
--    emu.datei_import mit f_datei_import_abgleich und f_datei_import_abschliessen: Upload nur bekannter Hashwerte.

-- 6) emu_cockpit_s7_m11_daten (M11)
--    35 EMU-Dokumente in der Importliste (Kopien in C:\Apps\YR2T2\emu-cockpit\import-s7\dokumente), 11 Medien mit
--    Hashwert, 11 Vorschaubilder (import-s7\medien-vorschau), 23 Aufgaben „Vereinbarung fehlt“ (fällig 30.10., Prio c),
--    4 Vorlagen-Vorschläge ohne Reizwort (prvi_kontakt, odgovor_na_upit, podsjetnik, povratak).
--    Bewusst nicht übernommen: Rechnungen an LogiX GmbH und Smart Cargo GmbH (Trennung EMU/LogiX), TikTok-Portalbelege
--    und Ausgangsrechnungen (S9), Scans ohne erkennbaren Absender (123, 99, 20260107135516, 69058341, BK+ JULI,
--    UK+ payment, UK, Zahlung Honorarnote, Canva, Tara), ausländische Registerauszüge (_raw), Kontoauszug bank99,
--    Qonto-Bestätigungen, ÖGK-Belege, KSV-Zahlungsaufforderung, USP-Zugangsbrief (Zugangsdaten), Zertifikat.png.

-- Abnahme 06.10.2026 (mit Rücknahme):
--  Vertragsende erzeugt eine Aufgabe: VIP-Vertrag Huda, Frist in 20 Tagen → „VIP-Vertrag Huda endet am 26.10.2026“,
--  fällig 19.10., zweiter Lauf legt nichts doppelt an, Verlängern erledigt sie und schreibt die Notiz.
--  Beleg unter Aufbewahrungspflicht nicht löschbar: Lohnverrechnung 05/2025 → „bis 31.12.2032, nicht löschbar“.
--  Automatische Verlängerung im Nachtlauf (+12 Monate), Ende vor Beginn gesperrt, direktes UPDATE auf dokumente 42501.
--  Alex sieht nur die TikTok-Unterlage seines Creators, keine Verträge, kein KYC-Upload. Nadira sieht keine Dokumente,
--  keine Entwürfe, kann aber vorschlagen. Freigabe von prvi_kontakt gesperrt („banovi“, „šifre“, „uplate“), nach
--  Übernahme des Vorschlags Version 2 ohne Treffer und freigebbar. Medium sperren ohne Grund abgelehnt.
--  Security Advisor: keine neue Warnung im Schema emu.

-- UI S7a 06.10.2026: Commit 88aed41 (15,4 Credits). DokumenteReiter, VertraegeBlock, /ablage (Verträge, Dokumente, Firma),
-- /verwaltung/dateien, Taste D in den Akten, Verlauf mit Dokument und Vertrag. Code gegengelesen, Spalten und RPCs stimmen.
-- Browser: Ablage, Import-Seite (Ordnerwahl mit webkitdirectory), Creator- und Kunden-Akte ok, 375 px ohne Querscrollen.
-- Import-Probe durch Claude mit m11.jpg (Vorschau LIVE-Hintergrund) über die Seite: Abgleich, Upload in emu-medien,
-- f_datei_import_abschliessen, vorschau_pfad gesetzt. Die übrigen 45 Dateien übernimmt Edin mit dem Ordner import-s7.
-- UI S7b 06.10.2026: Commit 186cc5c (9 Credits). Vorlagen mit Art, Version, Platzhaltern, markierten Reizwörtern,
-- gesperrter Freigabe, Versionen, Vorschlägen (Team) und Entscheidung (Inhaber); Medien mit Vorschau über signierte
-- Adressen, Freigabe, Sperre mit Grund, Pfad kopieren. Korrekturen: Upload nur wo erlaubt, Partei Pflicht,
-- Vertragsliste ohne Statusfilter zeigt alle. Browser: 4 offene Vorschläge, 10 Markierungen, Freigeben gesperrt,
-- 11 Medienkarten, Vorschau LIVE-Hintergrund geladen, keine Konsolenfehler, 375 px ohne Querscrollen.
-- Stufe S7 damit fertig. Offen bei Edin: Datei-Import (Ordner import-s7), Vorschläge entscheiden, Medien freigeben.
