# EMU Cockpit · S7b · Auftrag an Lovable

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf
Gesendet 06.10.2026 nach S7a (Commit 88aed41, 15,4 Credits). Bewusst schlank gehalten.

## Nachricht

Stufe S7, Teil b: Vorlagen, Medien und drei kleine Korrekturen aus S7a. Die Datenbank ist fertig, ändere nichts daran. Bauregeln aus dem Project Knowledge, Texte in `de.ts` und `bs.ts`. Namen unten sind verbindlich. Die Regeln (Versionen, Freigabe-Sperre, Pflichtfelder) sitzen in der Datenbank, die Oberfläche zeigt sie nur an. Bitte schlank bauen, vorhandene Bausteine wiederverwenden.

**1. Korrekturen aus S7a**
- Knopf „Dokument hochladen“ und Taste D nur zeigen, wo die Datenbank es erlaubt: Inhaber überall, Manager nur in der Creator-Akte, sonst niemand.
- Vertragsdialog: Partei ist Pflicht (die Datenbank verlangt sie).
- `/ablage` Verträge: Ist kein Status gewählt, alle Status zeigen statt einer leeren Liste.

**2. DOK3 Vorlagen** (`/vorlagen` erweitern, Kandidatenkarte unverändert)
- Karte zusätzlich: Art lesbar (backstage_dm „Backstage-DM“, whatsapp „WhatsApp“, email „E-Mail“, rechnungstext „Rechnungstext“, mahnung „Mahnung“), „Version {version}“, Platzhalter aus `platzhalter` als Chips „[IME]“.
- Ist `pruef_treffer` nicht leer: roter Kasten „Freigabe gesperrt: {Wörter} im Text. Bitte ersetzen.“, jedes Wort im Text mit `<mark>` hervorheben (Groß- und Kleinschreibung egal), „Freigeben“ deaktiviert.
- Bearbeiten-Dialog: Feld Art. Hinweis: „Jede Änderung legt eine neue Version an und setzt die Vorlage zurück auf Entwurf.“
- Inhaber ab Version 2: Knopf „Versionen“, Dialog mit den Zeilen aus `vorlagen_versionen` zum Code, neueste zuerst: version, abgelegt_am, abgelegt_von, status, Text.
- Vorschläge für Inhaber, Manager und Recruiter (nicht Buchhaltung): „Änderung vorschlagen“ auf jeder Karte (Dialog mit der aktuellen Fassung) und oben „Neue Vorlage vorschlagen“. Insert in `vorlagen_vorschlaege` mit code (null bei neuer Vorlage), titel, art, anlass, sprache, persona, text, begruendung. Toast „Vorschlag gespeichert. Der Inhaber entscheidet.“
- Team: kleiner Abschnitt „Meine Vorschläge“ aus `vorlagen_vorschlaege` (RLS liefert nur eigene) mit Status und entscheid_notiz.
- Inhaber: Abschnitt „Vorschläge ({n} offen)“ ganz oben, Zeilen mit status `offen`: titel, code oder „neue Vorlage“, vorgeschlagen_von, vorgeschlagen_am, begruendung, Prüftreffer markiert, Text des Vorschlags und darunter einklappbar die aktuelle Fassung. Knöpfe „Übernehmen“ und „Ablehnen“ mit optionaler Notiz über `rpc('f_vorschlag_entscheiden', { p_id, p_uebernehmen, p_notiz, p_code })`, p_code nur bei neuer Vorlage (vorbelegt aus dem Titel, a-z 0-9 _). Nach dem Übernehmen Toast „Übernommen. Die Vorlage steht als Entwurf, bitte prüfen und freigeben.“

**3. DOK4 Medien** `/medien` (Platzhalter ersetzen, alle Rollen lesen)
- Karten aus `medien`: Vorschaubild über `createSignedUrls` aus Bucket `emu-medien` für alle `vorschau_pfad` (1 Stunde), sonst ein Symbol je Art. Titel, Art (video „Video“, bild „Bild“, animation „Animation“, overlay „Overlay“), Dauer m:ss aus `dauer_sek`, Sprache (ohne „ohne Sprache“), Kanäle als Chips (tiktok, instagram, backstage, whatsapp, live „LIVE“, website).
- Freigabe als StatusPill: freigegeben ok, entwurf achtung „Entwurf“, nicht_verwenden kritisch „nicht verwenden“ mit freigabe_grund. Bei freigegeben klein freigegeben_von und Datum. rechte_vermerk klein, hinweis als gelber Kasten, datei_status fehlt „Datei fehlt am Pfad“ (rot) und geaendert „Datei geändert“ (gelb).
- „Pfad kopieren“ kopiert `Desktop\EMU Live Agentur\` plus pfad mit Backslashes. Größe in MB.
- Filter in der Adresse: freigabe (Standard für Nicht-Inhaber `freigegeben`, für den Inhaber alle), art, Suche im Titel. Hinweis oben: „Nach außen nur freigegebene Medien verwenden.“
- Inhaber: „Freigeben“, „Sperren“ (Grund Pflicht), „Zurück auf Entwurf“ über `rpc('f_medium_freigabe', { p_id, p_freigabe, p_grund })` mit `freigegeben`, `nicht_verwenden` oder `entwurf`. „Bearbeiten“ und „Medium anlegen“ als Update bzw. Insert in `medien` mit titel, art, pfad (relativ zu „Desktop\EMU Live Agentur“), sprache, kanal (Mehrfachauswahl), rechte_vermerk (Pflicht), hinweis.

**4. Spaltennamen**
- `vorlagen`: code, titel, anlass, sprache, persona, text, status, reihenfolge, freigegeben_von, freigegeben_am, art, version, platzhalter (text[]), pruef_treffer (text[]), geaendert_von, geaendert_am.
- `vorlagen_versionen`: code, version, titel, art, anlass, sprache, persona, text, status, abgelegt_von, abgelegt_am.
- `vorlagen_vorschlaege`: id, code, basis_version, titel, art, anlass, sprache, persona, text, begruendung, pruef_treffer (text[]), vorgeschlagen_von, vorgeschlagen_am, status (offen, uebernommen, abgelehnt), entschieden_von, entschieden_am, entscheid_notiz.
- `medien`: id, titel, art, pfad, vorschau_pfad, sha256, groesse, dauer_sek, sprache (bs, de, en, sq, bg, ohne), kanal (text[]), freigabe, freigabe_grund, freigegeben_von, freigegeben_am, rechte_vermerk, hinweis, datei_status, datei_geprueft_am.

**5. Abschluss**
`bunx tsgo --noEmit`, Tests und Build fehlerfrei. Melde geänderte Dateien und offene Punkte.
