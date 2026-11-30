-- EMU Cockpit · S10 · Abzüge einer stornierten Schlussrechnung bleiben erhalten (Nachvollziehbarkeit, Storno-PDF),
-- die Anzahlungen sind trotzdem wieder frei. Eindeutigkeit nur noch unter nicht stornierten Schlussrechnungen.
-- Migration emu_cockpit_s10_abzuege_bleiben (angewendet 06.10.2026)

alter table emu.beleg_abzuege drop constraint if exists beleg_abzuege_anzahlung_id_key;

create or replace function emu.f_abzug_pruefen()
returns trigger language plpgsql set search_path = '' as $$
begin
  if exists (select 1 from emu.beleg_abzuege x join emu.belege s on s.id = x.schluss_id
              where x.anzahlung_id = new.anzahlung_id and x.schluss_id <> new.schluss_id and s.status <> 'storniert') then
    raise exception 'Eine Anzahlung steckt schon in einer anderen Schlussrechnung.' using errcode = '23505';
  end if;
  return new;
end $$;
create trigger beleg_abzuege_pruefen before insert or update on emu.beleg_abzuege for each row execute function emu.f_abzug_pruefen();

do $$
declare
  d text := pg_get_functiondef('emu.f_schluss_abzuege_setzen(bigint, bigint[])'::regprocedure);
  a text := $a$  if exists (select 1 from emu.beleg_abzuege x where x.anzahlung_id = any (coalesce(p_anzahlung_ids, '{}')) and x.schluss_id <> p_schluss_id) then$a$;
  n text := $n$  if exists (select 1 from emu.beleg_abzuege x join emu.belege y on y.id = x.schluss_id
              where x.anzahlung_id = any (coalesce(p_anzahlung_ids, '{}')) and x.schluss_id <> p_schluss_id and y.status <> 'storniert') then$n$;
  d2 text := pg_get_functiondef('emu.f_beleg_stornieren(bigint, text)'::regprocedure);
  a2 text := $a$  -- Anzahlungen einer stornierten Schlussrechnung sind wieder frei
  delete from emu.beleg_abzuege where schluss_id = o.id;
$a$;
  a3 text := $a$  delete from emu.beleg_abzuege where schluss_id = o.id;
$a$;
  d3 text := pg_get_functiondef('emu.f_beleg_korrigieren(bigint, text)'::regprocedure);
begin
  if (length(d) - length(replace(d, a, ''))) / length(a) <> 1 then
    raise exception 'f_schluss_abzuege_setzen: Textstelle nicht gefunden.';
  end if;
  execute replace(d, a, n);
  if position(a2 in d2) > 0 then
    execute replace(d2, a2, '');
  elsif (length(d2) - length(replace(d2, a3, ''))) / length(a3) = 1 then
    execute replace(d2, a3, '');
  else
    raise exception 'f_beleg_stornieren: Textstelle nicht gefunden.';
  end if;
end $$;
