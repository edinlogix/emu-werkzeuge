-- EMU Cockpit · S8 · Migration emu_cockpit_s8_schema (06.10.2026)
-- AB1 bis AB10: Erweiterung der Promet-Tabellen, Abrechnungsregeln, Lohn, Abgleich, Sperre abgeschlossener Monate.

-- Enum-Werte gestundet, steuerberatung, teamhonorar: eigene Migration emu_cockpit_s8_enums (vorher angewendet).

-- AB2 Kurse und AB10 Abschluss
alter table emu.periods
  add column if not exists fx_einnahmen_usd_eur numeric(8,4),
  add column if not exists fx_km_eur numeric(10,5) not null default 1.95583,
  add column if not exists kurse_bestaetigt_am timestamptz,
  add column if not exists kurse_bestaetigt_von text,
  add column if not exists abgeschlossen_am timestamptz,
  add column if not exists abgeschlossen_von text,
  add column if not exists quelle text;
comment on column emu.periods.fx_usd_eur is 'Auszahlungskurs USD zu EUR (Creator-Anteile).';
comment on column emu.periods.fx_einnahmen_usd_eur is 'Einnahmenkurs USD zu EUR für den TikTok-Bonus. Leer heißt: wie der Auszahlungskurs.';

-- Februar bis Juli standen ohne Wirkung auf abgeschlossen. Für die Übernahme M6 wieder offen, Januar bleibt abgeschlossen.
update emu.periods set status = 'offen' where year = 2026 and month between 2 and 7;

-- AB3 Monatsabrechnung, AB5 Stundung, AB6 Auszahlung
alter table emu.settlements
  add column if not exists liste text check (liste is null or liste in ('BK', 'DE', 'UK', 'AGENTI', 'KAMPANIJE')),
  add column if not exists brutto_eur numeric(18,6),
  add column if not exists regel_id bigint,
  add column if not exists monatswert_id bigint references emu.monatswerte (id),
  add column if not exists stundung_bis date,
  add column if not exists stundung_grund text,
  add column if not exists stundung_vereinbart_am date,
  add column if not exists stundung_vereinbart_mit text,
  add column if not exists bezahlt_am date,
  add column if not exists bezahlt_eur numeric(14,2),
  add column if not exists zahlungsweg text,
  add column if not exists zahlung_notiz text,
  add column if not exists hinweis text,
  add column if not exists quelle text not null default 'cockpit',
  add column if not exists excel_zeile int;
comment on column emu.settlements.brutto_eur is 'Brutto-Anteil in EUR mit vollen Nachkommastellen. payout_eur ist der auf Cent gerundete Wert.';

-- AB7 Einnahmen
alter table emu.promet_income
  add column if not exists art text not null default 'bonus' check (art in ('bonus', 'sonstige')),
  add column if not exists status text not null default 'geschaetzt' check (status in ('geschaetzt', 'eingereicht', 'bezahlt')),
  add column if not exists eingang_eur numeric(14,2),
  add column if not exists eingang_am date,
  add column if not exists beleg_id bigint,
  add column if not exists quelle text not null default 'cockpit';
alter table emu.promet_income alter column region drop not null;
alter table emu.promet_income add constraint promet_income_region_bei_bonus check (art <> 'bonus' or region is not null);
create unique index if not exists promet_income_eindeutig on emu.promet_income (period_id, region, art) where art = 'bonus';

-- AB8 Ausgaben
alter table emu.expenses
  add column if not exists bezahlt_am date,
  add column if not exists partner_id bigint references emu.partner (id),
  add column if not exists netto_eur numeric(14,2),
  add column if not exists vorsteuer_eur numeric(14,2),
  add column if not exists dokument_id bigint references emu.dokumente (id),
  add column if not exists quelle text not null default 'cockpit';

-- AB4 Schulden
alter table emu.debts
  add column if not exists status text not null default 'offen' check (status in ('offen', 'getilgt')),
  add column if not exists grund text,
  add column if not exists quelle text not null default 'cockpit';

-- Teamhonorar sieht nur der Inhaber
drop policy if exists expenses_lesen on emu.expenses;
create policy expenses_lesen on emu.expenses for select to authenticated using (
  (select emu.f_ist_inhaber())
  or ((select emu.f_hat_rolle(array['buchhaltung'])) and category <> 'teamhonorar')
);

-- AB1 Abrechnungsregeln
create table emu.abrechnungsregeln (
  id bigint generated always as identity primary key,
  creator_id uuid not null references emu.creators (id),
  basis text not null check (basis in ('usd_bonus', 'match_coins', 'fix_eur')),
  anteil_pct numeric(6,3) check (anteil_pct is null or (anteil_pct > 0 and anteil_pct <= 100)),
  betrag_eur numeric(14,2) check (betrag_eur is null or betrag_eur >= 0),
  gueltig_ab date not null,
  gueltig_bis date,
  quelle text not null,
  dokument_id bigint references emu.dokumente (id),
  erfasst_von text not null default emu.f_akteur(),
  erfasst_am timestamptz not null default now(),
  constraint abrechnungsregeln_zeitraum check (gueltig_bis is null or gueltig_bis >= gueltig_ab),
  constraint abrechnungsregeln_wert check ((basis = 'fix_eur' and betrag_eur is not null) or (basis <> 'fix_eur' and anteil_pct is not null))
);
create index abrechnungsregeln_creator on emu.abrechnungsregeln (creator_id, gueltig_ab);
comment on table emu.abrechnungsregeln is 'AB1: Anteil je Creator, versioniert über gueltig_ab und gueltig_bis, ohne Überlappung.';

create or replace function emu.f_regel_ohne_ueberlappung()
returns trigger language plpgsql set search_path = '' as $$
begin
  new.erfasst_von := coalesce(new.erfasst_von, emu.f_akteur());
  if exists (select 1 from emu.abrechnungsregeln r
              where r.creator_id = new.creator_id and r.id <> coalesce(new.id, -1)
                and daterange(r.gueltig_ab, coalesce(r.gueltig_bis, 'infinity'::date), '[]')
                    && daterange(new.gueltig_ab, coalesce(new.gueltig_bis, 'infinity'::date), '[]')) then
    raise exception 'Zwei Regeln für denselben Creator überlappen sich. Bitte die alte Regel zuerst beenden.' using errcode = '23P01';
  end if;
  return new;
end $$;
create trigger abrechnungsregeln_ohne_ueberlappung before insert or update on emu.abrechnungsregeln
  for each row execute function emu.f_regel_ohne_ueberlappung();
create trigger abrechnungsregeln_kein_loeschen before delete on emu.abrechnungsregeln
  for each row execute function emu.f_kein_loeschen();
create trigger trg_audit after insert or delete or update on emu.abrechnungsregeln
  for each row execute function emu.f_audit('id');
alter table emu.abrechnungsregeln enable row level security;
create policy abrechnungsregeln_lesen on emu.abrechnungsregeln for select to authenticated
  using ((select emu.f_hat_rolle(array['admin', 'buchhaltung'])));
create policy abrechnungsregeln_schreiben on emu.abrechnungsregeln for insert to authenticated with check ((select emu.f_ist_inhaber()));
create policy abrechnungsregeln_aendern on emu.abrechnungsregeln for update to authenticated
  using ((select emu.f_ist_inhaber())) with check ((select emu.f_ist_inhaber()));
grant select, insert, update on emu.abrechnungsregeln to authenticated;

alter table emu.settlements add constraint settlements_regel_fk foreign key (regel_id) references emu.abrechnungsregeln (id);

-- AB8 Lohn, nur Inhaber
create table emu.lohn_details (
  id bigint generated always as identity primary key,
  expense_id uuid references emu.expenses (id),
  monat date not null check (monat = date_trunc('month', monat)::date),
  person_email text,
  brutto numeric(14,2), netto numeric(14,2),
  sv_aga numeric(14,2), bv numeric(14,2), db numeric(14,2), dz numeric(14,2), kommst numeric(14,2),
  abgabe_oegk numeric(14,2), abgabe_fa numeric(14,2), abgabe_gemeinde numeric(14,2),
  dokument_id bigint references emu.dokumente (id),
  quelle text not null default 'cockpit',
  erfasst_von text not null default emu.f_akteur(),
  erfasst_am timestamptz not null default now()
);
create trigger trg_audit after insert or delete or update on emu.lohn_details
  for each row execute function emu.f_audit('id');
alter table emu.lohn_details enable row level security;
create policy lohn_details_inhaber on emu.lohn_details for all to authenticated
  using ((select emu.f_ist_inhaber())) with check ((select emu.f_ist_inhaber()));
grant select, insert, update on emu.lohn_details to authenticated;

-- Abgleich der Migration mit der GuV des Excel
create table emu.migration_abgleich (
  monat date not null,
  kennzahl text not null,
  excel_guv numeric(14,2),
  excel_monatsblatt numeric(14,2),
  cockpit numeric(14,2),
  differenz numeric(14,2) generated always as (cockpit - excel_guv) stored,
  hinweis text,
  geprueft_am timestamptz not null default now(),
  primary key (monat, kennzahl)
);
comment on table emu.migration_abgleich is 'M6: je Monat und Kennzahl GuV-Wert aus EMU_Promet_v5.xlsx, Wert aus dem Monatsblatt und Wert im Cockpit.';
alter table emu.migration_abgleich enable row level security;
create policy migration_abgleich_lesen on emu.migration_abgleich for select to authenticated
  using ((select emu.f_hat_rolle(array['admin', 'buchhaltung'])));
grant select on emu.migration_abgleich to authenticated;

-- AB10: Zeilen abgeschlossener Monate sind gesperrt
create or replace function emu.f_periode_gesperrt()
returns trigger language plpgsql set search_path = '' as $$
declare
  v_pid uuid := case when tg_op = 'DELETE' then old.period_id else new.period_id end;
  v_alt uuid := case when tg_op = 'UPDATE' then old.period_id end;
begin
  if exists (select 1 from emu.periods p where p.id in (v_pid, v_alt) and p.status = 'abgeschlossen') then
    raise exception 'Der Monat ist abgeschlossen. Korrekturen laufen als Korrekturzeile im offenen Monat.' using errcode = '42501';
  end if;
  return case when tg_op = 'DELETE' then old else new end;
end $$;

create trigger settlements_periode_gesperrt before insert or update or delete on emu.settlements
  for each row execute function emu.f_periode_gesperrt();
create trigger promet_income_periode_gesperrt before insert or update or delete on emu.promet_income
  for each row execute function emu.f_periode_gesperrt();
create trigger expenses_periode_gesperrt before insert or update or delete on emu.expenses
  for each row execute function emu.f_periode_gesperrt();
create trigger debt_payments_periode_gesperrt before insert or update or delete on emu.debt_payments
  for each row execute function emu.f_periode_gesperrt();
create trigger campaigns_periode_gesperrt before insert or update or delete on emu.campaigns
  for each row execute function emu.f_periode_gesperrt();

-- Kurse eines abgeschlossenen Monats bleiben stehen
create or replace function emu.f_periode_kurse_gesperrt()
returns trigger language plpgsql set search_path = '' as $$
begin
  if old.status = 'abgeschlossen' and (new.fx_usd_eur is distinct from old.fx_usd_eur
       or new.fx_einnahmen_usd_eur is distinct from old.fx_einnahmen_usd_eur or new.fx_coins_usd is distinct from old.fx_coins_usd
       or new.status is distinct from old.status) then
    raise exception 'Kurse und Status eines abgeschlossenen Monats sind eingefroren.' using errcode = '42501';
  end if;
  return new;
end $$;
create trigger periods_kurse_gesperrt before update on emu.periods
  for each row execute function emu.f_periode_kurse_gesperrt();
