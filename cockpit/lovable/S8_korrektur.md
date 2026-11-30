# EMU Cockpit · S8 · Korrektur an Lovable

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf
Gesendet 06.10.2026 nach Code- und Browserprüfung von S8a (98d2e36) und S8b (c420a57).

## Nachricht

Kleine Korrekturen zu S8, Datenbank unverändert lassen.

1. `verwaltung.regeln.tsx`, `VersionDialog`: „gültig ab“ ist mit dem Ersten des neuesten offenen Monats vorbelegt (erster Eintrag mit status offen in `useAbrMonate`, die Liste ist neuester zuerst), nicht des ältesten.
2. `verwaltung.regeln.tsx`, `TeamDialog`: Quelle ist Pflicht (die Spalte ist in der Datenbank NOT NULL), Knopf erst aktiv mit Quelle.
3. `ergebnis.tsx`: Monate ohne jede Buchung (alle zehn Beträge 0, etwa Oktober jetzt) nicht als Spalte zeigen und nicht in Summe und Durchschnitt zählen. Margen in Summe und Durchschnitt mit einer Nachkommastelle wie in den Monatsspalten.
4. `Umsatz` in `components/abrechnung/Dialoge.tsx`: USD immer mit zwei Nachkommastellen („25,20 $“).
5. Beträge in den Tabellen von Abrechnung, Auszahlungen, Einnahmen und Ausgaben nicht umbrechen (`whitespace-nowrap`).
6. `abrechnung.auszahlungen.tsx`, Block „Angehalten“: Status zeigt „angehalten“ statt „offen“.
7. `abrechnung.auszahlungen.tsx`, Reiter Schulden: „Letzte Tilgung“ mit `monatLabel` statt `datum`, der Wert ist ein Monat.

`bunx tsgo --noEmit`, Tests und Build fehlerfrei. Melde geänderte Dateien.
