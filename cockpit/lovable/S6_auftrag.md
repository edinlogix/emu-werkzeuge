# EMU Cockpit · S6 · Auftrag an Lovable

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf
Gesendet 05.10.2026 nach den Migrationen emu_cockpit_s6_*.

## Nachricht

Stufe S6: Dashboard und Betrieb. Die Datenbank ist fertig, ändere nichts daran. Bauregeln aus dem Project Knowledge, Texte in `de.ts` und `bs.ts`. Spaltennamen unten verbindlich, nichts raten. Grundsatz: Jede Kachel zeigt klein ihre Quelle und ihren Stand. Scheitert eine Abfrage, zeigt nur diese Kachel „–“ und „nicht geladen“, der Rest der Seite bleibt bedienbar. Ein View ohne Zeile heißt: Diese Rolle sieht die Kachel nicht, dann die Kachel weglassen.

**1. D1 und D2 Lage** `/` (nav.ts: stufe S6, alle Rollen, Inhalt je Rolle)
- Inhaber (D1), von oben nach unten:
  - Reihe Netzwerk aus `v_lage_netzwerk`: Diamanten im Monat bis Stichtag (diamanten, darunter „{pro_tag} pro Tag, {delta_pct} % gegenüber {vergleich}“), aktive Creator (aktiv), neue Creator im Monat (neue_creator_monat, darunter klein „laut Export {neue_creator_export}“), Netzwerkziel: mit ziel_diamanten „{ziel_pct} % von {ziel_diamanten}“ und „linear hochgerechnet {hochrechnung}“, ohne Ziel „Ziel fehlt“ mit Link auf `/ziele`. Ist aktueller_monat false: oben in der Reihe „Noch kein Export für {laufender Monat}“ und die Werte als Vormonat beschriften. Klick öffnet `/performance`.
  - Reihe Geld aus `v_lage_geld`: TikTok-Bonus {monat}/{jahr} (bonus_eur in €), offene Auszahlungen (auszahlungen_offen_anzahl und auszahlungen_offen_eur), offene Forderungen und überfällige Belege als „folgt mit S9“. Quelle aus der Spalte quelle zeigen, sie nennt den Monat und dass Excel bis S8 führt. Klick öffnet `/abrechnung`.
  - Reihe Recruiting aus `v_lage_recruiting`: Trichter der letzten 7 Tage kontaktiert_7t → geantwortet_7t → eingeladen_7t → beigetreten_7t, daneben Monatsziel neue Creator „{ist_neue_creator} von {ziel_neue_creator} ({ziel_pct} %)“. Klick öffnet `/recruiting`.
  - Reihe Creator aus `v_lage_meine_creator`: aktiv von gesamt, offene Alarme Rückgang und inaktiv (Klick `/alarme`), Ziele im Monat mit durchschnittlichem Fortschritt (Klick `/ziele`).
  - Handlungsliste „Heute“: Einträge aus `v_mein_tag` mit faellig_am bis heute (alle Personen, mit zustaendig_name), dazu jede gelbe oder rote Zeile aus `rpc('f_betrieb_status')` mit System und Beschreibung, Link auf `/verwaltung/betrieb`. Jeder Eintrag öffnet seinen Vorgang wie in Mein Tag. Leer: „Heute nichts offen.“
- Manager (D2): Reihe Creator (eigene, aus derselben View) und Reihe Recruiting, darunter Mein Tag (die bestehende Liste aus `/mein-tag`, Standard „Meine“). Keine Geld- und keine Netzwerk-Reihe. Ist creator_gesamt 0: „Dir sind noch keine Creator zugeordnet. Der Inhaber ordnet sie unter Team zu.“
- Recruiter: Reihe Recruiting und darunter Mein Tag. Buchhaltung: nur Mein Tag.
- nav.ts `bottomNav`: „Heute“ führt für Manager und Recruiter wieder auf `/`, weil Mein Tag jetzt dort eingebettet ist.

**2. D3 Datenstand-Leiste** (in der AppShell unter der Topbar, alle Rollen)
- `rpc('f_datenstand')`, alle 5 Minuten neu. Je Eintrag: Farbpunkt (gruen, gelb, rot, grau, neutral), titel, wert, Stand relativ („vor 2 Tagen“) mit genauer Wiener Zeit im Tooltip. Klick öffnet link.
- Einklappbar auf eine schmale Zeile mit nur den Punkten, Zustand je Nutzer im localStorage (Schlüssel `emu-datenstand:{email}`). Am Handy standardmäßig eingeklappt.
- Fehler: Leiste grau mit „Datenstand unbekannt“.

**3. B1 und B2 Betrieb** `/verwaltung/betrieb` (nur Inhaber, nav.ts stufe S6)
- Reiter Ampel aus `rpc('f_betrieb_status')`: System, Ampel als StatusPill (gruen, gelb, rot), letzte Aktivität (relativ und Wiener Zeit), Soll-Intervall lesbar („1 Tag“, „8 Tage“, „30 Tage“), überfällig seit, Quelle, verantwortlich, Beschreibung als „Was tun“. Sortierung rot, gelb, grün. Leere letzte Aktivität: „noch nie“.
- Reiter Läufe aus `v_task_laeufe`, neueste zuerst, 100 je Seite, Filter art (sweep, aufgabe), aufgabe und ergebnis in der Adresse: aufgabe, beginn, Dauer (ende minus beginn, ohne ende „–“), ergebnis als StatusPill (ok, abgebrochen, fehler), kennzahlen lesbar als Liste „Schlüssel: Wert“ (verschachtelte Objekte eingerückt), hinweis, akteur.
- Hilfetext: „Ein Lauf ohne Abschlusszeile gilt als abgebrochen. Hängt ein Lauf länger als 3 Stunden, die Claude-App neu starten. Der Nachtlauf startet täglich um 01:15 UTC, das ist 03:15 Uhr Wiener Sommerzeit.“

**4. Spaltennamen, verbindlich**
- `v_lage_netzwerk`: periode, art, beginn, stichtag, diamanten, aktiv, pro_tag, delta_pct, vergleich, aktueller_monat, neue_creator_export, neue_creator_monat, ziel_diamanten, ziel_quelle, hochrechnung, ziel_pct, quelle, stand.
- `v_lage_geld`: jahr, monat, periode_status, bonus_eur, auszahlungen_offen_anzahl, auszahlungen_offen_eur, forderungen_offen_eur, belege_ueberfaellig, quelle, stand.
- `v_lage_recruiting`: kontaktiert_7t, geantwortet_7t, eingeladen_7t, beigetreten_7t, ziel_neue_creator, ist_neue_creator, ziel_pct, quelle, stand.
- `v_lage_meine_creator`: creator_gesamt, creator_aktiv, alarme_rueckgang, alarme_inaktiv, ziele_monat, ziele_fortschritt_pct, quelle, stand.
- `rpc('f_datenstand')`: schluessel, titel, wert, stand, farbe, link.
- `rpc('f_betrieb_status')`: system, quelle, verantwortlich, letzte_aktivitaet, soll_intervall, ueberfaellig_seit, ampel, beschreibung. soll_intervall und ueberfaellig_seit kommen als Postgres-Intervall-Text wie „1 day“, „8 days“ oder „2 days 03:04:05“.
- `v_task_laeufe`: art, aufgabe, beginn, ende, ergebnis, kennzahlen (jsonb), hinweis, akteur.
- `v_mein_tag` wie in S5a.

**5. Abschluss**
`bunx tsgo --noEmit`, Tests und Build fehlerfrei. Melde geänderte Dateien und offene Punkte.
