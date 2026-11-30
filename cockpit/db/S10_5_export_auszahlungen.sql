-- EMU Cockpit · S10 · Buchhaltungsexport: bezahlte Auszahlungen ohne Zahlungsdatum (Übernahme aus dem Excel) nach Abrechnungsmonat
-- Migration emu_cockpit_s10_export_auszahlungen (angewendet 06.10.2026)
do $$
declare
  d text := pg_get_functiondef('emu.f_export_buchhaltung(date, date)'::regprocedure);
  a text := $a$from emu.v_abrechnung_zeilen a where a.status = 'bezahlt' and a.bezahlt_am between p_von and p_bis), '[]'::jsonb),$a$;
  n text := $n$from emu.v_abrechnung_zeilen a where a.status = 'bezahlt'
        and (a.bezahlt_am between p_von and p_bis or (a.bezahlt_am is null and a.monat between p_von and p_bis))), '[]'::jsonb),$n$;
  a2 text := $a$'betrag_eur', a.bezahlt_eur, 'zahlungsweg', a.zahlungsweg, 'notiz', a.zahlung_notiz) order by a.bezahlt_am, a.name)$a$;
  n2 text := $n$'betrag_eur', a.bezahlt_eur, 'zahlungsweg', a.zahlungsweg, 'notiz', a.zahlung_notiz,
        'hinweis', case when a.bezahlt_am is null then 'Zahlungsdatum fehlt (Übernahme aus dem Excel), zugeordnet nach Abrechnungsmonat' end)
        order by a.monat, a.bezahlt_am, a.name)$n$;
begin
  if (length(d) - length(replace(d, a, ''))) / length(a) <> 1 or (length(d) - length(replace(d, a2, ''))) / length(a2) <> 1 then
    raise exception 'f_export_buchhaltung: Textstelle nicht genau einmal gefunden.';
  end if;
  execute replace(replace(d, a, n), a2, n2);
end $$;
