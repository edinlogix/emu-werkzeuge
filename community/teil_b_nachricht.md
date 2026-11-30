TEIL B von drei: Zugang fertigstellen, Feed, Kampagnen, Profil, Mitglieder, Benachrichtigungen, Admin-Bereich. Backend aus Teil A unverändert verwenden, keine neuen Tabellen oder Spalten. Alle Texte in bs, de, en.

ZWEI NACHBESSERUNGEN AUS TEIL A, zuerst erledigen
1. RPC mitglied_setzen: Manager dürfen nur Mitglieder ihres eigenen Markts freischalten, sperren oder die Liga setzen. Prüfung über darf_markt_verwalten(auth.uid(), markt des Zielprofils); Admin darf alle. Fehler KEIN_ZUGRIFF.
2. RPC rolle_setzen: ein Admin darf sich nicht selbst die Admin-Rolle entziehen. Fehler EIGENES_KONTO.

ZUGANG
- /registrieren: Einladungscode, E-Mail, Passwort, Sprache. Nach Erfolg code_einloesen aufrufen, dann direkt in den Feed. Fehlercodes CODE_UNGUELTIG, CODE_ABGELAUFEN, CODE_EINGELOEST, HANDLE_VERGEBEN als Klartext in der Nutzersprache.
- Seite „Code eingeben“ für Nutzer mit Sitzung ohne Profil, gleiche Fehlerbehandlung.
- Wartemeldung für aktiv = false bleibt wie in Teil A.

START, Feed (/)
- Angepinnte Beiträge oben mit Nadel-Symbol. Darunter veröffentlichte Beiträge nach Datum absteigend, Seiten zu 20 mit „Mehr laden“.
- Karte: Art-Kennzeichen (Ankündigung, Update, LIVE Fest) als Chip in Cyan, Titel, erste drei Zeilen, Datum relativ („vor 2 Stunden“), Kommentarzahl.
- Beitrag öffnen (/beitrag/:id): Volltext mit Absätzen und anklickbaren Links, Bild falls vorhanden, Kommentare chronologisch, Eingabefeld unten (max 1000 Zeichen mit Zähler), gelöschte Kommentare als „Kommentar entfernt“. Eigene Kommentare, Manager und Admin haben „Entfernen“ mit Rückfrage.
- Leerer Feed: freundlicher Hinweis mit Illustration aus Lucide-Icons.

KAMPAGNEN (/kampagnen)
- Reiter Aktiv und Beendet.
- Karte: Titel, Zeitraum, Ziel, Preis, Teilnehmerzahl, Knopf „Ich mache mit“ in Pink oder „Angemeldet“ mit Häkchen und Option „Abmelden“. Knopf ruft kampagne_teilnehmen / kampagne_verlassen.
- Detail (/kampagnen/:id): Beschreibung, Teilnehmerliste mit Handle und Anzeigename, bei beendeten Kampagnen Ergebnis je Teilnehmer, Kommentare wie beim Beitrag.

PROFIL (/profil)
- Anzeige: Handle in Monospace, Markt, Liga, Beitritt.
- Bearbeiten: Anzeigename, Sprache, Streamplan (Mehrzeilenfeld), Zahlen-Freigabe mit Erklärung „Wenn an, sehen andere Mitglieder deine Diamanten in der Rangliste. Standard ist aus.“
- Push: Knopf „Benachrichtigungen aufs Handy“ ruft die Push-Abo-Funktion aus Teil A, zeigt den Zustand (an, aus, vom Browser blockiert). Hinweis für iPhone: erst App zum Startbildschirm hinzufügen.
- Abmelden.

MITGLIEDER (/mitglieder)
- Liste aus mitglieder_sicht, Filter nach Markt, Suche nach Handle und Anzeigename.
- Karte: Handle, Anzeigename, Markt, Liga, Streamplan. Kein Diamanten-Wert hier.

BENACHRICHTIGUNGEN (/benachrichtigungen)
- Liste, ungelesen fett mit Punkt in Cyan. Antippen öffnet link und setzt gelesen_am. Knopf „Alle gelesen“.
- Glocke im Kopf zeigt die Zahl ungelesener, aktualisiert sich über Realtime.

ADMIN (nur manager und admin, unter Mehr → Admin)
- /admin: Kacheln Beiträge, Kampagnen, Mitglieder, Codes, Matches (Platzhalter bis Teil C), Rangliste (Platzhalter bis Teil C), Einstellungen (nur admin).
- /admin/beitraege: Liste mit Status Entwurf/Veröffentlicht, Filter Markt. Neu/Bearbeiten: Art, Titel, Text (Mehrzeilenfeld mit Vorschau), Bild-URL, Markt (Alle, BK, DE, UK), Anpinnen. Knöpfe „Als Entwurf speichern“ und „Veröffentlichen“ (setzt veroeffentlicht_am). Veröffentlichte Beiträge zeigen, wie viele Benachrichtigungen erzeugt wurden.
- /admin/kampagnen: Liste mit Status. Neu/Bearbeiten: alle Felder. Status-Knöpfe Entwurf → Aktiv → Beendet. Teilnehmerliste mit Feld ergebnis_text je Teilnehmer, Speichern inline.
- /admin/mitglieder: Liste mit Filter Markt und Status aktiv/gesperrt, Suche. Je Zeile: Freischalten/Sperren über mitglied_setzen, Liga setzen, bei admin Rolle setzen über rolle_setzen. Manager sehen nur ihren Markt.
- /admin/codes: Liste offener und eingelöster Codes mit Handle, Markt, gültig bis. „Code anlegen“ einzeln (Handle, Markt) und „Liste anlegen“ (ein Handle je Zeile, Markt wählen). Je Code: Kopieren und Teilen mit vorformuliertem Text in bs: „Pozdrav! Pozivamo te u EMU Zajednicu. Registruj se ovdje: {url} i unesi kod {code}.“
- /admin/einstellungen (nur admin): app_name, standard_sprache, admin_bootstrap_emails, match_max_runden, wunsch_gueltig_tage als Formular.

QUALITÄT
- Alle Listen mit Lade-, Leer- und Fehlerzustand.
- 375 px ohne seitliches Scrollen, Knöpfe 44 px, Fokusring sichtbar.
- Keine festen Strings, alles über i18n in drei Sprachen.
- Am Ende kurz auflisten: alle Seiten, welche RPCs sie rufen, und bestätigen, dass Creator keine Admin-Seiten erreichen, auch nicht über direkte Adressen.
