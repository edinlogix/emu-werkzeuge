# EMU Cockpit · S10b · Rechte, Audit-Log, Änderungen, Steuerdaten, E-Rechnung (AU2 bis AU4, RE16, RE19)

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf. Gesendet 06.10.2026 nach S10a (Commit e3352bf, 15,8 Credits).

## Nachricht

Stufe S10b. Wieder **keine Änderung an der Datenbank, keine Migration, keine Edge Function**. Muster wie in S10a. Alle Texte über i18n in **de.ts und bs.ts**, keine Gedankenstriche.

### 0. Korrektur aus S10a

Versandprotokoll auf der Belegseite: `v_versand` hat die Spalten `id,beleg_id,nummer,mahnung_id,mahnstufe,an,kopie,blindkopie,betreff,anhang_pfad,anhang_sha256,absender,message_id,ergebnis,fehlertext,von,gesendet_am`. Bitte genau diese Liste abfragen statt `*`. Stufe kommt aus `mahnstufe` (über `bel.stufe.*`), der Fehlertext aus `fehlertext`.

### 1. Seite `/verwaltung/rechte` (Datei `verwaltung.rechte.tsx`, Platzhalter ersetzen, nur admin)

- Oben die Rechte-Matrix als feste Tabelle, nur zur Information. Spalten Bereich, Inhaber, Manager, Recruiter, Buchhaltung:

| Bereich | Inhaber | Manager | Recruiter | Buchhaltung |
|---|---|---|---|---|
| Creator, Performance, Ziele | alle | zugeordnete | nein | nein |
| Recruiting-Pool | alle | alle | alle | nein |
| Ex-Mitglieder, Schutzvermerk | ja | nein | nein | nein |
| Partner | alle | lesen | nein | nein |
| Kunden, Rechnungen, Zahlungen | alle | nein | nein | lesen, Zahlungen erfassen |
| Abrechnung, Ausgaben, Ergebnis | alle | nein | nein | lesen |
| Notizen mit Sichtbarkeit Inhaber | ja | nein | nein | nein |
| Import, Team, Rechte, Audit | ja | nein | nein | nein |
| Buchhaltungsexport | ja | nein | nein | mit Freigabe |

- Darunter „Zugänge“ aus `rpc("f_rechte_liste")`, Zeilen `email, anzeigename, rolle, aktiv, export_erlaubt, export_wirksam`. Spalten: Name mit E-Mail, Rolle (lesbar wie auf `/team`), aktiv, Exportrecht als Switch, wirksam (Pill ja grün, nein neutral).
- Der Switch nur bei Rolle buchhaltung bedienbar: `rpc("f_export_recht_setzen", { p_email, p_erlaubt })`, danach neu laden. Beim Inhaber steht „immer“, bei Manager und Recruiter ist er gesperrt mit Hinweis „Export nur für Inhaber und Buchhaltung.“
- Hinweis: „Rollen setzt du unter Team. Die Sperre selbst sitzt in der Datenbank.“ mit Link `/team`.

### 2. Seite `/verwaltung/audit` (Datei `verwaltung.audit.tsx`, Platzhalter ersetzen, nur admin)

- Quelle Tabelle `audit` mit Spalten `id,tabelle,datensatz_id,aktion,alt,neu,akteur,quelle,am`, neueste zuerst, Seiten zu 100 Zeilen mit „Mehr laden“ (`range`).
- Filter: Tabelle (Select aus `rpc("f_audit_tabellen")` mit `tabelle, anzahl, zuletzt`), Datensatz (Text, exakt `eq("datensatz_id", …)`), Person (Text, `ilike("akteur", "%…%")`), von und bis (Datum auf `am`). Filter in der URL wie auf anderen Seiten.
- Spalten: am mit Uhrzeit, Tabelle, Datensatz, Aktion (INSERT „angelegt“, UPDATE „geändert“, DELETE „gelöscht“), Person (`akteur`), Quelle, Änderung.
- Änderung: bei UPDATE je Feld „feld: alt → neu“ aus den Objekten `alt` und `neu` (die Datenbank speichert dort nur die geänderten Felder). Bei INSERT und DELETE die Anzahl Felder und ein Knopf „Details“, der das ganze Objekt formatiert in einem Dialog zeigt. Werte über 80 Zeichen gekürzt mit Tooltip.
- Hinweis: „Unveränderbar, auch für den Inhaber.“

### 3. Komponente `src/components/vorgang/AenderungenReiter.tsx` (neu)

- Props `{ tabelle: string; id: string }`. Liest `audit` mit `eq("tabelle", tabelle).eq("datensatz_id", id)`, neueste zuerst, höchstens 200. Darstellung wie die Seite Audit-Log ohne die Spalten Tabelle und Datensatz.
- Als Reiter „Änderungen“, nur für admin, in:
  - `creator.$id.tsx` mit `tabelle "creators"` und der Creator-Id,
  - `kunden.$id.tsx` mit `tabelle "kunden"` und `String(k.id)`,
  - `partner.$id.tsx` mit `tabelle "partner"` und der Partner-Id.

### 4. Creator-Akte: Reiter „Steuerdaten“ (nur admin)

- Tabelle `creator_steuerdaten` (`creator_id,unternehmer,uid,wohnsitzstaat,gutschrift_zustimmung_am,strasse,plz,ort,quelle,geaendert_von,geaendert_am`), eine Zeile je Creator, `maybeSingle()`.
- Formular:
  - Unternehmer (ja, nein, unbekannt; Vorgabe unbekannt), UID, Wohnsitzstaat (zweistelliger Ländercode, groß), Zustimmung zur Gutschrift am (Datum), Straße, PLZ, Ort, Quelle (Pflicht, Vorgabe „Cockpit“).
  - Speichern per `upsert` mit `onConflict: "creator_id"`.
- Hinweis: „Gutschriften sind gesperrt, bis die Steuerberatung die Fragen 3 bis 6 beantwortet hat. Bis dahin entsteht eine Auszahlungsabrechnung. Unternehmer im Ausland: Reverse Charge.“
- In der Kopfzeile der Akte eine kleine Pill „Steuerstatus unbekannt“ (achtung), wenn keine Zeile existiert oder `unternehmer = "unbekannt"`.

### 5. E-Rechnung auf der Belegseite (ausgestellt)

- Knopf „E-Rechnung (XRechnung)“ für admin bei den Arten rechnung, korrektur, anzahlung, teilrechnung, schlussrechnung und storno, wenn nicht Entwurf.
- Neuer Helfer in `src/lib/belege.ts`: `eRechnungLaden(id)` → `functions.invoke("erechnung", { body: { id: Number(id) } })`.
  - Erfolg: Die Antwort ist Text (XML). Als Datei `{nummer}_XRechnung.xml` herunterladen, Typ `application/xml`.
  - Fehler 422: Aus `error.context.json()` kommen `fehler` und `felder` (Liste aus `feld` und `text`). Zeige sie in einem Dialog „E-Rechnung nicht möglich“ als Liste „BT-49: Rechnungs-E-Mail des Kunden fehlt …“, mit Link zur Kundenakte, wenn der Beleg an einen Kunden geht.
  - Andere Fehler über `fnFehler`.
- Hinweis unter dem Knopf, klein: „XRechnung 3.0 (UBL). Geprüft gegen die Regeln der KoSIT.“

### 6. Prüfen

`bunx tsgo --noEmit`, Tests und Build fehlerfrei. Melde geänderte Dateien und neue Schlüssel.
