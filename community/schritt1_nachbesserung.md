Nachbesserung zu Schritt 1, zuerst nur der Plan, noch nichts ändern

Rückmeldung des Projektinhabers zur Migration 0014:

1. Der Schutz über request.path in helfer_fremd_gesperrt wird ersetzt durch eine saubere Trennung der Hilfsfunktionen.
- Interne Varianten _ist_aktiv, _ist_staff, _ist_admin, _mein_markt, _has_role mit der bisherigen Logik, SECURITY DEFINER mit festem search_path, ohne EXECUTE für authenticated und anon.
- Alle SECURITY-DEFINER-Funktionen und Trigger, die eine fremde user_id oder einen fremden Markt prüfen, zum Beispiel match_anlegen mit ist_aktiv(p_creator_b), wunsch_annehmen, match_ergebnis, match_freigeben, mitglied_setzen, rolle_setzen, mitglied_loeschen, bingo_abschluss und die Erinnerungsfunktionen, rufen nur noch die internen Varianten auf.
- Die öffentlichen Funktionen ist_aktiv, ist_staff, ist_admin, mein_markt und has_role bleiben für Policies und Sichten aufrufbar. Bei fremder user_id liefern sie das echte Ergebnis nur, wenn auth.uid() Staff ist, sonst false beziehungsweise null. Bei eigener user_id wie bisher. Policies übergeben immer auth.uid() und bleiben unverändert.
- helfer_fremd_gesperrt wird entfernt.
- Prüfe, dass keine Policy und keine Sicht eine fremde user_id an die öffentlichen Funktionen übergibt, weil Policies und Sichten als aufrufender Nutzer laufen. Wo das vorkommt, als Fund melden.

2. Vor dem Einspielen: eine Liste aller Funktionen und Trigger, die auf die internen Varianten umgestellt werden, mit dem jeweiligen Aufruf.

3. Die Staff-RPCs werden Zeile für Zeile gelesen, nicht per Textsuche: mitglied_setzen, mitglied_loeschen, rolle_setzen, kampagne_erfuellt, kampagne_speichern, kampagne_status_setzen, beitrag_speichern, kommentar_entfernen, match_anlegen, match_extern_anlegen, match_freigeben, match_absagen, match_ergebnis, wunsch_weitergegeben, code_anlegen, rangliste_eintragen, schulung_kurs_speichern, schulung_lektion_speichern, schulung_frage_speichern, schulung_sortieren, schulung_stand_mitglieder, quiz_frage_speichern, quiz_frage_aktiv. Ergebnis als Tabelle: Funktion, Prüfung von auth.uid, Prüfung der Rolle, Prüfung des Markts, Ergebnis „geprüft, kein Fund“ oder „Fund“ mit Beschreibung. Funde werden erst nach Freigabe geändert.

4. rls-check.ts erweitern: Match mit fremdem Creator anlegen, Wunsch annehmen, Manager-Freigabe und Ergebnis funktionieren weiter; Mitglied mit fremder user_id bekommt von den öffentlichen Funktionen false oder null; Staff bekommt das echte Ergebnis; die internen Varianten sind für authenticated und anon nicht aufrufbar; alle bisherigen Checks und Vitest bleiben grün. Push pausieren und danach einschalten, Testkonten entfernen, Akademija-Inhalte und echte Daten unverändert.

5. drizzle/AGENTS.md: die Regel zu den Hilfsfunktionen auf die neue Trennung umschreiben.

Ergänzung des Projektinhabers (04.11.2026, nach dem Senden, geht mit der Freigabe an Lovable): Auch darf_markt_verwalten bekommt eine interne Variante _darf_markt_verwalten ohne EXECUTE für authenticated und anon. Die neun Funktionen code_anlegen, kampagne_erfuellt, match_absagen, match_anlegen, match_ergebnis, match_extern_anlegen, match_freigeben, mitglied_setzen und wunsch_weitergegeben rufen nur noch diese interne Variante auf, damit die Trennung überall gleich ist. Keine Policy nutzt darf_markt_verwalten mehr, keine Policy übergibt eine fremde user_id an die öffentlichen Hilfsfunktionen, beides in der Datenbank geprüft.

Zuerst nur der Plan mit der Umstellungsliste aus Punkt 2, der Prüftabelle aus Punkt 3 und der Credit-Schätzung. Danach wartet die Migration auf die Freigabe im Chat. Keine Änderung an Code oder Datenbank vorher.
