-- Teil 2 (22.10.2026): Alarm „inaktiv“ über mindestens 7 Tage, Monitor ohne Bewegung in Perioden unter 3 Tagen,
-- Creator-Liste nimmt den jüngsten Export nach Stichtag. Änderung per Textersatz, bricht ab, wenn ein Muster fehlt.
do $mig$
declare
  d text;
begin
  -- Alarm „inaktiv“: Vergleich mit dem Stand von mindestens 7 Tagen vorher, nicht mit dem Vortag
  d := pg_get_functiondef('emu.f_alarme_pruefen'::regproc);
  if position('p2.stichtag < x.stichtag' in d) = 0 then raise exception 'f_alarme_pruefen: Muster fehlt'; end if;
  execute replace(d, 'p2.stichtag < x.stichtag', 'p2.stichtag <= x.stichtag - 7');

  -- Monitor je Creator: Delta und Bewegung erst ab 3 Tagen im Zeitraum
  d := pg_get_viewdef('emu.v_monitor_creator'::regclass, true);
  if position('WHEN vergleich_roh > 0::numeric THEN round((pro_tag_roh' in d) = 0
     or position('WHEN vergleich_roh >= 3000::numeric AND gueltige_tage = 0' in d) = 0 then
    raise exception 'v_monitor_creator: Muster fehlt';
  end if;
  d := replace(d, 'WHEN vergleich_roh > 0::numeric THEN round((pro_tag_roh',
                  'WHEN tage >= 3 AND vergleich_roh > 0::numeric THEN round((pro_tag_roh');
  d := replace(d, 'WHEN vergleich_roh >= 3000::numeric AND gueltige_tage = 0',
                  'WHEN tage < 3 THEN NULL::text WHEN vergleich_roh >= 3000::numeric AND gueltige_tage = 0');
  execute 'create or replace view emu.v_monitor_creator with (security_invoker = true) as ' || d;

  -- Monitor je Markt: Delta erst ab 3 Tagen im Zeitraum
  d := pg_get_viewdef('emu.v_monitor_markt'::regclass, true);
  if position('WHEN vergleich_roh > 0::numeric THEN round((pro_tag_roh' in d) = 0 then
    raise exception 'v_monitor_markt: Muster fehlt';
  end if;
  d := replace(d, 'WHEN vergleich_roh > 0::numeric THEN round((pro_tag_roh',
                  'WHEN tage >= 3 AND vergleich_roh > 0::numeric THEN round((pro_tag_roh');
  execute 'create or replace view emu.v_monitor_markt with (security_invoker = true) as ' || d;

  -- Creator-Liste: jüngste Zeile nach Stichtag statt nach Schlüsseltext
  d := pg_get_viewdef('emu.v_creator_liste'::regclass, true);
  if position('ORDER BY st.period_key DESC' in d) = 0 then raise exception 'v_creator_liste: Muster fehlt'; end if;
  d := replace(d, 'ORDER BY st.period_key DESC', 'ORDER BY emu.f_periode_stichtag(st.period_key) DESC, st.period_key DESC');
  execute 'create or replace view emu.v_creator_liste with (security_invoker = true) as ' || d;
end
$mig$;
