-- EMU Cockpit · S9 · Migration emu_cockpit_s9_testbelege_entfernen (06.10.2026)
-- Abnahmetests „100 lückenlose Nummern“: 100 Belege 2099 (nacheinander) und 100 Belege 2098 (zwölf pg_cron-Jobs gleichzeitig,
-- zwei davon mit Rücknahme) wieder entfernt. Nur Quelle test und Nummern EMU-2098/2099, sonst Abbruch.
-- Löschschutz und Nummernkreis-Schutz nur für diese Migration ausgesetzt.

do $$
begin
  if exists (select 1 from emu.belege where quelle = 'test' and (nummer is null or nummer !~ '^EMU-209[89]-[0-9]{3}$')) then
    raise exception 'Unerwartete Testbelege gefunden, nichts gelöscht.';
  end if;
  if exists (select 1 from emu.belege b where b.quelle <> 'test' and (b.bezug_beleg_id in (select id from emu.belege where quelle = 'test')
                                                                       or b.storniert_durch in (select id from emu.belege where quelle = 'test'))) then
    raise exception 'Echte Belege verweisen auf Testbelege, nichts gelöscht.';
  end if;
  perform set_config('emu.beleg_intern', 'on', true);
  alter table emu.belege disable trigger belege_loeschschutz;
  delete from emu.beleg_positionen where beleg_id in (select id from emu.belege where quelle = 'test');
  delete from emu.belege where quelle = 'test';
  alter table emu.belege enable trigger belege_loeschschutz;
  alter table emu.nummernkreise disable trigger nummernkreise_kein_loeschen;
  delete from emu.nummernkreise where jahr in (2098, 2099);
  alter table emu.nummernkreise enable trigger nummernkreise_kein_loeschen;
  perform set_config('emu.beleg_intern', 'off', true);
end $$;
