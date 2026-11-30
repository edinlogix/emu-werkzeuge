-- EMU Cockpit · Einnahmen aus eigenen Rechnungen im Leistungsmonat (Auftrag Edin 06.10.2026)
-- Angewendet von Claude als Migration emu_cockpit_sonstige_leistungsmonat.
-- Vorher landete der Nettoanteil einer Zahlung im Monat des Zahlungstags. Jetzt zählt der Leistungszeitraum der Rechnung.
-- Ohne Leistungszeitraum bleibt der Zahlungstag maßgeblich. Ist der Monat abgeschlossen, greift wie bisher der laufende Monat.
do $$
declare
  v_alt text := 'v_pid := emu.f_periode_sichern(z.datum);';
  v_neu text := 'v_pid := emu.f_periode_sichern(coalesce(b.leistung_von, z.datum));';
  v_def text;
begin
  v_def := pg_get_functiondef('emu.f_beleg_zahlungen_nachziehen(bigint,bigint)'::regprocedure);
  if position(v_alt in v_def) = 0 then
    raise exception 'Stelle in f_beleg_zahlungen_nachziehen nicht gefunden.';
  end if;
  execute replace(v_def, v_alt, v_neu);
  if position(v_neu in pg_get_functiondef('emu.f_beleg_zahlungen_nachziehen(bigint,bigint)'::regprocedure)) = 0 then
    raise exception 'Selbstprüfung: neue Regel nicht aktiv.';
  end if;
end $$;

-- Datenkorrektur, als SQL mit Akteur claude:auftrag-edin-leistungsmonat ausgeführt:
-- EMU-2026-001 von August nach Juli, EMU-2026-002 von September nach August, EMU-2026-003 von Oktober nach September.
-- update emu.promet_income i set period_id = emu.f_periode_sichern(b.leistung_von)
--   from emu.belege b
--  where i.beleg_id = b.id and i.art = 'sonstige' and b.nummer in ('EMU-2026-001', 'EMU-2026-002', 'EMU-2026-003');
