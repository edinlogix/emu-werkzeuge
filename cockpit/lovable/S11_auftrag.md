# EMU Cockpit · S11 · Bereiche je Person (Auftrag Edin 06.10.2026)

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf. Datenbank: `db/S11_bereiche.sql`, von Edin im SQL-Editor ausgeführt.

## Nachricht

Stufe S11: Bereiche je Person. **Keine Änderung an der Datenbank, keine Migration, keine Edge Function.** Die Datenbank ist fertig, die Rechte prüft RLS. Die Oberfläche soll nur zeigen, was jemand lesen darf. Alle Texte über i18n in **de.ts und bs.ts**, keine Gedankenstriche.

### Neue Datenbankfunktionen (Schema emu, vorhanden)

- `f_meine_bereiche()` liefert `text[]` mit Werten aus `creator`, `partner`, `dokumente`, `vertraege`. Der Inhaber bekommt alle vier.
- `f_team_bereiche()` liefert `(email text, bereiche text[])`, nur Inhaber.
- `f_team_bereiche_setzen(p_email text, p_bereiche text[])` speichert und liefert die gespeicherte Liste, nur Inhaber. Fehler `P0002`, wenn die E-Mail nicht im Team ist.

Bedeutung: `creator` heißt alle Creator mit Performance, Zielen, Alarmen und Verstößen lesen. `partner` heißt Partner, Personen und Termine lesen. `dokumente` heißt Ablage mit TikTok-Unterlagen und Sonstigem zu Creatorn und Partnern. `vertraege` heißt Verträge zu Creatorn und Partnern lesen. Bereiche geben nur Lesen. Schreiben bleibt wie bisher.

### 1. Zugang laden (`src/hooks/use-auth.tsx`, `src/lib/nav.ts`)

- In nav.ts: `export type Bereich = "creator" | "partner" | "dokumente" | "vertraege"` und `export const BEREICHE: Bereich[]` in dieser Reihenfolge.
- `Zugang` bekommt `bereiche: Bereich[]`. Nach `f_mein_zugang` zusätzlich `f_meine_bereiche` laden. Schlägt dieser Aufruf fehl, gilt `[]`, ohne Sperrbildschirm. Unbekannte Werte verwerfen.
- Neuer Hook `useBereich(b: Bereich): boolean`: true für Rolle admin, sonst `zugang.bereiche.includes(b)`.

### 2. Navigation und Seitenzugang (`src/lib/nav.ts`, `AppShell.tsx`)

- `NavItem` bekommt optional `bereiche?: Bereich[]`. Ein Eintrag ist erlaubt, wenn die Rolle in `rollen` steht oder einer der `bereiche` im Zugang steht.
- `darf()` und `sichtbareGruppen()` nehmen statt der Rolle den Zugang mit Rolle und Bereichen. Alle Aufrufer anpassen: Seitenschutz, Sidebar, Palette.
- Zuordnung:
  - `/creator`, `/performance`, `/alarme`, `/ziele`, `/verstoesse` und die versteckte `/creator/$id`: `rollen: CREATOR`, `bereiche: ["creator"]`.
  - `/performance/monatswerte` bleibt nur Inhaber.
  - `/partner` und die versteckte `/partner/$id`: `rollen: INHABER`, `bereiche: ["partner"]`. Manager ohne Bereich sehen Partner nicht mehr, die Datenbank liefert ihnen auch keine mehr.
  - `/termine`: `rollen: INHABER`, `bereiche: ["partner"]`.
  - `/ablage`: `rollen: INHABER`, `bereiche: ["dokumente", "vertraege"]`. Manager ohne Bereich sehen die Ablage nicht mehr.
  - Alles andere bleibt. Finanzen, Kunden, Team-Seite und Verwaltung unverändert.
- Test `src/test/app-routing.test.tsx` erweitern: Recruiter mit Bereich creator darf `/creator` öffnen, ohne Bereich nicht. Manager ohne Bereiche darf `/partner` und `/ablage` nicht öffnen. Recruiter mit allen vier Bereichen darf `/abrechnung` und `/kunden` nicht öffnen.

### 3. Nur lesend für Personen mit Bereich

- Creator-Seiten und Creator-Akte: Recruiter sehen keine Knöpfe, die schreiben. Was heute für Manager bei eigenen Creatorn gilt, bleibt. Notiz, Aufgabe und Aktivität über `VorgangAktionen` bleiben für alle. Bitte `/creator`, `/performance`, `/alarme`, `/ziele`, `/verstoesse` und die Akte darauf prüfen.
- `/termine`: Knöpfe "Serie" und "Termin neu" nur für admin. Das Termin-Blatt ist für Nicht-Admins schon lesend.
- `VertraegeBlock`: sichtbar für admin oder Bereich vertraege statt nur admin. "Vertrag anlegen" nur admin. In `VertraegeListe` die Spalte mit den Aktionen nur für admin.
- `DokumenteReiter`: Hochladen nur für admin oder für Manager mit Bereich dokumente bei eigenen Creatorn.
- Creator-Akte und Partner-Akte: Reiter "Dokumente" nur, wenn admin oder Bereich dokumente oder vertraege. Wer `?tab=dokumente` ohne Recht aufruft, landet wie bei `steuer` auf dem ersten Reiter.
- `/ablage`: Reiter "Verträge" für admin oder Bereich vertraege, für Nicht-Admins ohne Aktionen. Reiter "Dokumente" für admin oder Bereich dokumente. Reiter "Firma" nur admin. Startreiter ist der erste erlaubte.

### 4. Seite `/verwaltung/rechte` (nur admin)

- Tabelle "Zugänge": neue Spalte "Bereiche" mit vier Häkchen Creator, Partner, Ablage, Verträge in der Reihenfolge von `BEREICHE`.
- Daten: `f_team_bereiche()` einmal laden und per E-Mail zuordnen.
- Anklicken speichert sofort mit `f_team_bereiche_setzen(email, neue Liste)`, danach neu laden und Toast "Gespeichert". Fehler über `zeigeFehler`.
- Rolle admin: statt Häkchen der Text "Alles". Zugang ohne Eintrag im Team: Häkchen gesperrt mit dem Hinweis "Nicht im Team".
- Rechte-Matrix oben anpassen:
  - Zeile Creator: Recruiter "mit Bereich" statt "nein". Manager bleibt "zugeordnete".
  - Zeile Partner: Manager und Recruiter "mit Bereich".
  - Neue Zeile "Ablage": Inhaber "alle", Manager, Recruiter und Buchhaltung "mit Bereich".
  - Neue Zeile "Verträge": Inhaber "alle", Manager, Recruiter und Buchhaltung "mit Bereich".
  - Darunter der Satz: "Bereiche öffnen pro Person zusätzliche Bereiche nur zum Lesen. Finanzen, Kunden und Verwaltung bleiben beim Inhaber."
- bs: Bereiche "Područja", Alles "Sve", mit Bereich "uz područje", Nicht im Team "Nije u timu", Verträge "Ugovori". Für Creator, Partner und Ablage die vorhandenen Navigationstexte nutzen.

### 5. Nicht ändern

- Kein neues Design, keine weiteren Seiten. Die Rollenanzeige im Benutzermenü bleibt.
- Das Wort "Tikleap" in keinem sichtbaren Text.
