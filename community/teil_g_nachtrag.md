Nachtrag zu Teil G: Löschung nach 24 Monaten

Entscheidung der Agentur: Nach 24 Monaten werden nur LIVE-Tage gelöscht. Punkte bleiben für immer, weil die Stufe daraus berechnet wird. Bitte klein halten.

A DATENBANK
- Funktion live_tage_aufraeumen(): löscht Zeilen aus live_tage, deren tag älter als 24 Monate ist. Nur für service_role, nicht für authenticated oder anon. Rückgabe: Zahl der gelöschten Zeilen.
- pg_cron-Job emu-live-tage-aufraeumen: am 2. jedes Monats um 03:00 Europe/Vienna, beide Stunden für Winter- und Sommerzeit wie bei den anderen Jobs, die Funktion prüft die Wiener Zeit selbst.
- Punkte, Tipps, Quiz-Antworten, Bingo und schulung_fortschritt werden nicht angefasst.

B DATENSCHUTZTEXT
Auf /datenschutz in Punkt 8 den Satz „LIVE-Tage und Punkte älter als 24 Monate löschen wir.“ ersetzen durch:
„LIVE-Tage älter als 24 Monate löschen wir. Punkte bleiben gespeichert, weil deine Stufe daraus berechnet wird.“
bs und en entsprechend übersetzen. Der Stand „3. November 2026“ bleibt.

C TESTS
- Ein Test, der prüft: Zeilen älter als 24 Monate werden gelöscht, jüngere bleiben, Punkte bleiben unverändert. Testdaten danach entfernen.
- Rechte-Check: Mitglied und Manager können live_tage_aufraeumen nicht aufrufen.

Die Migration wartet wie immer auf Edins Freigabe. Am Ende kurz auflisten, was geändert wurde.
