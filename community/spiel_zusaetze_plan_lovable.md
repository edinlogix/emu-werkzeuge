# Plan: Gift Catch – Herausfordern und Gemeinschaftsziel (Migration 0033)

Quelle: Lovable-Plan vom 10.11.2026, Plan-Auftrag umsg_01m72fwt3hfm6vxdyfyxsm1rm8, Plan-Datei `.lovable/plan.md` im Commit c149065d. 1 Credit. Noch nichts gebaut. Veröffentlicht ist fc1678f4 mit Migration 0032.

Zwei Bauläufe, jeder einzeln freizugeben. Empfohlene Reihenfolge laut Lovable: zuerst Zusatz 2 (klein), dann Zusatz 1.

## Zusatz 1: Herausfordern

**Ablauf**
- Unter „Igra" (Bestenlisten) und in der Mitgliederliste gibt es bei jedem anderen aktiven Mitglied den Knopf „Izazovi". Die Herausforderung wird angelegt, die herausgeforderte Person bekommt einen Hinweis.
- Beide spielen je genau eine eigene Runde dafür („Igraj izazov"). Es ist eine normale Runde mit denselben Prüfungen und derselben Tagesgrenze von 30, nur mit Bezug auf die Herausforderung. Eine verfallene oder unplausible Runde zählt als 0 Punkte.
- Frist: 48 Stunden ab Anlage. Wenn beide gespielt haben, ist das Ergebnis sofort sichtbar und beide bekommen einen Hinweis. Wenn nur eine Seite gespielt hat oder keiner, verfällt die Herausforderung beim nächsten Aufruf ohne Wertung, ohne Gewinner und ohne Hinweis. Die gespielte Punktzahl bleibt verborgen.
- Annehmen ist nicht nötig, Ablehnen schon („Odbij"). Die herausfordernde Person kann zurückziehen, solange die andere Seite noch nicht gespielt hat.
- Im Ergebnis gibt es den Knopf „Revanš". Er legt eine neue Herausforderung in Gegenrichtung an und unterliegt denselben Grenzen.
- Ergebnis: höhere Punktzahl gewinnt, gleich = unentschieden. Angezeigt werden nur Handle und Punkte beider Seiten.

**Grenzen**
- Sich selbst herausfordern: `EIGENES_KONTO`. Inaktives Ziel: `NICHT_GEFUNDEN`.
- Blockierung aus dem Chat in einer der beiden Richtungen: `BLOCKIERT`. Bestehende offene Herausforderungen verfallen bei einer Blockierung.
- Höchstens 1 offene Herausforderung je Paar, egal in welche Richtung: `SCHON_OFFEN`.
- Höchstens 5 offene Herausforderungen je Person, angelegt und erhalten zusammen: `ZU_VIELE_OFFEN`.
- Höchstens 10 neue Herausforderungen je Person und Tag: `ZU_VIELE_OFFEN`.
- Keine Einsätze, keine Käufe, keine Diamanten.

**Saisonpunkte: Standard nein.** Zwei Mitglieder könnten sich sonst Siege zuschieben. Eine Herausforderungsrunde zählt aber wie jede Runde für Bestenliste und Wochenrekord.

**Profilschalter:** kein neuer. Standard ist `erinnerung_saison` („Sezona"). Hinweise erscheinen immer in der App, Push nur mit diesem Schalter.

**Datenbank (0033, Teil 1)**
- Neue Tabelle `spiel_herausforderungen`: id, von, an, erstellt_am, frist_bis, runde_von, runde_an, status (offen/fertig/verfallen/abgelehnt/zurueckgezogen), revanche_von. Ohne Rechte für Clients, mit RLS.
- RPCs: `herausforderung_anlegen`, `herausforderung_ablehnen`, `herausforderung_zurueckziehen`, `herausforderung_liste`.
- `spiel_start(p_herausforderung)` bekommt einen optionalen Parameter, `spiel_ende` trägt die Runde ein und schließt die Herausforderung ab.
- Hinweise über `benachrichtigen` mit Schlüssel `herausforderung:<id>:neu|ergebnis`, Link `/igra?reiter=izazovi`.
- Verfallen ohne Cron: jeder Aufruf der Liste und jede Anlage setzt abgelaufene Herausforderungen auf verfallen.

**Oberfläche:** Reiter „Izazovi" auf „Igra", Knopf „Izazovi" in Bestenlisten und Mitgliederliste, Texte in bs, de, en.

**Tests:** Vitest für Gewinnerregel, Frist, Grenzen; Rechtetest nur mit Testkonten; Klicktest 375 px.

**Credits:** Datenbank ca. 5, Oberfläche ca. 4, Tests ca. 3, zusammen ca. 12.

## Zusatz 2: Wöchentliches Gemeinschaftsziel

**Ablauf**
- Auf „Igra" und in der Startseitenkachel zeigt ein Balken die Summe der Spielpunkte aller aktiven Mitglieder in dieser Woche (Montag 00:00 bis Sonntag 24:00 Wiener Zeit) gegen das Ziel, zum Beispiel „12.340 / 20.000".
- Keine Liste, kein Markt, keine Namen.

**Standards**
- Zielwert: neue Einstellung `spiel_gemeinschaftsziel`, Standard 20.000 Punkte, vom Admin änderbar. Eine Einstellung mehr (dann 14).
- Beim Erreichen: nur Anzeige („Cilj postignut!"). Keine Saisonpunkte, kein Abzeichen.
- Zählung: nur gewertete Runden, auch Herausforderungsrunden.

**Datenbank (0033, Teil 2):** Sicht `spiel_ziel_sicht` liefert Woche, Summe, Ziel, erreicht. Keine neue Tabelle, kein Cron-Job.

**Oberfläche:** Balken auf „Igra" und in der Kachel, Admin-Feld in den Einstellungen, Texte in bs, de, en.

**Credits:** Datenbank ca. 1, Oberfläche ca. 2, Tests ca. 1, zusammen ca. 4.

## Gemeinsame Regeln
- Nur ergänzende Migration, kein neuer Cron-Job.
- `mitglied_loeschen` löscht Herausforderungen des Kontos; der Monatsjob löscht beendete Herausforderungen nach 12 Monaten.
- Rechtetest in der neuen Form, Backstage-Liste nicht leeren, Push nicht pausieren.
- Rechtstexte unverändert. Vorschlag für Edin: in Abschnitt 3 nach „Gift Catch" „deine Herausforderungen im Spiel mit Gegner, Punkten und Zeitpunkt"; in Abschnitt 5 „Bei einer Herausforderung sieht die andere Person deinen Handle und deine Punkte dieser Runde."

## Offene Fragen (mit Standard)
1. Frist 48 Stunden? Standard: ja.
2. Saisonpunkte für Herausforderungen? Standard: nein.
3. Profilschalter `erinnerung_saison` für den Push? Standard: ja.
4. Grenzen 1 je Paar, 5 offen, 10 je Tag? Standard: ja.
5. Zielwert als Admin-Einstellung mit 20.000? Standard: ja.
6. Beim Erreichen nur Anzeige? Standard: ja.
7. Nur gewertete Runden zählen? Standard: ja.

## Weglassbar ohne Schaden
- Einstieg über die Mitgliederliste: spart ca. 1 Credit.
- „Ablehnen" und „Zurückziehen": spart ca. 1 Credit.
- Gemeinschaftsziel in der Startseitenkachel: spart ca. 0,5 Credit.
- Admin-Einstellung für den Zielwert: spart ca. 0,5 Credit, dann nicht änderbar.

## Gesamt
Ca. 16 Credits (Zusatz 1 ca. 12, Zusatz 2 ca. 4). Beide passen in eine Migration 0033.
