-- EMU Cockpit · S8 · Migration emu_cockpit_s8_ausgabe_verwerfen (06.10.2026)
-- AB8: unbezahlte Ausgabe (etwa ein unnötiger Vorschlag) verwerfen. Bezahlte bleiben, der Monat muss offen sein (Trigger f_periode_gesperrt).
create or replace function emu.f_ausgabe_verwerfen(p_id uuid)
returns void language plpgsql security definer set search_path = '' as $$
begin
  perform emu.f_nur_inhaber('pflegt Ausgaben');
  delete from emu.expenses where id = p_id and bezahlt_am is null;
  if not found then
    raise exception 'Nur unbezahlte Ausgaben lassen sich verwerfen.' using errcode = '22023';
  end if;
end $$;
revoke all on function emu.f_ausgabe_verwerfen(uuid) from public, anon;
grant execute on function emu.f_ausgabe_verwerfen(uuid) to authenticated, service_role;
