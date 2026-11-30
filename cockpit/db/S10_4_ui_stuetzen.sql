-- EMU Cockpit · S10 · Stützen für die Oberfläche (Migration emu_cockpit_s10_ui_stuetzen)
-- Logik bleibt in der Datenbank, die Oberfläche zeigt nur an:
-- 1. f_anzahlungen_waehlbar: welche Anzahlungen eine Schlussrechnung absetzen darf, gleiche Regeln wie f_schluss_abzuege_setzen
-- 2. f_rechte_liste und f_export_recht_setzen: Seite Rechte (AU2, AU4), Export nur Inhaber oder Buchhaltung mit Recht
-- 3. f_audit_tabellen: Filterliste für die Seite Audit-Log (AU3)

create or replace function emu.f_anzahlungen_waehlbar(p_schluss_id bigint)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare
  s emu.belege%rowtype;
begin
  perform emu.f_nur_inhaber('setzt Anzahlungen ab');
  select * into s from emu.belege where id = p_schluss_id;
  if not found or s.art <> 'schlussrechnung' then
    raise exception 'Nur für Schlussrechnungen.' using errcode = '22023';
  end if;
  return coalesce((select jsonb_agg(jsonb_build_object(
      'id', a.id, 'nummer', a.nummer, 'art', a.art, 'datum', a.ausstellungsdatum, 'leistung_von', a.leistung_von, 'leistung_bis', a.leistung_bis,
      'netto', a.netto, 'steuer', a.steuer, 'brutto', a.brutto, 'waehrung', a.waehrung, 'bezahlt_eur', l.bezahlt_eur,
      'gewaehlt', exists (select 1 from emu.beleg_abzuege x where x.schluss_id = s.id and x.anzahlung_id = a.id),
      'belegt_in', (select coalesce(y.nummer, 'Entwurf') from emu.beleg_abzuege x join emu.belege y on y.id = x.schluss_id
                     where x.anzahlung_id = a.id and x.schluss_id <> s.id and y.status <> 'storniert' limit 1))
      order by a.ausstellungsdatum, a.nummer)
    from emu.belege a left join emu.v_belege_liste l on l.id = a.id
   where a.art in ('anzahlung', 'teilrechnung') and a.status not in ('entwurf', 'storniert')
     and a.empfaenger_typ is not distinct from s.empfaenger_typ and a.empfaenger_id is not distinct from s.empfaenger_id
     and a.waehrung = s.waehrung and a.steuerregel_code = s.steuerregel_code), '[]'::jsonb);
end $$;

create or replace function emu.f_rechte_liste()
returns table(email text, anzeigename text, rolle text, aktiv boolean, export_erlaubt boolean, export_wirksam boolean)
language plpgsql stable security definer set search_path = '' as $$
begin
  perform emu.f_nur_inhaber('sieht die Rechte');
  return query
    select au.email, coalesce(t.anzeigename, au.email), au.rolle, au.aktiv, coalesce(au.export_erlaubt, false),
           au.aktiv and (au.rolle = 'admin' or (au.rolle = 'buchhaltung' and coalesce(au.export_erlaubt, false)))
      from public.app_users au
      left join emu.team_mitglieder t on lower(t.email) = lower(au.email)
     where au.firma = 'emu'
     order by au.aktiv desc, au.rolle, au.email;
end $$;

create or replace function emu.f_export_recht_setzen(p_email text, p_erlaubt boolean)
returns void language plpgsql security definer set search_path = '' as $$
begin
  perform emu.f_nur_inhaber('vergibt Exportrechte');
  update public.app_users set export_erlaubt = coalesce(p_erlaubt, false)
   where lower(email) = lower(btrim(coalesce(p_email, ''))) and firma = 'emu';
  if not found then
    raise exception 'Kein EMU-Zugang mit dieser E-Mail.' using errcode = 'P0002';
  end if;
end $$;

create or replace function emu.f_audit_tabellen()
returns table(tabelle text, anzahl bigint, zuletzt timestamptz)
language plpgsql stable security definer set search_path = '' as $$
begin
  perform emu.f_nur_inhaber('liest das Audit-Log');
  return query select a.tabelle, count(*), max(a.am) from emu.audit a group by a.tabelle order by a.tabelle;
end $$;

revoke all on function emu.f_anzahlungen_waehlbar(bigint), emu.f_rechte_liste(), emu.f_export_recht_setzen(text, boolean), emu.f_audit_tabellen()
  from public, anon;
grant execute on function emu.f_anzahlungen_waehlbar(bigint), emu.f_rechte_liste(), emu.f_export_recht_setzen(text, boolean), emu.f_audit_tabellen()
  to authenticated, service_role;
