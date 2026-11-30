# EMU Cockpit · S2 · Korrekturnachricht an Lovable

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf
Gesendet 05.10.2026 19:45 nach dem Aufladen. Erledigt: Commit e9efdc4, 2,3 Credits, Typprüfung 0 Fehler, Build ok.
Stand: 05.10.2026, nach Code-Prüfung von creator.index.tsx, creator.$id.tsx, lib/creator.ts und components/creator/Dialoge.tsx.

## Nachricht

Stufe S2: Behebe jetzt die Typfehler in `src/routes/_app/creator.index.tsx` und `src/routes/_app/creator.$id.tsx` (exactOptionalPropertyTypes, noPropertyAccessFromIndexSignature). Ändere dabei kein Verhalten und keine anderen Dateien, außer ein gemeinsamer Typ in `src/lib/creator.ts` macht es sauberer. Für das Blättern darfst du den Schlüssel `common.seite` („{von}–{bis} von {gesamt}“ | „{von}–{bis} od {gesamt}“) ergänzen.

Zusätzlich drei kleine Korrekturen in `src/routes/_app/creator.$id.tsx`:
1. Ohne Rolle admin führt `?tab=aenderungen` zu einem leeren Bereich. Dann gilt der Reiter „uebersicht“.
2. Reiter Exporte: `rowKey` aus periode, art, markt und handle bilden. Ein Creator in zwei Märkten erzeugt sonst doppelte Schlüssel.
3. Reiter Änderungen: Bei `aktion = INSERT` die Feldliste eingeklappt zeigen (details/summary, Beschriftung „Werte anzeigen“ | „Prikaži vrijednosti“). Bei UPDATE bleibt die Liste offen.

Danach `bunx tsgo --noEmit` und den Build laufen lassen, bis beide fehlerfrei sind. Melde kurz: geänderte Dateien und das Ergebnis der Typprüfung.

## Geprüft und in Ordnung

- Alle abgefragten Spalten existieren in v_creator_liste, v_creator_perioden, creator_handles, creator_zuordnung und audit.
- Handles sind durchgehend kleingeschrieben, die Weiterleitung über alte Handles greift.
- audit nur für den Inhaber lesbar, creator_zuordnung für Manager nur die eigenen Zeilen.
- Protokoll: Technikfelder letzte_periode und zuletzt_im_export erzeugen keinen Eintrag (Test 05.10.), ein Gruppenwechsel schon. Die 550 Einträge mit Technikfeldern stammen einmalig vom ersten Abgleich am 05.10. um 15:45.
