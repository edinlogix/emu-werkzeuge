Kleine Fehlerbehebung, nur Anzeigetext. Keine Datenbank, keine Migration, keine neuen Funktionen.

**Fehler:** Auf /akademija zeigt jeder Lernpfad den Fortschritt grammatisch falsch an, wenn ein Pfad nur 1 Kurs hat:
- bs: „0 od 1 kurseva završeno“
- de: „0 von 1 Kursen erledigt“
- en: „0 of 1 courses done“

Betroffen ist der Schlüssel `akademija.pfad_fortschritt` mit {x} von {y}. Das Wort nach {y} muss sich nach {y} richten.

**So bitte lösen:**
- bs: „kursa“, wenn y mod 10 = 1 und y mod 100 ≠ 11, oder wenn y mod 10 zwischen 2 und 4 liegt und y mod 100 nicht zwischen 12 und 14. Sonst „kurseva“. Beispiele: 1 → „0 od 1 kursa završeno“, 3 → „1 od 3 kursa završeno“, 5 → „2 od 5 kurseva završeno“, 11 → „od 11 kurseva“, 21 → „od 21 kursa“.
- de: y = 1 → „Kurs“, sonst „Kursen“. Also „0 von 1 Kurs erledigt“, „1 von 3 Kursen erledigt“.
- en: y = 1 → „course“, sonst „courses“. Also „0 of 1 course done“, „1 of 3 courses done“.

Setz es so um, wie es zum bestehenden i18n passt, zum Beispiel mit getrennten Schlüsseln oder einer kleinen Plural-Hilfe. Ändere nur diese Anzeige. Wenn es ohne großen Aufwand geht, ergänze einen kurzen Test für 1, 3, 5, 11 und 21.

Nicht veröffentlichen, das macht Edin.
