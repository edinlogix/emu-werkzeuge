# EMU Cockpit · S4a · Auftrag an Lovable

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf
Gesendet am 05.10.2026 nach den DB-Migrationen emu_cockpit_s4_* (inkl. kontakt_zuruecknehmen und pipeline_chips).

## Nachricht

Stufe S4a: Recruiting, Teil 1. Die Datenbank ist fertig, ändere nichts daran. Bauregeln aus dem Project Knowledge. Alle Texte in `de.ts` und `bs.ts`. Die Recruiterinnen arbeiten auf Bosnisch. Für bekannte Begriffe die Wörter aus EMU Connect nehmen: Pozivljiv, Kontaktiran, Odgovorio, Pozvan, Pridružio se, Odbijen, Bivši članovi, Kopiraj ime, Kopiraj poruku, Bilješka.

Ziel: Alles, was EMU Connect kann, geht hier auch, nur schneller. Abnahme: einen Kandidaten mit der Tastatur in rund 4 Sekunden kontaktieren. Enter öffnet die Karte, N kopiert den Handle, M die Nachricht, K markiert „Kontaktiert“ und öffnet sofort die nächste Karte.

**0. Gemeinsame Bausteine**

`src/lib/recruiting.ts`:
- Chips mit EINER Filterfunktion, die Liste und Zähler gemeinsam nutzen. Der Zähler kommt aus `count: 'exact'` derselben Abfrage. Bedingungen auf `v_kandidaten_liste`, identisch mit den Spalten von `v_pipeline`:
  - `verfuegbar`: status einladbar, schutz null, ex_mitglied false oder ex_freigegeben true
  - `frisch_frei`: wie verfuegbar und frisch_frei_seit nicht null
  - `ex`: status einladbar, ex_mitglied true, ex_freigegeben true, schutz null (Spalte ex_freigegeben in v_pipeline)
  - `neu`, `premium` (status premium_ohne_kontingent), `nicht_einladbar`, `kontaktiert`, `geantwortet`, `eingeladen`, `beigetreten`, `abgelehnt`: nur status
  - `beitritt_gemeldet`: beitritt_gemeldet_am nicht null und status nicht beigetreten
- Sortierung je Chip: verfuegbar, frisch_frei und ex nach warm absteigend, dann dia_tag_max absteigend nulls last, dann handle. kontaktiert nach kontaktiert_am absteigend. geantwortet und eingeladen nach wiedervorlage_am aufsteigend nulls last. nicht_einladbar nach geprueft_am absteigend. Sonst updated_at absteigend.
- Schutzgründe lesbar: rechtsfall „Rechtsfall“, nicht_kontaktieren „Nicht kontaktieren“, mitarbeiter_konto „Konto aus dem Team“, reserviert_gr „Reserviert“, eigener_creator „Eigener Creator“.
- `nachricht(text, kandidat)`: ersetzt jedes `[IME]` durch den getrimmten Anzeigenamen, ohne Anzeigename durch den Handle.
- `erlaubteVorlagen(vorlagen, kandidat, rolle)`: nur status freigegeben, sortiert nach reihenfolge. Der Inhaber sieht zusätzlich Entwürfe mit dem Kennzeichen „Entwurf“. Stufe einladbar: anlass kaltakquise, bei ex_freigegeben zusätzlich povratak, dann povratak vorgewählt. Stufen geantwortet und eingeladen: einladung, sonstiges, podsjetnik. Stufe kontaktiert und alle anderen: keine Vorlage, Hinweis „Eine Nachricht bis zur Antwort.“
- Fehler nach `error.hint` abbilden, Text aus de.ts und bs.ts, sonst `error.message`: veraltet, stufe, schutz, ex_mitglied, anzeigename, absender, limit, naechster_schritt, datum, frist, kandidat_fehlt, existiert. Fehler 42501 ohne hint: „Keine Berechtigung.“
- Kopieren über `navigator.clipboard.writeText`, bei Fehler Rückfall auf ein verstecktes Textfeld mit `execCommand('copy')`.
- Unit-Tests mit vitest für Filter, Sortierung, `nachricht`, `erlaubteVorlagen` und die Wahl der nächsten Karte.

Komponente `KandidatenKarte` als Sheet, am Desktop rechts, am Handy unten. Geöffnet über `?k={handle}` in der Adresse, Zurück schließt sie. Verwendet auf Pipeline, Kandidatenliste und Eingang. Inhalt von oben nach unten:
1. Kopf: Handle als Link auf `https://www.tiktok.com/@{handle}` im neuen Tab, Anzeigename, StatusPill, Einstufung, Quelle (warm als Badge), Länder, Ligen, dia_tag_max, erstmals, zuletzt. Ist schutz gesetzt: rotes Banner „Kontakt gesperrt: {Grund}“. Ex-Mitglied ohne Freigabe: rotes Banner „Ex-Mitglied ohne Freigabe des Inhabers“. Mit Freigabe: „Ex-Mitglied, freigegeben am {ex_freigabe_am}“.
2. Anzeigename: Fehlt er, steht oben ein deutliches Eingabefeld „Anzeigename aus dem Backstage-Chat“. Speichern mit Enter oder onBlur als update auf `kandidaten` (anzeigename, bearbeiter = eigene E-Mail) per handle, mit `.select('updated_at').single()`. Den neuen updated_at als Stand der Karte übernehmen, sonst scheitert K mit „veraltet“. Ein vorhandener Name ist per Stift-Symbol änderbar.
3. Prüfung: „Verfügbarkeit geprüft am {geprueft_am}“. Ist pruefung_alt wahr: gelber Hinweis „Prüfergebnis älter als 72 Stunden. Verfügbarkeit vor dem Kontakt neu prüfen.“
4. Nachricht: Vorlagenwahl aus `vorlagen` nach `erlaubteVorlagen`, Vorschau mit gefülltem Platzhalter. Knöpfe „Handle kopieren (N)“ und „Nachricht kopieren (M)“, je mit Toast. Ohne freigegebene Vorlage: „Keine freigegebene Vorlage. Der Inhaber gibt Vorlagen unter Ablage → Vorlagen frei.“
5. Kontakt, nur in Stufe einladbar (R4): Zeile „Du sendest als @{konto} · heute {heute} von {tageslimit}“. Das Konto kommt aus `absender_nutzer` für die eigene E-Mail. Fehlt die Zuordnung: Pflichtauswahl aus den aktiven `absender_konten`, die Wahl je Nutzer im localStorage merken und als `p_absender` mitgeben. Zähler aus `v_absender_heute`: normal unter warnschwelle, gelb ab warnschwelle, rot ab tageslimit. Knopf „Kontaktiert (K)“. Gesperrt mit sichtbarem Grund bei schutz, bei Ex ohne Freigabe, bei fehlendem Anzeigenamen oder erreichtem Limit. Der Inhaber sieht bei erreichtem Limit „Limit übersteuern“ und sendet dann `p_override: true`. Darunter klein: „Eine Nachricht bis zur Antwort. Text und Bewerbungslink in einem Versand über „Send application link“.“
6. Status-Knöpfe je Stufe:
   - kontaktiert: „Geantwortet (A)“, „Eingeladen (E)“, „Abgelehnt (X)“
   - geantwortet: „Eingeladen (E)“, „Beitritt gemeldet (B)“, „Abgelehnt (X)“
   - eingeladen: „Beitritt gemeldet (B)“, „Abgelehnt (X)“
   - Inhaber zusätzlich in jeder Stufe außer einladbar: „Zurück auf Verfügbar“ mit `p_status: 'einladbar'`
   - „Geantwortet“ öffnet einen Dialog: „Nächster Schritt“ ist Pflicht, mit Schnellwahl „Bewerbungslink schicken“, „Fragen beantworten“, „Einladung senden“, „Termin vereinbaren“. „Wiedervorlage am“ ist vorbelegt mit `rpc('f_werktage_plus', { p_von: heute in Europe/Vienna, p_tage: 2 })`, frühestens heute.
   - „Eingeladen“ fragt nach: „Einladung im Backstage wirklich gesendet? „Eingeladen“ gilt nur nach einer echten Backstage-Einladung.“
   - „Beitritt gemeldet“ fragt nach: „„Beigetreten“ setzt erst der nächste Export. Prüfaufgabe in 14 Tagen.“ Danach Badge „Beitritt gemeldet am {datum}, wartet auf Export“.
   - „Abgelehnt“ fragt nach.
   - Alle über `rpc('f_kandidat_status', { p_handle, p_status, p_stand: updated_at der Karte, p_absender, p_naechster_schritt, p_wiedervorlage, p_notiz: null, p_override })`.
7. Wiedervorlage, falls aufgabe_id gesetzt: „{wiedervorlage_titel} · fällig {wiedervorlage_am}“, rot wenn überfällig. Knöpfe „Erledigt“ mit `rpc('f_aufgabe_erledigen', { p_id })` und „Verschieben“ mit Datum über `rpc('f_aufgabe_verschieben', { p_id, p_datum })`.
8. Notiz: Textfeld und „Notiz speichern“, auch mit Strg+Enter. Insert in `notizen` mit bezug_typ 'kandidat', bezug_id handle, text, typ 'notiz', autor eigene E-Mail. Notizen werden nie überschrieben. Ist notiz_alt gesetzt: graue Box „Alte Notiz aus EMU Connect“, nur lesen.
9. Verlauf aus `v_kandidat_verlauf` für den handle, neueste zuerst, 50 Einträge. typ status als „{alt} → {neu}“ mit grund_neu, typ notiz mit Text, typ aktivitaet lesbar: backstage_dm „Backstage-DM über @{konto}“, kontakt_zurueckgenommen „Kontakt zurückgenommen“, backstage_einladung „Backstage-Einladung“. Jeweils mit wer und Zeit.

Tastatur in der Karte, nur ohne Fokus in einem Feld, ohne offenen Dialog und ohne Strg, Alt oder Meta: N, M, K, A, E, B, X wie oben. Pfeil runter und hoch wechseln zur nächsten und vorigen Karte der Liste. Esc schließt. Die Buchstaben stehen klein als kbd auf den Knöpfen. „?“ zeigt eine Übersicht der Tasten.

Ablauf K:
1. rpc wie oben mit p_status 'kontaktiert'.
2. Bei Erfolg: die Zeile sofort lokal aus der Liste nehmen und die nächste Karte öffnen. Das ist die Zeile, die in der aktuellen Liste nach dem Kandidaten stand. Am Ende der geladenen Seite die nächste Seite laden. Den Zähler lokal aus der Antwort setzen (heute, limit, warnschwelle). Listen und Zähler im Hintergrund neu laden, ohne das Öffnen zu blockieren.
3. Toast „Kontaktiert über @{konto} · heute {heute} von {limit}“, gelb ab warnschwelle, mit „Rückgängig“ für 10 Sekunden. Rückgängig ruft `rpc('f_kandidat_kontakt_zuruecknehmen', { p_handle })`, zeigt „Zurückgenommen“ und lädt die Liste neu. Die Datenbank erlaubt das 2 Minuten lang für den eigenen Kontakt.
4. Fehler: veraltet zeigt den Hinweis mit dem neuen Stand, lädt die Karte neu und springt nicht weiter. anzeigename setzt den Fokus ins Namensfeld. absender öffnet die Auswahl. limit färbt den Zähler rot und sperrt den Knopf. Alles andere: Toast und Karte neu laden.

Tempo: Die nächste Karte steht weniger als 300 ms nach der Antwort der Datenbank. Vorlagen und Absender 5 Minuten im Cache, den Verlauf erst nach dem Öffnen laden.

**1. R2 Kandidatenliste** `/recruiting/kandidaten`, Recruiter, Manager, Inhaber
- Kopf: Suchfeld („/“ setzt den Fokus), Chips mit Zahl aus `v_pipeline`, Absender-Zähler wie in der Karte. Standard-Chip Verfügbar. Filter in der Adresse `?stufe=&q=`.
- Suche serverseitig über `suchtext` (ilike, enthält) und über ALLE Stufen. Solange Suchtext steht, gilt kein Chip, die Chips sind abgeblendet und darüber steht „Suche in allen Stufen“. Zeilen mit Schutzgrund erscheinen dabei mit rotem Badge.
- Tabelle am Desktop, Karten am Handy, 100 Zeilen je Seite, weitere beim Scrollen. Zähler „{n} Kandidaten“ aus count exact derselben Abfrage.
- Zeile: Handle, Anzeigename (fehlt er: gelbes „Name fehlt“), StatusPill, dia_tag_max, Länder, Ligen, Quelle. Badges: warm, „frisch frei seit {datum}“, „Ex freigegeben“, „Prüfung alt“, Wiedervorlage mit Datum (rot wenn überfällig), „Beitritt gemeldet“. Bei kontaktiert Absender und kontaktiert_am, bei nicht_einladbar der ablehnungsgrund.
- Tastatur: Pfeil runter und hoch wählen eine Zeile mit sichtbarem Fokus, Enter öffnet die Karte.
- Leere Stufe: „Keine Kandidaten in dieser Stufe.“

**2. R1 Pipeline** `/recruiting`, Recruiter, Manager, Inhaber
- Kacheln aus `v_pipeline`: Neu, Verfügbar (darunter „davon frisch frei {frisch_frei}“), Ex freigegeben, Premium geparkt, Nicht einladbar, Kontaktiert (darunter gelb „ohne Anzeigename {kontaktiert_ohne_anzeigename}“), Geantwortet, Eingeladen, Beitritt gemeldet, Beigetreten, Abgelehnt, Eingang offen (eingang_offen). Nur der Inhaber sieht „Ex ohne Freigabe {ex_ohne_freigabe}“. Jede Kachel verlinkt auf die Liste mit dem passenden Chip, Eingang offen auf `/recruiting/eingang`, Ex ohne Freigabe auf `/recruiting/ex`.
- Absender (R4) aus `v_absender_heute`: je Konto heute, tageslimit, warnschwelle, nutzer. Inaktive Konten grau. Der Inhaber ändert tageslimit und warnschwelle direkt in der Zeile (update `absender_konten`, speichern bei onBlur und Enter).
- Drei Spalten Kontaktiert, Geantwortet, Eingeladen, am Handy als Reiter. Je 30 Einträge mit Gesamtzahl, Sortierung wie in der Liste. Eintrag: Handle, Anzeigename, seit, Absender, naechster_schritt, Wiedervorlage (rot wenn überfällig). Klick öffnet die Karte. Fuß „Alle {n} zeigen“.
- Hinweis: „„Beigetreten“ setzt der Import, sobald der Handle als eigener Creator im Export erscheint.“

**3. R6 Eingang** `/recruiting/eingang`, Recruiter, Manager, Inhaber
- Aus `v_eingang_liste`, Standard zustand offen, neueste zuerst. Umschalter „Bearbeitete zeigen“ mit bearbeitet_von, bearbeitet_am und Link auf den Kandidaten.
- Eintrag: quelle als Pill (unsicher „Unsichere Zuordnung“, nachrichtenanfrage „Nachrichtenanfrage“, selbstmelder „Selbstmelder“, manuell „Manuell“), anzeigename, kurztext, erkannt_am, bei anzahl größer 1 „{anzahl}× gesehen“, backstage_user_id klein.
- Zuordnen: Vorschläge aus `vorschlaege` als Chips, dazu eine Suche nach Kandidaten über suchtext mit 8 Treffern samt Status. Klick ruft `rpc('f_eingang_zuordnen', { p_id, p_handle })` und zeigt „Zugeordnet zu @{handle}, Stufe {status}“ mit „Karte öffnen“.
- hint kandidat_fehlt: Dialog „Neu anlegen“ mit Handle (TikTok-Link erlaubt), Anzeigename vorbelegt, nächster Schritt Pflicht. `rpc('f_kandidat_anlegen', { p_handle, p_anzeigename, p_quelle: quelle === 'selbstmelder' ? 'selbstmelder' : 'backstage_direkt', p_status: 'geantwortet', p_naechster_schritt })`, danach zuordnen mit dem zurückgegebenen Handle. hint existiert: direkt Zuordnen anbieten.
- „Verwerfen“ mit Rückfrage: `rpc('f_eingang_verwerfen', { p_id })`.
- Nur Inhaber: „Manuell erfassen“ über `rpc('f_eingang_melden', { p_quelle: 'manuell', p_anzeigename, p_user_id: null, p_kurztext })`.
- Erklärtext: „Hier landen Antworten, die der DM-Wächter nicht eindeutig zuordnen kann, dazu Selbstmelder und angenommene Nachrichtenanfragen. Der Wächter verbucht weiter nur Eindeutiges.“
- Leer: „Nichts offen.“

**4. Vorlagen** `/vorlagen`, Eintrag in nav.ts auf stufe S4
- Aus `vorlagen` nach reihenfolge. Recruiter und Manager sehen per RLS nur freigegebene. Je Vorlage: titel, anlass lesbar (kaltakquise „Erstkontakt“, einladung „Bewerbungslink“, sonstiges „Antwort auf Anfrage“, podsjetnik „Podsjetnik“, povratak „Povratak“), sprache, persona, Text mit Zeilenumbrüchen, Knopf „Nachricht kopieren“ mit dem Rohtext samt [IME].
- Inhaber: Filter nach status und StatusPill. „Bearbeiten“ für titel, anlass, sprache, persona, text mit Zeichenzahl, reihenfolge. „Neue Vorlage“ mit code (klein, a-z, 0-9 und _), status entwurf, quelle 'cockpit'. „Freigeben“ setzt status freigegeben, freigegeben_von eigene E-Mail, freigegeben_am jetzt. „Deaktivieren“ und „Zurück auf Entwurf“.
- Regeltext: „[IME] füllt die Karte mit dem Anzeigenamen, sonst mit dem Handle. Erstkontakt nur aus „Verfügbar“. „Povratak“ nur für freigegebene Ex-Mitglieder. „Podsjetnik“ erst nach einer Antwort. Eine Nachricht bis zur Antwort.“

**5. Abschluss**
`bunx tsgo --noEmit`, Tests und Build fehlerfrei. Melde geänderte Dateien und offene Punkte. Bewerbungen, Wiedervorlagen, Ex-Mitglieder, Maschine und Trichter folgen mit S4b.
