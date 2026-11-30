-- =====================================================================
-- EMU Cockpit · Stufe S2 · Nachträge vom 05.10.2026 (eingespielt nach S2_creator.sql)
-- =====================================================================

-- emu_cockpit_s2_laufzeit: echte Laufzeit im Protokoll des Creator-Abgleichs
alter table emu.task_laeufe alter column beginn set default clock_timestamp();
-- In emu.f_creator_abgleich wurde „ende = now()“ durch „ende = clock_timestamp()“ ersetzt.

-- emu_cockpit_s2_handle_index: lower() ist nicht leakproof, deshalb nutzte PostgreSQL
-- den Ausdrucksindex unter RLS nicht. Die Creator-Liste brauchte 525 ms, danach 21 ms.
alter table emu.streamer_stats add column username_lc text generated always as (lower(username)) stored;
create index streamer_stats_username_lc_periode_idx on emu.streamer_stats (username_lc, period_key desc);
-- Policy streamer_stats_lesen, v_creator_liste und v_creator_perioden nutzen seither username_lc.

-- emu_cockpit_s2_spalte_vormonat: pct_diamonds ist der Monatswert in Prozent des ganzen
-- Vormonats, keine Veränderung. Spalte in v_creator_liste heißt deshalb anteil_vormonat_pct.
-- Der Filter „Rückgang“ kommt mit dem tagesgenauen Vergleich in Stufe S3.

-- emu_cockpit_s2_aktueller_export (05.10.2026, nach Browserprüfung)
-- v_creator_liste mischte Werte aus alten Exporten (Jan bis Sep) mit dem Oktober. aljo._123 stand mit
-- 749.502 Diamanten aus dem Mai ganz oben. Neu: emu.f_juengste_exporte() liefert den jüngsten Wochenexport
-- je Markt (Regel wie f_creator_abgleich, Definer, nur Periodenschlüssel). Kennzahlen nur, wenn die letzte
-- Zeile des Creators aus diesem Export stammt, sonst NULL. export_periode = jüngster Export des Markts,
-- neue Spalte zuletzt_periode = letzter Export mit dem Creator. v_creator_kennzahlen.export_periode ebenso.
-- Tests: 426 Creator mit Kennzahlen, alle anderen ohne; Alex 2 Zeilen; Login ohne EMU-Rolle 0; 26 ms.

-- emu_cockpit_s2_austritt_stabil (05.10.2026): vollständiger Text in S2_austritt_stabil.sql
-- Befund: Tool _4 löscht beim Nachimport die ganze Periode und schreibt in 200er-Paketen. Der Abgleich lief
-- nach jedem Paket und sah kurz den Stand der Vorwoche. Ein bestätigter Austritt wäre dabei zu
-- fehlt_im_export geworden. Neu: creators.austritt_periode; ein Austritt bleibt, bis ein Export nach
-- austritt_periode und nach dem Austrittsdatum den Creator zeigt (dann Rückkehr mit Notiz).
-- „verlassen“ laut Backstage gilt sofort. Beitrittsdatum aus Backstage hat Vorrang vor dem geschätzten.
-- Tests: Nachimport mit altem Tool behält Austritte; angekündigter Austritt zum 05.11. bleibt in W41;
-- verlassen → laut_backstage; Rückkehr in W41 erkannt. Probelauf auf echten Daten: 0 Änderungen.
-- Dazu neues Importtool Downloads\EMU_Import_Montag_5.html: Periode per Upsert, je Markt löschen und in
-- EINER Anfrage schreiben. Test als Inhaber: 3 Abgleiche, 0 Protokolleinträge, Status unverändert.

-- W40-Nachimport mit EMU_Import_Montag_5.html durch Edin (05.10.2026, 20:23): 426 Zeilen, jetzt mit
-- Creator-ID (424), LIVE-Dauer (426) und Beitrittszeit (424). 3 Abgleiche je Markt, je 44 bis 64 ms.
-- „verlassen“ in W40: kristijan_krile_live (BK), najboljiradiouna (UK) -> ausgetreten laut_backstage.
-- 4 Konflikte „Backstage-ID gehört schon zu einem anderen Creator“: Umbenennungen in W40, die der alte
-- Import ohne ID als neue Creator angelegt hatte.

-- emu_cockpit_s2_zusammenfuehren (05.10.2026)
-- Neue RPC emu.f_creator_zusammenfuehren(behalten, aufloesen, grund): nur Inhaber oder Claude ohne JWT.
-- Hängt Handles und Zuordnungs-Verlauf um, übernimmt fehlende Angaben, löscht das Duplikat (Protokoll
-- hält die Zeile), schreibt task_laeufe und startet den Abgleich. Verweigert bei Abrechnungen, Schulden,
-- Kampagnen oder verschiedenen Backstage-IDs. Ausgeführt für:
--   auuuslander -> mitic1982, dukanelly2025 -> gurnimiga, haj.pali -> alea_noir,
--   najveci.idiot1311 -> milos_prime1. Danach 0 Konflikte.
-- Stand danach: 549 Creator, im Netzwerk 422 (BK 213, DE 112, UK 97), aktiv 99, ruhend 323,
-- fehlt_im_export 102, ausgetreten 20, ohne_export 5. 87 Creator ohne Backstage-Beitrittszeit.
