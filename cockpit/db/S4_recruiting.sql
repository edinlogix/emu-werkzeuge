-- =====================================================================
-- EMU Cockpit · Stufe S4 Recruiting · Datenbank (05.10.2026)
-- Volltext der Migrationen: select name, statements from supabase_migrations.schema_migrations
--                           where name like 'emu_cockpit_s4%' order by version;
-- =====================================================================

-- 1) emu_cockpit_s4_grundlagen
--    kandidaten neu: absender_konto, kontaktiert_am, kontaktiert_von, naechster_schritt,
--      beitritt_gemeldet_am/_von, ex_freigabe_am/_von/_grund, suchtext (generiert: handle + anzeigename, klein).
--    absender_konten (konto, tageslimit, warnschwelle, aktiv): emulive.official 200/150 aktiv,
--      lady_emu_live und mica_ubica007 inaktiv. Schreiben nur Inhaber.
--    absender_nutzer (email -> konto): nadirakdrc@gmail.com -> emulive.official. Die zweite Recruiterin hat keine
--      Zuordnung und wählt in der Karte (Pflichtauswahl).
--    notizen, aktivitaeten: nur Anfügen (f_nur_anfuegen). notizen.typ notiz/altbestand/system.
--    aufgaben: art wiedervorlage/beitritt_pruefen/handle_erfragen/sonstiges, Datum in der Vergangenheit gesperrt.
--    eingang: quelle unsicher/selbstmelder/nachrichtenanfrage/manuell, ein offener Eintrag je backstage_user_id.
--    vorlagen: code, titel, anlass (kaltakquise, einladung, sonstiges, podsjetnik, povratak), sprache, persona, text,
--      status entwurf/freigegeben/deaktiviert. Aus EMU Connect templates.ts übernommen, alle als Entwurf.
--      Recruiter und Manager lesen nur freigegebene.
--    leads: kandidat_handle, bearbeiter.

-- 2) emu_cockpit_s4_funktionen (alle SECURITY DEFINER mit Rollenprüfung)
--    f_kandidat_status(p_handle, p_status, p_stand, p_absender, p_naechster_schritt, p_wiedervorlage, p_notiz, p_override)
--      kontaktiert nur aus einladbar, ohne Schutzgrund, Ex nur mit Freigabe, Anzeigename Pflicht, Absender Pflicht,
--      Tageslimit (Inhaber kann übersteuern), Aktivität backstage_dm. geantwortet braucht nächsten Schritt.
--      beigetreten = „Beitritt gemeldet“ plus Prüfaufgabe in 14 Tagen. einladbar nur Inhaber.
--      Fehler mit hint: veraltet (40001), stufe, schutz, ex_mitglied, anzeigename, absender, limit, naechster_schritt, datum.
--    f_dm_heute(konto), f_kandidat_schutzgrund(handle), f_werktage_plus, f_einstellung_int, f_heute_wien
--    f_aufgabe_anlegen/_erledigen/_verschieben, f_ex_freigeben(handles[], grund), f_ex_freigabe_zuruecknehmen
--    f_eingang_melden (nur Claude ohne JWT oder Inhaber, fasst über uid zusammen), f_eingang_zuordnen, f_eingang_verwerfen
--    f_kandidat_anlegen (normalisiert TikTok-Links), f_lead_uebernehmen, f_lead_status, f_kandidat_beigetreten_aus_stats

-- 3) emu_cockpit_s4_views (security_invoker)
--    v_kandidaten_liste, v_kandidat_verlauf, v_pipeline, v_absender_heute, v_recruiting_trichter, v_maschine_tage,
--    v_maschine_laeufe, v_eingang_liste (mit vorschlaege), v_ex_mitglieder_liste, v_leads_liste, v_aufgaben_offen.
--    Trigger trg_kandidat_aufgaben (Statuswechsel) und trg_kandidat_aufgaben_neu (Anlage als geantwortet/eingeladen):
--    Wiedervorlage +2 Werktage bei geantwortet, „Beitritt prüfen“ +3 bei eingeladen, Systemaufgaben schließen bei
--    beigetreten, abgelehnt, nicht_einladbar.

-- 4) emu_cockpit_s4_notiz_bei_kontakt: p_notiz wird auch beim Kontakt gespeichert (vorher früher Rücksprung).

-- 5) emu_cockpit_s4_kontakt_zuruecknehmen
--    f_kandidat_kontakt_zuruecknehmen(p_handle): 2 Minuten, nur eigener Kontakt (Inhaber immer), zurück auf einladbar,
--    Aktivität kontakt_zurueckgenommen. absender_konto bleibt stehen, damit der Tageszähler stimmt.
--    f_dm_heute zieht zurückgenommene Kontakte des Tages ab.

-- 6) emu_cockpit_s4_pipeline_chips
--    v_pipeline: frisch_frei ohne gesperrte Ex-Mitglieder, neu ex_freigegeben und eingang_offen.
--    Die Chips der Kandidatenliste nutzen exakt diese Bedingungen.

-- 7) emu_cockpit_s4_kontakt_felder_parallel
--    Trigger trg_kandidat_kontakt_felder (before update of status, nur bei Wechsel auf kontaktiert):
--    Setzt EMU Connect den Status direkt, füllt er kontaktiert_am, kontaktiert_von (JWT-E-Mail, sonst bearbeiter)
--    und absender_konto (aus „Absender-Konto: @…“ in der Notiz, sonst absender_nutzer). Die RPC bleibt unberührt.
--    Test mit Rücknahme: beide Wege setzen alle drei Felder, Zähler 207 -> 209.

-- 8) emu_cockpit_s4_ohne_tageslimit (Entscheidung Edin 05.10.2026 „kein Limit setzen“)
--    absender_konten.tageslimit darf leer sein, alle Konten leer = keine Sperre. Zähler und Warnschwelle bleiben.
--    Test mit Rücknahme: Nadira bei 207 ohne Override kontaktiert, Antwort limit null, heute 208.

-- Tests 05.10.2026 (alle mit Rücknahme):
--   Nadira gesperrt bei „Tageslimit für emulive.official erreicht (207 von 200)“, Inhaber übersteuert.
--   veraltet, Anzeigename, Schutz (eigener_creator) blocken. Wächter-Update erzeugt Wiedervorlage.
--   Eingang: Dublette über uid, Zuordnung setzt geantwortet. Lead-Übernahme liest TikTok-Link.
--   Zurücknehmen: Zähler 207 -> 208 -> 207, fremde Recruiterin abgewiesen, zweites Zurücknehmen abgewiesen.
--   Tempo: Liste 43 ms, Zähler 36 ms, v_pipeline 73 bis 90 ms.
-- Aufgaben-Anleitungen (scheduled-tasks) erweitert, Buchungsregel unverändert:
--   emu-dm-waechter und emu-dm-waechter-morgen: uid beim Auslesen, Schritt 12 Eingang über f_eingang_melden,
--   Schritt 13 Laufprotokoll in task_laeufe (aufgabe dm-waechter). emu-nachpruefung: Laufprotokoll (aufgabe nachpruefung).
--   Testlauf mit Rücknahme: Akteur task:emu-dm-waechter, Eintrag in v_maschine_laeufe und v_maschine_tage.
-- UI S4a: Lovable 05.10.2026, Korrektur Commit a878d40 (2 Credits) nach Codeprüfung (Vorlagen-Schlüssel code statt id,
--   premium_geparkt, absender_konto, Verlaufsspalten, Beitritt = p_status beigetreten, kandidat_handle im Eingang).
--   Browserprüfung 05.10.2026 ~22:10: Pfeil runter + Enter öffnet die Karte, N und M kopieren, K ohne Absender sperrt und
--   öffnet die Auswahl, Limit 207/200 sperrt, Inhaber übersteuert. Echter K-Test an aallkaida: nächste Karte nach 355 ms
--   inklusive Datenbank. Rückgängig im Toast war hinter dem offenen Sheet nicht klickbar (Fix in S4b: Leiste + Taste U).
--   Testkontakt danach in der DB zurückgesetzt (Akteur claude:abnahme-s4a, Aktivität kontakt_zurueckgenommen),
--   Zähler wieder 207. Verlauf, Eingang, Vorlagen ok, keine Konsolenfehler, 375 px ohne seitliches Scrollen.
-- UI S4b: Lovable 05.10.2026 (Bewerbungen, Wiedervorlagen auf Mein Tag, Ex-Mitglieder, Maschine, Trichter + 4 Korrekturen),
--   Nachkorrektur Commit 84334c8 (2,6 Credits: Anzeige ohne Limit, Wiedereinblenden nach Rückgängig).
--   Browserprüfung ~22:25: alle Seiten ohne Konsolenfehler, Trichter = v_recruiting_trichter, K + Taste U an aallkaida
--   (Rücknahme über RPC durch Edins Sitzung, Zähler wieder 207).
-- Offen: Wiedervorlagen für 32 Geantwortet und 18 Eingeladen nachträglich anlegen? (Edin fragen)
-- Offen: Vorlagen freigeben (Edin), M4 alte Notizen als altbestand am Ende des Parallelbetriebs,
--   Bewerbungsformular liefert keine Zeilen (IONOS-Seite prüfen), Entscheidung zu 4 möglichen Ex-Mitgliedern.
