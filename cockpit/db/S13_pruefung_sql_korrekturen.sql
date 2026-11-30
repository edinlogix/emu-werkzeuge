-- EMU Cockpit · SQL-Korrekturen aus dem Prüfbericht vom 12.10.2026 (Auftrag Edin „fang mit den SQL Korrekturen an“)
-- Angewendet von Claude als sieben Migrationen, Reihenfolge wie hier. Volltext:
--   select name, statements from supabase_migrations.schema_migrations where version >= '20261012' order by version;

-- 1) logix_zeit_policies_nur_team (Befund 2): EMU-Logins lasen LogiX-Personaldaten, die Lese-Policies prüften nichts.
alter policy ma_select on logix.zeit_mitarbeiter
  using ((select logix.f_ist_team()) or (select logix.f_zeit_ist_admin()) or email = (select auth.email()));
alter policy a_select on logix.zeit_abwesenheiten
  using ((select logix.f_ist_team()) or (select logix.f_zeit_ist_admin()) or mitarbeiter_id = (select logix.f_zeit_meine_id()));
alter policy f_select on logix.zeit_feiertage
  using ((select logix.f_ist_team()) or (select logix.f_zeit_ist_admin()) or (select logix.f_zeit_meine_id()) is not null);
-- Geprüft: Alex (EMU-Manager) sieht 0 Zeilen, LogiX-Nutzer a.bakic sieht die eigene Zeile und 37 Feiertage.
-- Offen, gehört in eine LogiX-Sitzung: logix.rundkurs_partner und logix.challenge_tv sind für alle authenticated lesbar,
-- darüber liefern v_rundkurs_challenge (11 Zeilen) und v_challenge_rangliste (6) auch EMU-Logins Daten. Keine Personaldaten.

-- 2) app_users_grants_einschraenken (Befund 32)
revoke all on public.app_users from anon;
revoke insert, update, delete, truncate, references, trigger on public.app_users from authenticated;
grant select on public.app_users to authenticated;

-- 3) emu_leads_formular_insert_grant (Befund 8): Policy leads_formular ohne INSERT-Grant, Bewerbungsformular seit 19.08. tot.
grant insert (quelle, name, email, telefon, land, region, tiktok, follower, erfahrung, zeit, ziele, geworben_von, status)
  on emu.leads to anon;
-- plus usage auf der id-Sequenz, falls vorhanden. Geprüft per anon-Insert mit Rücknahme.

-- 4) emu_belege_loeschschutz_always (Befund 9)
alter table emu.belege enable always trigger belege_loeschschutz;

-- 5) emu_audit_trigger_nachtrag (Befund 34): trg_audit auf alarme, feiertage, live_sitzungen (alle Aktionen)
--    und streamer_stats (nur update, delete; die Wochenimporte stehen in streamer_periods).

-- 6) emu_indizes_fremdschluessel (Befund 47)
create index if not exists settlements_regel_id_idx on emu.settlements (regel_id);
create index if not exists settlements_monatswert_id_idx on emu.settlements (monatswert_id);
create index if not exists belege_periode_id_idx on emu.belege (periode_id);
create index if not exists belege_settlement_id_idx on emu.belege (settlement_id);
create index if not exists zahlungen_settlement_id_idx on emu.zahlungen (settlement_id);
create index if not exists expenses_period_id_idx on emu.expenses (period_id);
create index if not exists debts_creator_id_idx on emu.debts (creator_id);
create index if not exists debt_payments_debt_id_idx on emu.debt_payments (debt_id);
drop index if exists emu.aktivitaeten_bezug_idx;   -- Doppel von aktivitaeten_bezug
drop index if exists emu.notizen_bezug_idx;        -- Doppel von notizen_bezug

-- 7) emu_v_guv_rundung (Befund 46): in v_guv sum(round(...)) durch round(sum(...)) ersetzt, security_invoker bleibt.
--    Juni 2026 brutto_auszahlungen jetzt 2.955,74 statt 2.955,75.

-- Bewusst NICHT geändert (Entscheidung Edin nötig):
-- Befund 33 Storage-Buckets leadlisten und tools sind öffentlich; könnten von Website oder n8n genutzt werden.
-- public.import_staging_* mit anonymem Insert gehören zum LogiX-Import.
