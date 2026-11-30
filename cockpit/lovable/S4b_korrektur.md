# EMU Cockpit · S4b Korrektur · Auftrag an Lovable

Projekt: 13c47d95-b806-407c-adbd-e3def0d6b6bf
Gesendet 05.10.2026 nach Browserprüfung S4b und Edins Entscheidung „kein Limit setzen“.

## Nachricht

Kleine Korrektur nach der Browserprüfung von S4b. Datenbank nicht ändern.

1. Tageslimit leer heißt jetzt „keine Sperre“. Edin hat entschieden, kein Limit zu setzen. `absender_konten.tageslimit` und das Feld `limit` in der Antwort von `f_kandidat_status` können `null` sein. Heute zeigt der Toast dann „heute 208 von 0“ und die Karte „heute 207 von –“. Ist das Limit leer, nur „Kontaktiert über @{konto} · heute {heute}“ und „Du sendest als @{konto} · heute {heute}“ zeigen, ohne „von“. Die Warnschwelle bleibt wie sie ist. Kein Limit heißt nie gesperrt und kein „Limit übersteuern“.
2. Nach „Rückgängig“ (Taste U, Leiste oder Toast) bleibt der Kandidat in der Liste ausgeblendet, bis die Seite neu lädt. Grund: Die lokale Menge `entfernt` in `useKandidatenListe` wird nicht zurückgesetzt. Eine Funktion `wiederherstellen(handle)` ergänzen, über KarteProps durchreichen und nach erfolgreichem Zurücknehmen aufrufen. Pipeline und Kandidatenliste brauchen das beide.

Danach `bunx tsgo --noEmit`, Tests und Build. Melde nur die geänderten Dateien.
