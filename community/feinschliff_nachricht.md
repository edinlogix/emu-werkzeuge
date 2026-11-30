FEINSCHLIFF nach Teil C (gesendet 20.10.2026 ~21:55, mit 4 Logo-Dateien aus emu-cockpit/brand/)

1. LOGOS, vier Dateien hängen an. Ablegen unter public/brand/ mit den Originalnamen.
- emu-logo.png ist das Logo mit transparentem Hintergrund (Sprechblase „EMU LIVE, TikTok LIVE Partner“). Es ersetzt die Wortmarke: auf /login, /registrieren, /code-eingeben und /warten zentriert oben mit etwa 96 px Höhe, im Kopf der App-Shell links mit etwa 32 px Höhe neben dem Namen „EMU Zajednica“, auf der Seite Mehr oben. Hintergrund bleibt #0B0B12, kein weißer oder blauer Kasten um das Logo.
- emu-badge.png ist dasselbe Logo auf dunkelblauem Grund und wird in der Oberfläche nicht verwendet, nur ablegen.
- emu-favicon.png wird das Favicon, emu-touch-icon.png der apple-touch-icon.
- PWA-Icons icon-192, icon-512 und icon-maskable-512 neu aus emu-logo.png erzeugen, Hintergrund #0B0B12, beim maskable Icon mit 20 Prozent Sicherheitsrand. Manifest-Name „EMU Zajednica“, Kurzname „EMU“, theme_color #0B0B12.
- Die Komponente Wortmarke darf als Text-Fallback bleiben, wenn das Bild nicht lädt.

2. PUSH-SCHLÜSSEL. Erzeuge das VAPID-Schlüsselpaar und lege VAPID_PUBLIC_KEY und VAPID_PRIVATE_KEY als Secrets an. Wenn dafür eine Eingabe des Nutzers nötig ist, zeige das Formular und sage kurz, was er einfügen soll. Der öffentliche Schlüssel muss den Client erreichen (zum Beispiel über die Route, die das Abo anlegt), der private bleibt nur serverseitig. Danach einmal prüfen, dass Abo anlegen, push_token_pruefen und die Route /api/public/push-senden zusammenpassen.

3. ALTE SPALTE. match_wuensche.extern_weitergegeben_am aus Teil A wird nicht mehr verwendet. Wenn kein Code mehr darauf zugreift, per Migration entfernen, damit nur weitergegeben_am bleibt.

Am Ende zwei Sätze: was geändert wurde und ob die Secrets gesetzt sind.
