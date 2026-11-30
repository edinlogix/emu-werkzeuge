# EMU Zajednica, Stufe 2a: Datenbrücke Cockpit → App (Stand 20.10.2026)

## Zweck
Die App (Lovable-Projekt bd613822-04f7-49da-9872-b4c7bb28399f, eigenes Lovable-Cloud-Backend) bekommt jede Woche automatisch die Rangliste aus dem EMU-Cockpit (Supabase jgqzocybgempovnloonj, Schema emu). Austritte im Cockpit sperren den Zugang in der App. Kein Code in der App nötig, kein Secret: die Brücke ist ein Claude-Hintergrundlauf, der beide Datenbanken über die vorhandenen Werkzeuge liest und schreibt.

## Datenlage im Cockpit
- `emu.v_creator_perioden` enthält je Creator und Periode einen Stand. Wochenperioden heißen `2026-10-W42`, `beginn` ist immer der Monatserste, `ende` der Sonntag. Die Diamanten sind also Monatsstände bis zum Sonntag, keine Wochenwerte.
- Wochenwert = Stand dieser Periode minus Stand der vorigen Periode im selben Monat. Erste Periode im Monat: Stand selbst (deckt dann nur die Tage ab Monatsersten ab).
- Woche in der App = Montag = `ende - 6`.
- Platz = Rang je Markt (BK, DE, UK) unter allen aktiven Creatorn mit Wochenwert größer 0. Das ist der Netzwerkplatz, nicht der Platz unter den App-Mitgliedern. In der App stehen deshalb nur die Zeilen der registrierten Mitglieder, Lücken in den Plätzen sind gewollt.
- Monatsrest nach der letzten Wochenperiode (zum Beispiel 28. bis 30.09.): Monatsabschlüsse gibt es seit August nicht mehr als eigene Periode, aber die erste Wochenperiode des Folgemonats trägt `diamanten_vormonat` = Endstand des Vormonats. Rest = diamanten_vormonat minus letzter Wochenstand des Vormonats, zugerechnet der Kalenderwoche des Monatsletzten. Fällt diese Woche mit der ersten Woche des neuen Monats zusammen, werden beide Stücke summiert. Geprüft 20.10.2026: hudafirma1982 Woche 28.09. = 131.216 (1. bis 4.10.) + 100.064 (28. bis 30.09.), keine negativen Stücke, 824 Rest-Stücke für Sept/Okt.
- Folge für die Monatsansicht der App: sie summiert Kalenderwochen nach dem Montag. Die Woche vom 28.09. zählt damit komplett zum September, auch mit den Tagen 1. bis 4.10. Bewusst so gelassen.

## Ablauf eines Laufs
1. App: `select handle, user_id, markt from public.profiles where aktiv` über Lovable query_database.
2. Cockpit: Wochenwerte und Plätze der letzten drei Wochenperioden berechnen (SQL unten), gefiltert auf die Handles aus Schritt 1.
3. App: Zeilen in `public.rangliste_wochen (woche, user_id, platz, diamanten, quelle)` mit `quelle = 'import'` einfügen, bei Konflikt (woche, user_id) aktualisieren. Von Hand eingetragene Zeilen (`quelle = 'manuell'`) nicht überschreiben.
4. Cockpit: `select lower(username) from emu.creators where status::text = 'ausgetreten'`. App: passende aktive Profile auf `aktiv = false` setzen, offene Codes dieser Handles auf `gueltig_bis = now()`.
5. App: `public.einstellungen` Schlüssel `intern_sync_rangliste` mit `{"periode": ..., "zeilen": n, "gesperrt": m, "stand": ISO}` setzen (Schlüssel mit `intern_` sind für Mitglieder unsichtbar).
6. Kurzbericht: Periode, Zeilen je Markt, gesperrte Profile, Handles ohne Treffer.

## SQL Cockpit (Schritt 2)
```sql
with p as (
  select handle, markt, periode, beginn, ende, diamanten, diamanten_vormonat, aktiv,
         lag(diamanten) over (partition by handle order by ende) as vorher,
         lag(beginn) over (partition by handle order by ende) as vorher_beginn
  from emu.v_creator_perioden where art = 'woche' and ende >= current_date - 70
), st as (
  -- Stück 1: Wochenwert innerhalb des Monats, erste Periode des Monats = Stand selbst
  select handle, markt, (ende - 6)::date as woche, aktiv,
         case when vorher_beginn = beginn then diamanten - coalesce(vorher, 0) else diamanten end as wert
  from p
  union all
  -- Stück 2: Monatsrest des Vormonats, der Kalenderwoche des Monatsletzten zugerechnet
  select handle, markt, ((beginn - 1) - (extract(isodow from (beginn - 1))::int - 1))::date as woche, aktiv,
         diamanten_vormonat - vorher
  from p
  where vorher_beginn is not null and vorher_beginn <> beginn and vorher_beginn = (beginn - interval '1 month')::date
    and diamanten_vormonat is not null and vorher is not null
), w as (
  select handle, markt, woche, bool_or(aktiv) as aktiv, sum(wert) as woche_diamanten
  from st group by handle, markt, woche
), r as (
  select *, rank() over (partition by woche, markt order by woche_diamanten desc) as platz
  from w where aktiv and woche_diamanten > 0
)
select woche, markt, handle, platz, woche_diamanten
from r
where handle in (/* Handles der aktiven App-Mitglieder, klein geschrieben */) and woche >= current_date - 42
order by woche desc, markt, platz;
```

## SQL App (Schritt 3)
```sql
insert into public.rangliste_wochen (woche, user_id, platz, diamanten, quelle)
values ('2026-10-12', '<user_id>', 4, 150360, 'import'), ...
on conflict (woche, user_id) do update
  set platz = excluded.platz, diamanten = excluded.diamanten, quelle = 'import'
  where rangliste_wochen.quelle <> 'manuell';
```

## Hintergrundlauf
Scheduled Task `emu-zajednica-sync`, täglich 13:10 Wien, Prompt in `C:\Users\ES-SmartCargo\.claude\scheduled-tasks\emu-zajednica-sync\SKILL.md`. Läuft nur, wenn die App geöffnet ist (Claude-Desktop). Ohne neue Periode und ohne Austritte endet er nach dem Vergleich ohne Schreibzugriff.

## Prüfung 20.10.2026
Formel gegen Periode 2026-10-W42 geprüft: BK 99 aktive Creator mit Wochenwert, Platz 1 ultimateivanigarabrend 816.282, Platz 2 hudafirma1982 291.254, Platz 3 srpska_sparta_official 196.561. Noch kein Creator in der App registriert, deshalb erster Datenlauf erst nach den ersten Registrierungen.

## Offen für Stufe 2
- Monatsrest nach der letzten Wochenperiode.
- Externe Matches (Gegner außerhalb der Agentur) als eigener Typ.
- Automatische Einladungscodes für neue Netzwerkmitglieder, erst nach Edins Freigabe des Einladungsablaufs.
