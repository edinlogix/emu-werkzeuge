Datei: .lovable/plan.md
# Schritt 1: Befund Sicherheit (noch keine Änderung)

Ausgelesen am 04.11.2026 direkt aus der Datenbank. Es ist noch nichts geändert. Mit „Freigabe“ ist der Fix-Teil unten gemeint. Die Migration wird wie immer erst nach deinem OK eingespielt.

## A. Sichten (11)

| Sicht | Ist-Zustand | Risiko | Empfehlung |
|---|---|---|---|
| boerse_sicht | definer (`security_invoker=false`), Filter ist_aktiv, SELECT nur für authenticated | gering | bleibt definer, liest fremde Wünsche und Profile |
| kalender_sicht | definer, Filter ist_aktiv | gering | bleibt, braucht fremde Profile und Matches |
| kommentare_sicht | definer, Filter ist_aktiv, blendet entfernte Kommentare aus | gering | bleibt, muss Text und Autor entfernter Kommentare ausblenden |
| markt_pokal | definer, Filter ist_aktiv | gering | bleibt, rechnet mit fremden Punkten |
| matches_sicht | definer, Filter ist_aktiv (+ nur Beteiligte und Staff) | gering | bleibt, braucht die Sperre auf `matches` |
| mitglieder_sicht | **ohne ausdrückliche Option** (Postgres-Standard = definer), Filter `aktiv` + ist_aktiv | gering, aber unklar | bleibt definer; `security_invoker=false` ausdrücklich setzen, damit ein späteres Neuanlegen nicht stillschweigend umstellt |
| rangliste_monat_sicht | definer, Filter ist_aktiv | gering | bleibt, braucht fremde Ranglistenzeilen (raw nur Admin) |
| rangliste_sicht | definer, Filter ist_aktiv | gering | bleibt, gleicher Grund |
| saison_monat_wertung | definer, **kein ist_aktiv-Filter**, aber **kein Leserecht** für authenticated/anon | gering (nur intern von anderen Sichten und Funktionen genutzt) | bleibt so; in drizzle/AGENTS.md als „nur intern, nie freigeben“ festhalten; rls-check prüft, dass Mitglieder sie nicht lesen können |
| saison_monate | definer, Filter ist_aktiv | gering | bleibt, braucht fremde Punkte |
| saison_stand | definer, Filter ist_aktiv | gering | bleibt, braucht fremde Punkte |

Ergebnis: **Keine Sicht kann auf security_invoker umgestellt werden**, ohne `profiles`, `punkte`, `matches`, `rangliste_wochen` oder `kommentare` für alle Mitglieder zu öffnen. Das wird je Sicht in drizzle/AGENTS.md begründet.

## B. SECURITY-DEFINER-Funktionen (68)

Gesucht: Funktionen, die eine fremde user_id oder einen Markt annehmen und für authenticated aufrufbar sind.

| Gruppe | Ist-Zustand | Risiko | Empfehlung |
|---|---|---|---|
| Staff-RPCs mit fremder user_id oder Markt: mitglied_setzen, mitglied_loeschen, rolle_setzen, kampagne_erfuellt, match_anlegen, match_extern_anlegen, code_anlegen, beitrag_speichern, kampagne_speichern, schulung_*_speichern, schulung_stand_mitglieder, rangliste_eintragen | aufrufbar, prüfen auth.uid() und Rolle/Markt; bisher von 202+ Rechtechecks abgedeckt | gering | bei der Umsetzung jede einzeln lesen; nur bei bestätigtem Fund ändern |
| Mitglieder-RPCs nur mit eigener Person (meine_saison, bingo_stand, quiz_*, tipp_abgeben, schulung_uebersicht/lektion/pruefen, wunsch_*, kampagne_teilnehmen/verlassen, code_einloesen) | nutzen nur auth.uid() | gering | keine Änderung |
| Interne Funktionen (punkte_vergeben, benachrichtigen, bingo_woche, bingo_vergeben, schulung_kurs_stand, quiz_tagessatz, *_erinnerungen_senden, bingo_abschluss, monat_abschluss_senden, live_tage_*, wuensche_ablaufen, push_token_pruefen, Trigger) | **nicht** für authenticated/anon aufrufbar | keins | keine Änderung |
| einstellung_int(_schluessel) | für authenticated aufrufbar, kein Schlüssel-Filter, in keiner Policy genutzt | mittel: liest jede Einstellung als Zahl, auch Schlüssel, die für Mitglieder nicht freigegeben sind | Recht für authenticated entziehen (wird nur intern genutzt) |

Vorläufiger Befund: **kein Leck in den fachlichen RPCs**. Die Rollenprüfung habe ich per Textsuche im Funktionscode bestätigt. Beim Umsetzen lese ich jede Staff-RPC Zeile für Zeile. Findet sich dabei etwas, melde ich es, bevor ich es ändere.

## C. Hilfsfunktionen

Wichtig: Policies und Sichten rufen diese Funktionen als angemeldeter Nutzer auf. Wenn man authenticated das Ausführungsrecht entzieht, gehen alle Policies kaputt, die sie verwenden.

| Funktion | Nutzung | Risiko bei direktem Aufruf | Empfehlung |
|---|---|---|---|
| has_role(_user_id, _rolle) | in keiner Policy, nur in ist_admin/ist_staff (laufen mit Besitzerrechten) | mittel: ein Mitglied kann die Rolle jedes anderen Kontos abfragen | Recht für authenticated **entziehen** |
| darf_markt_verwalten(_user_id, _markt) | 1 Policy | gering: verrät, ob ein Konto Staff für einen Markt ist | Policy auf `ist_staff`/`mein_markt` umschreiben, dann Recht entziehen; sonst Schutz wie unten |
| ist_admin(_user_id) | 14 Policies | gering: verrät Admin-Status anderer | Recht bleibt (Policies brauchen es); Schutz unten |
| ist_staff(_user_id) | 14 Policies, 2 Sichten | gering: verrät Staff-Status anderer | wie ist_admin |
| ist_aktiv(_user_id) | 20 Policies, 10 Sichten | mittel: verrät, ob ein **inaktives** Konto gesperrt ist | wie ist_admin |
| mein_markt(_user_id) | 4 Policies, 1 Sicht | mittel: verrät den Markt auch inaktiver Konten | wie ist_admin |

**Schutz für die vier Funktionen, die Policies brauchen:** Beim Aufruf als Mitglied (auth.uid() gesetzt, Aufruf über die Schnittstelle) und mit fremder user_id ohne Staff-Rolle gibt die Funktion `false` bzw. `null` zurück. Policies übergeben immer `auth.uid()` und funktionieren weiter. Interne SECURITY-DEFINER-Funktionen, die fremde IDs prüfen (zum Beispiel match_anlegen mit `ist_aktiv(p_creator_b)`), laufen mit Besitzerrechten und werden über `current_user` erkannt und nicht eingeschränkt. Diese Unterscheidung wird vor dem Einspielen mit Rechtechecks bestätigt. Gelingt sie nicht sauber, bleibt es bei der Dokumentation als geringes Restrisiko und ich frage nach.

## D. Fix-Paket nach Freigabe

1. Migration 0014 `sicherheit_haertung`:
   - `mitglieder_sicht` mit ausdrücklichem `security_invoker=false`.
   - REVOKE EXECUTE für authenticated auf `has_role`, `einstellung_int`, `darf_markt_verwalten` (nach Umschreiben der einen Policy).
   - Schutz für fremde IDs in `ist_admin`, `ist_staff`, `ist_aktiv`, `mein_markt`, Logik unverändert für den eigenen Aufruf.
2. drizzle/AGENTS.md: eine Regel je Sicht, warum definer, und eine Regel zu Hilfsfunktionen.
3. scripts/rls-check.ts:
   - je Sicht: Inaktiver sieht 0 Zeilen, fremde Diamanten nur bei Freigabe, `saison_monat_wertung` für Mitglieder nicht lesbar.
   - je geänderter Funktion: Mitglied kann has_role/einstellung_int/darf_markt_verwalten nicht aufrufen; ist_aktiv/mein_markt/ist_staff/ist_admin mit fremder ID liefern für Mitglieder nichts, mit eigener ID das richtige Ergebnis.
   - alle bisherigen Checks und Vitest laufen weiter; Push pausiert, Testkonten entfernt, Akademija- und Quizinhalte unverändert.
4. Keine Oberfläche, keine neuen Tabellen, keine Texte.

## Grobe Schätzung in Lovable-Credits

- Datenbank (Migration, Funktionen einzeln gegenlesen): ca. 3 bis 5
- Oberfläche: 0
- Tests (rls-check erweitern, alle Testläufe): ca. 3 bis 5
- Gesamt: ca. 6 bis 10

