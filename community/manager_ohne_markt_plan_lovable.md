# Plan Lovable 08.11.2026: Manager ohne Marktgrenze (Migration 0021)
Quelle: send_message plan_mode umsg_01m6x35re2ez2smxj6htc6gmt4, Commit 4cee4fb, 1 Credit, Plan-Karte plan--show event main:agent#00000000011822#tcb:IWINGCXS. Kurzfassung, Original in .lovable/plan.md im Projekt.

- Befund: 1 echtes Profil (Admin), noch keine Manager.
- Kern: darf_markt_verwalten = Admin oder aktiver Manager, Markt ignoriert; Name/Signatur bleiben, 10 Aufrufer ziehen mit.
- Neue Schutzregel: mitglied_setzen und handle_aendern mit Ziel Manager und Aufrufer nicht Admin -> KEIN_RECHT. Lücke heute: Manager kann anderen Manager im selben Markt sperren und Handle ändern.
- _mein_markt-Funktionen: _studio_darf, backstage_info/_suchen, beitrag_speichern, kampagne_speichern/_status_setzen, kommentar_entfernen, frage_stellen, manager_dashboard, onboarding_statistik, schulung_stand_mitglieder, quiz_frage_speichern, schulung_kurs_speichern, match_* -> ganze Gemeinschaft.
- Unverändert Mitgliederlogik: schulung_uebersicht/_lektion/_pruefen, kampagne_teilnehmen, lernpfad_stand, schulung_kurs_stand, code_einloesen, wunsch_annehmen, studio_einreichen, schulung_lektion_speichern, Trigger tg_beitrag_veroeffentlicht, tg_kampagne_aktiv.
- Policies: einladungscodes -> Staff liest alle Codes; handle_aenderungen -> alle Staff.
- Sichten: kommentare_sicht, abgleich_sicht ohne Staff-Marktbezug; Markt-Spalten bleiben.
- Benachrichtigungen: alle aktiven Manager und Admins, je Person eine; Liste der Stellen im Bericht.
- Codes: p_ohne_abgleich (nur Admin) erlaubt leeren Markt, intern Profilmarkt des Admins als Platzhalter; Marktwahl verschwindet in der Maske bei „ohne Abgleich“.
- UI Staff: Marktfilter/„dein Markt“ weg in Admin Start, Mitglieder, Matches, Extern, Kampagnen, Beiträge, Codes, Akademija, Quiz, Studio, Backstage provjera; staffDarfMatch nur Rolle; Marktspalte als Info bleibt.
- Rechtstexte: Datenschutz Punkt 3 ohne Manager-Markt, beim Bau prüfen.
- AGENTS.md, drizzle/AGENTS.md, Memory Teil-B/D-Regeln anpassen.
- Tests: Zählungen vorher/nachher; rls-check umdrehen + neue Fälle; Benachrichtigungstests ohne echte Staff-Empfänger; Vitest staffDarfMatch; 375-px-Klicktest; Push pausieren.
- Offene Fragen: 1 Kommentar-Knopf für Manager (Empfehlung ja); 2 Platzhaltermarkt ok?; 3 Manager sperren Manager (Empfehlung nein); 4 Pokal-Schalter weiter offen?
- Credits: DB ~5, UI ~4, Tests ~5, Summe ~14.
