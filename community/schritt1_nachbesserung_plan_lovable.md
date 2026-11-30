# Schritt 1, Nachbesserung: getrennte Hilfsfunktionen

Plan-Karte von Lovable, 04.11.2026 09:22, Nachricht aimsg_01m6jt9jcwe2pvkzy6y5mp3eqv. Unverändert übernommen.

Stand der Datenbank: ausgelesen am 04.11.2026. Bis zur Freigabe ändere ich nichts.

## 1. Geplante Umstellung

- Neue interne Funktionen `_ist_aktiv`, `_ist_staff`, `_ist_admin`, `_mein_markt`, `_has_role` mit genau der Logik von vor 0014. Sie sind SECURITY DEFINER, haben `search_path = public`, und authenticated, anon und public bekommen kein Ausführungsrecht.
- `darf_markt_verwalten` (seit 0014 nur intern) ruft künftig nur die internen Funktionen auf.
- Die öffentlichen Funktionen `ist_aktiv`, `ist_staff`, `ist_admin`, `mein_markt` und `has_role`:
  - bei eigener ID oder wenn auth.uid() Staff ist: das echte Ergebnis über die internen Funktionen;
  - sonst `false` bzw. `null`.
- `helfer_fremd_gesperrt` wird entfernt. Die Prüfung über den Aufrufpfad entfällt.
- **Policies und Sichten:** Alle Aufrufe gelesen. Jede Policy und jede Sicht übergibt nur `auth.uid()`. **Kein Fund**, sie bleiben unverändert.

## 2. Umstellungsliste: Funktionen und Trigger mit fremder ID oder fremdem Markt

| Funktion / Trigger | heutiger Aufruf | neu |
|---|---|---|
| darf_markt_verwalten | ist_admin(_user_id), ist_aktiv(_user_id), has_role(_user_id,'manager'), mein_markt(_user_id) | _ist_admin, _ist_aktiv, _has_role, _mein_markt |
| match_anlegen | mein_markt(p_creator_a), mein_markt(p_creator_b), ist_aktiv(p_creator_a), ist_aktiv(p_creator_b) | _mein_markt, _ist_aktiv |
| match_extern_anlegen | ist_aktiv(p_creator_a), mein_markt(p_creator_a) | _ist_aktiv, _mein_markt |
| match_freigeben | mein_markt(v_m.creator_a), mein_markt(v_m.creator_b) | _mein_markt |
| match_absagen | mein_markt(v_m.creator_a), mein_markt(v_m.creator_b) | _mein_markt |
| match_ergebnis | mein_markt(v_m.creator_a), mein_markt(v_m.creator_b) | _mein_markt |
| wunsch_annehmen | ist_aktiv(v_w.user_id) | _ist_aktiv |
| mitglied_setzen | has_role(p_user_id,'admin') | _has_role |
| rolle_setzen | has_role(p_user_id,'admin') | _has_role |
| mitglied_loeschen | has_role(p_user_id,'admin') | _has_role |
| Trigger tg_punkte_stufe | ist_aktiv(new.user_id), läuft z. B. beim Ergebnis durch einen Creator für den Gegner | _ist_aktiv |

Ich habe alle Funktionen gelesen, die die Hilfsfunktionen aufrufen. Nur die oben genannten geben eine fremde ID weiter. `bingo_abschluss`, `quiz_erinnerungen_senden`, `tipp_erinnerungen_senden`, `match_erinnerungen_senden` und `monat_abschluss_senden` rufen keine Hilfsfunktion auf. Sie filtern direkt über `profiles.aktiv` und brauchen keine Umstellung. Alle anderen RPCs übergeben nur `v_uid = auth.uid()` und bleiben bei den öffentlichen Funktionen. Das ist gleichwertig, weil die eigene ID immer das echte Ergebnis liefert.

## 3. Prüftabelle der Staff-RPCs (aus dem vollständigen Funktionscode gelesen)

| Funktion | auth.uid | Rolle | Markt | Ergebnis |
|---|---|---|---|---|
| mitglied_setzen | ja, NICHT_ANGEMELDET | ist_staff, Admin-Ziel nur durch Admin | darf_markt_verwalten, KEIN_ZUGRIFF | geprüft, kein Fund |
| mitglied_loeschen | ja | ist_admin; nicht eigenes Konto; letzter Admin geschützt | nicht nötig (nur Admin) | geprüft, kein Fund |
| rolle_setzen | ja | ist_admin; EIGENES_KONTO; LETZTER_ADMIN | nicht nötig | geprüft, kein Fund |
| kampagne_erfuellt | ja | ist_staff | darf_markt_verwalten über Markt des Teilnehmers, KEIN_ZUGRIFF | geprüft, kein Fund |
| kampagne_speichern | ja | ist_staff | **keine** | **Fund F1:** Ein Manager kann Kampagnen für fremde Märkte oder für alle anlegen und jede bestehende Kampagne per ID ändern |
| kampagne_status_setzen | ja | ist_staff | **keine** | **Fund F1:** Ein Manager kann den Status von Kampagnen fremder Märkte setzen |
| beitrag_speichern | ja | ist_staff | **keine** | **Fund F2:** Ein Manager kann Beiträge für fremde Märkte oder für alle schreiben und jeden Beitrag per ID ändern |
| kommentar_entfernen | ja | Autor oder ist_staff | **keine** | **Fund F3:** Ein Manager kann Kommentare in jedem Markt entfernen |
| match_anlegen | ja | ist_staff | ein Creator im eigenen Markt (Admin alle), KEIN_ZUGRIFF | geprüft, kein Fund |
| match_extern_anlegen | ja | ist_staff | darf_markt_verwalten(Markt creator_a), Gültigkeit vorher | geprüft, kein Fund |
| match_freigeben | ja | ist_staff | ein Creator im eigenen Markt, KEIN_ZUGRIFF | geprüft, kein Fund |
| match_absagen | ja | beteiligt oder Staff | Staff nur bei Creator im eigenen Markt | geprüft, kein Fund |
| match_ergebnis | ja | beteiligt oder Staff | Staff nur bei Creator im eigenen Markt (seit 0009 auch beim ersten Ergebnis) | geprüft, kein Fund |
| wunsch_weitergegeben | ja | ist_staff | darf_markt_verwalten | **Fund F4 (klein):** Bei fremdem Markt kommt `KEIN_RECHT` statt `KEIN_ZUGRIFF` |
| code_anlegen | ja | über darf_markt_verwalten | darf_markt_verwalten | **Fund F4 (klein):** gleicher Fall, fremder Markt ergibt `KEIN_RECHT` |
| rangliste_eintragen | ja | ist_admin | nicht nötig | geprüft, kein Fund |
| schulung_kurs_speichern | ja | ist_admin | nicht nötig | geprüft, kein Fund |
| schulung_lektion_speichern | ja | ist_admin | nicht nötig | geprüft, kein Fund |
| schulung_frage_speichern | ja | ist_admin | nicht nötig | geprüft, kein Fund |
| schulung_sortieren | ja | ist_admin | nicht nötig | geprüft, kein Fund |
| schulung_stand_mitglieder | ja | ist_staff | Admin alle, sonst nur eigener Markt | geprüft, kein Fund |
| quiz_frage_speichern | ja | ist_admin | nicht nötig | geprüft, kein Fund |
| quiz_frage_aktiv | ja | ist_admin | nicht nötig | geprüft, kein Fund |

**Zu F1 bis F3:** Eine Marktgrenze für Manager wurde bisher nur für Mitglieder (Teil B) und Matches (Teil D) festgelegt, nicht für Beiträge, Kampagnen und Kommentare. Ich ändere hier nichts, bis du entscheidest. Ein Vorschlag, wenn du die Grenze möchtest: Manager nur `p_markt` des eigenen Markts, nicht „alle“ und nicht fremde Märkte; bestehende Zeilen nur ändern, wenn deren Markt der eigene ist; Fehler `KEIN_ZUGRIFF`. Bei Kommentaren gilt der Markt des Beitrags bzw. der Kampagne. Admin darf weiter alles.
**Zu F4:** Vorschlag, auf `KEIN_ZUGRIFF` umstellen, wie die Regel für fremde Märkte es vorsieht.
Diese Funde kommen nur nach deiner ausdrücklichen Freigabe in die Migration, sonst bleiben sie offen.

## 4. Tests (scripts/rls-check.ts)

- Match mit Creator aus fremdem Markt durch Admin anlegen; Manager gibt ein Match mit Creator des eigenen Markts frei; Creator nimmt einen fremden Wunsch an; beteiligter Creator trägt das Ergebnis ein, und der Gegner bekommt Punkte und Stufen-Benachrichtigung (prüft tg_punkte_stufe).
- Mitglied mit fremder ID: öffentliche Funktionen liefern false/null. Staff: echtes Ergebnis. Eigene ID: richtig.
- `_ist_aktiv`, `_ist_staff`, `_ist_admin`, `_mein_markt`, `_has_role` und `helfer_fremd_gesperrt` sind für authenticated und anon nicht aufrufbar (nach dem Entfernen existiert die letzte nicht mehr).
- Bei Freigabe von F1 bis F4: je ein Check pro Fund.
- Alle bisherigen Checks (294) und Vitest (110) bleiben grün. Push ist während des Laufs pausiert und wird danach eingeschaltet. Testkonten werden entfernt; Akademija-Inhalte und echte Daten bleiben unverändert.

## 5. drizzle/AGENTS.md

Die Regel zu den Hilfsfunktionen wird ersetzt: interne `_`-Varianten nur für SECURITY-DEFINER-Code mit fremden IDs, öffentliche Varianten für Policies und Sichten (nur auth.uid()), fremde IDs nur für Staff.

## Technische Details

- Migration 0015: interne Funktionen anlegen, REVOKE für sie, `darf_markt_verwalten` und die elf Funktionen aus Abschnitt 2 per `create or replace` mit unveränderter Logik außer den Aufrufnamen, öffentliche Funktionen neu, `drop function helfer_fremd_gesperrt`.
- Die öffentliche Variante prüft Staff über `_ist_staff(auth.uid())`. Eine Rekursion entsteht nicht.

## Grobe Schätzung in Lovable-Credits

- Datenbank: ca. 3 bis 4 (plus ca. 2, wenn F1 bis F4 mitgehen)
- Oberfläche: 0 (bei F1/F2 eventuell ca. 1, damit Manager im Formular nur den eigenen Markt wählen können)
- Tests: ca. 3 bis 4
- Gesamt: ca. 6 bis 8, mit allen Funden ca. 9 bis 11
