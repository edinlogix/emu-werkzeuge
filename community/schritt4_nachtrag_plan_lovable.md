# Nachtrag Schritt 4, Plan von Lovable (04.11.2026, ~10:50 UTC)

Quelle: Lovable .lovable/plan.md, Antwort auf umsg_01m6k2q5z3f8w9pfb7j1brsm09 (Plan-Modus, Karte plan--show offen, nicht im Editor bestätigen). Commit d9fbd2b (nur Plan-Datei).

Bau in zwei Läufen: Lauf 1 = Teil A + B, Lauf 2 = Teil C + D, jeweils nach eigener Freigabe. Leitsatz „Gemeinschaft, keine Märkte“ kommt ins Projektwissen.

## Teil A: Schritt 4 fertigstellen (bestätigt)
- Autorenkarte (Name, Rolle oder „EMU Live“, ohne Markt) in Lektion, KvizDana, Kampagnendetail.
- KampagneEditor: Typ, Termin (Wiener Zeit über wienLokalZuIso), Link nur https. Liste/Detail/KampagneInfo zeigen Challenge und Termin; Termin mit „Prijavi se“, keine Punkte.
- Datenschutz Punkt 3 bs/de/en: letzte Nutzung (Zweck, sichtbar Manager/Admin), Fragen an Manager; Stand = Freigabedatum.
- Onboarding-Ausnahme für Staff, aktivitaet_melden im Mitglieder-Gate, i18n/Fehlertexte, drizzle/AGENTS.md.

## Teil B: Gemeinschaftsregel (Migration 0019)
Markt sehen Mitglieder heute in: start, profil, kampagnen.index, matches.index/$id, MatchKarte, ExternGegner, TippKarte, mitglieder, rangliste, saison, SaisonKarte, SaisonTeile, DiamantenAnsicht, MonatsArchiv, MarktPokal, pitaj, AutorKarte. Alle Markt-Etiketten, -Filter, -Reiter dort entfernen; Staff sieht Markt nur in Administracija, Studio, Dashboard.
- Beiträge: Editor-Standard null; Schalter „Nur für eine Region“, Manager nur eigene. Policy und kommentare_sicht unverändert.
- Inhalte: Standard „alle“, kein MARKT_PFLICHT; Schreibgrenze aus Schritt 1 bleibt.
- Tagesquiz: quiz_tagessatz(date,text) entfernen, quiz_heute/quiz_antworten wieder auf quiz_tagessatz(date). Empfehlung: quiz_fragen.markt bleibt ohne Wirkung mit DEPRECATED-Kommentar (Entfernen wäre eine blockierte Spaltenlöschung), Editor zeigt das Feld nicht mehr.
- Pitaj: manager_fragen_sicht für alle aktiven Mitglieder, jeder Manager antwortet/entfernt, frage_stellen benachrichtigt alle Manager und Admins. Spalte markt nur Info.
- Monatswertung: saison_monat_wertung ohne Partition, saison_monate Top 3 gesamt, meine_saison liefert platz_monat, monat_abschluss_senden ohne Markt. Wochenrangliste (rangliste_woche_sicht) prüfen, gleich behandeln; Rangliste-Seite eine Liste.
- Pokal: Einstellung pokal_sichtbar=false (Whitelist für Mitglieder), Karte und Seite ausgeblendet, Sicht/Daten bleiben.
- Dashboard bleibt je Markt. Kampagnen, Stufenkurse, Codes, Matches unverändert.

## Teil C: Anmeldung mit Handle (Migration 0020)
- Feld „TikTok-Handle oder E-Mail“; Weiche: @ an Position > 0 = E-Mail. Gemeinsame Normalisierung (trim, Kleinbuchstaben, führendes @ weg, ^[a-z0-9._]{2,24}$) in src/lib/handle.ts und handle_normalisieren in SQL, genutzt bei Anmeldung, Codes, Registrierung, Staff-Änderung, Backstage.
- Server-Route /api/public/anmelden (wie push-senden, keine Edge Function): löst Handle serverseitig über Admin-Client auf, ruft normale Passwortanmeldung, gibt nur access_token/refresh_token zurück; Client setzt sie mit supabase.auth.setSession. Immer gleiche Meldung „Handle oder Passwort stimmt nicht“.
- Tabelle anmelde_versuche (schluessel text, art handle|ip, fehler int, gesperrt_bis, aktualisiert_am), RLS an, keine Client-Rechte, Funktionen nur service_role. 5 Fehler je Handle = 15 Min Sperre, je IP 20 / 15 Min; Erfolg setzt Handle-Zähler zurück; Cron emu-anmelde-versuche räumt Zeilen älter 1 Tag.
- Passwort mind. 10 Zeichen in Registrierung, Änderung, Zurücksetzen (zod). Die Auth-Einstellungen von Lovable Cloud bieten keine Mindestlänge, die Lovable setzen kann; Prüfung daher in der App (Rechte-Test prüft die Ablehnung im Formular/Server-Route).
- RPC handle_aendern(p_user_id, p_handle, p_ohne_abgleich): Admin alle, Manager eigener Markt; HANDLE_UNGUELTIG, HANDLE_VERGEBEN, KEIN_RECHT, KEIN_ZUGRIFF, HANDLE_NICHT_IM_BACKSTAGE. UI in Članovi.
- Zurücksetzen nimmt Handle oder E-Mail über dieselbe Server-Route, Antwort immer gleich. Datenschutz-Satz.

## Teil D: Backstage-Abgleich (gleiche Migration 0020)
- Tabelle backstage_handles (handle PK, markt, aktiv, stand), RLS, keine Client-Rechte.
- backstage_handles_setzen(jsonb) nur postgres/service_role, leer = Fehler LISTE_LEER, ersetzt vollständig.
- code_anlegen: Vorschlag p_markt muss mit Liste übereinstimmen (sonst MARKT_ABWEICHUNG); bei leerem p_markt Markt aus Liste. p_ohne_abgleich nur Admin, Manager KEIN_RECHT. Leere Tabelle = keine Prüfung.
- abgleich_sicht (owner-rights, nur Staff, Manager eigener Markt) und Seite „Backstage-Abgleich“; Code-Maske mit Suche (RPC backstage_suchen). Kein Sperren bei fehlenden Handles. Keine Löschpflicht. Datenschutz-Satz.

## Tests
rls-check/test-schutz für alle neuen und geänderten RPCs in fünf Rollen plus alle genannten Sonderfälle; Vitest: Markdown, Uvod-Weiterleitung, Eingabe-Weiche, Normalisierung; Klicktest 375 px laut Liste. Testkonten nur Testpräfix, uk, Test-Handles nur im Lauf, Push pausiert und danach an.

## Risiken für echte Daten
- Teil B ändert keine Inhalte; nur Funktionen/Sichten. Aktivzählungen vor/nach werden verglichen.
- Rangliste: bisherige Monatsplätze je Markt werden gesamt neu berechnet (keine gespeicherten Plätze, nur Anzeige).
- backstage_handles_setzen darf echte Liste nicht überschreiben: Tests nutzen eine eigene Testfunktion-Klammer, die die echte Liste vorher sichert und wiederherstellt.

## Offene Annahmen
1. quiz_fragen.markt bleibt als stillgelegte Spalte statt gelöscht.
2. IP-Grenze 20 Fehlversuche je 15 Minuten.
3. code_anlegen: p_markt muss passen oder leer sein.
4. Handle-Anmeldung als Server-Route; E-Mail-Anmeldung bleibt direkt im Gerät.
5. Mindestlänge nur in der App, da keine Cloud-Einstellung verfügbar.
6. Wochenrangliste wird wie Monatsrangliste gemeinsam.
7. Testlauf sichert eine vorhandene Backstage-Liste und stellt sie wieder her.

## Credits (grob)
- Lauf 1 (A+B): Datenbank 4 bis 5, Oberfläche 8 bis 10, Tests 4 bis 5.
- Lauf 2 (C+D): Datenbank 5 bis 6, Oberfläche 6 bis 8, Tests 5 bis 6.
