-- EMU Cockpit · S9 · Migration emu_cockpit_s9_ui_stuetzen (06.10.2026)
-- Kleine Stützen für die Oberfläche: Standardkonto wechseln in einem Schritt, aktuelle Fassung je Steuerregel.

create or replace function emu.f_bankkonto_standard(p_id bigint)
returns void language plpgsql security definer set search_path = '' as $$
begin
  perform emu.f_nur_inhaber('setzt das Standardkonto');
  if not exists (select 1 from emu.bankkonten where id = p_id and aktiv) then
    raise exception 'Konto nicht gefunden oder nicht aktiv.' using errcode = 'P0002';
  end if;
  update emu.bankkonten set standard_rechnung = false where standard_rechnung and id <> p_id;
  update emu.bankkonten set standard_rechnung = true where id = p_id;
end $$;

create or replace view emu.v_steuerregeln with (security_invoker = true) as
select distinct on (r.code) r.code, r.version, r.bezeichnung, r.satz_pct, r.hinweis_de, r.hinweis_en, r.grundlage, r.braucht_uid, r.zm_pflicht,
       r.befreiungsgrund_pflicht, r.belegstatus, r.quelle_url, r.gueltig_ab,
       (select count(*) from emu.steuerregeln x where x.code = r.code) as fassungen
  from emu.steuerregeln r
 where r.gueltig_ab <= emu.f_heute_wien()
 order by r.code, r.version desc;

revoke all on function emu.f_bankkonto_standard(bigint) from public, anon;
grant execute on function emu.f_bankkonto_standard(bigint) to authenticated, service_role;
revoke all on emu.v_steuerregeln from anon;
grant select on emu.v_steuerregeln to authenticated;
