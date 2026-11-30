-- EMU Cockpit · Sprache aus dem Team-Profil gilt auch für den Login (Auftrag Edin 06.10.2026)
-- Angewendet von Claude als Migration emu_cockpit_sprache_team_login.
-- Fund: Das Cockpit nimmt die Sprache aus public.app_users über emu.f_mein_zugang. f_team_zugang schrieb die Sprache
-- bei bestehendem Login nur ins Team-Profil. Naida und Nadira hatten im Team bs, im Login de, und hätten Deutsch gesehen.
-- Umgekehrt schreibt die Sprachwahl im Cockpit jetzt auch ins Team-Profil, damit beide Felder gleich bleiben.
do $$
declare
  v_def text;
  v_alt1 text := 'on conflict (email, firma) do update set rolle = excluded.rolle, aktiv = true;';
  v_neu1 text := 'on conflict (email, firma) do update set rolle = excluded.rolle, aktiv = true, sprache = excluded.sprache;';
  v_alt2 text := E'  return p_sprache;\nend';
  v_neu2 text := E'  update emu.team_mitglieder set sprache = p_sprache\n   where email = emu.f_meine_email() and sprache is distinct from p_sprache;\n  return p_sprache;\nend';
begin
  v_def := pg_get_functiondef('emu.f_team_zugang(text,text,text,text,text,text,date)'::regprocedure);
  if position(v_alt1 in v_def) = 0 then raise exception 'Stelle in f_team_zugang nicht gefunden.'; end if;
  execute replace(v_def, v_alt1, v_neu1);

  v_def := pg_get_functiondef('emu.f_sprache_setzen(text)'::regprocedure);
  if position(v_alt2 in v_def) = 0 then raise exception 'Stelle in f_sprache_setzen nicht gefunden.'; end if;
  execute replace(v_def, v_alt2, v_neu2);

  if position(v_neu1 in pg_get_functiondef('emu.f_team_zugang(text,text,text,text,text,text,date)'::regprocedure)) = 0
     or position('update emu.team_mitglieder set sprache' in pg_get_functiondef('emu.f_sprache_setzen(text)'::regprocedure)) = 0 then
    raise exception 'Selbstprüfung: neue Regel nicht aktiv.';
  end if;
end $$;

-- Datenkorrektur, als SQL mit Akteur claude:auftrag-edin-sprache-bs ausgeführt (2 Zeilen, de -> bs):
-- update public.app_users a set sprache = t.sprache from emu.team_mitglieder t
--  where a.firma = 'emu' and a.email = t.email and a.email in ('naida.kadric@icloud.com', 'nadirakdrc@gmail.com')
--    and t.sprache = 'bs' and a.sprache = 'de';
-- Test mit Rücknahme: f_mein_zugang liefert für beide bs. Umschalten auf de ändert Login und Team-Profil gemeinsam.
-- Geprüft am veröffentlichten Bundle: 2.094 Texte in de und bs, keine Lücke, keine abweichenden Platzhalter,
-- kein fester deutscher Text im Code. EMU Connect liest die Sprache aus dem Login nicht, die App ist nur bosnisch.
