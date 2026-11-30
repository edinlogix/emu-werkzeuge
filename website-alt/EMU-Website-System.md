# EMU Live Agentur Website: Systemdatei

Stand: 30.10.2026, nachmittags. Erstellt von Claude aus dem Task „Website auf Lovable“.

Diese Datei beschreibt, wie die Website aufgebaut ist, wo was liegt und welche Regeln gelten. Sie enthält keine Passwörter und keine Schlüssel.

---

## 1. Kurzfassung

- Die Website **https://emu-live-agentur.at** läuft seit 30.10.2026 auf **Lovable** statt auf IONOS.
- Es gibt drei Sprachen: Deutsch, Englisch und Bosnisch. Die deutsche Fassung ist verbindlich.
- Das Kontaktformular schreibt direkt in die EMU-Datenbank. Jede Anfrage wird ein Lead und eine Aufgabe für Nadira.
- Der WhatsApp-Support läuft über Superchat. Die Website ist die Wissensquelle des Superchat-Agenten.
- Es gibt keine Statistik-, Marketing- oder Werbe-Cookies und deshalb kein Cookie-Banner.
- Alles ist live geprüft. Offen ist nur noch die Bestätigung des Datenschutzvertrags durch Lovable.

---

## 2. Bausteine im Überblick

| Baustein | Anbieter | Wo | Hinweis |
|---|---|---|---|
| Website und Hosting | Lovable Labs Sweden AB, Stockholm | Projekt „EMU Live Agency“, ID `2aa48195-9003-468b-9adf-c6b0fbc5ae78`, Workspace „Edin's Lovable“, Plan Pro | Edin veröffentlicht selbst über Publish → Update |
| Auslieferung, Bot-Schutz | Cloudflare, über Lovable | automatisch | setzt das Cookie `__cf_bm` |
| Domain, DNS, E-Mail | IONOS SE, Montabaur | Vertrag 112928704, Webhosting Plus | Domain bis 04.03.2028, Postfach es@emu-live-agentur.at |
| Formular-Datenbank | Supabase, Rechenzentrum Frankfurt | Projekt `jgqzocybgempovnloonj`, Schema `emu` | Tabellen `emu.leads` und `emu.aufgaben` |
| WhatsApp-Support | Superchat, SuperX GmbH, Berlin | Agent „EMU Live Support“ | WhatsApp-Link wa.me/15558584796 |
| Vorschau-Adresse | Lovable | https://emu-live-agency.lovable.app | gleiche Seite wie die Domain |

---

## 3. Seiten und Weiterleitungen

| Sprache | Startseite | Impressum | Datenschutz |
|---|---|---|---|
| Deutsch | /de | /de/impressum | /de/datenschutz |
| Englisch | /en | /en/imprint | /en/privacy |
| Bosnisch | /bs | /bs/impressum | /bs/zastita-podataka |

- Die Wurzel `/` zeigt die deutsche Seite. Wer eine gespeicherte Sprachwahl oder eine nicht deutsche Browsersprache hat, landet sofort auf `/bs` oder `/en`.
- `www.emu-live-agentur.at` und `http://` leiten per 302 auf `https://emu-live-agentur.at` weiter.
- Alte IONOS-Adressen leiten per 301 weiter: `/index.html` auf `/`, `/bs/` und `/bs/index.html` auf `/bs`, `/impressum.html` auf `/de/impressum`, `/datenschutz.html` auf `/de/datenschutz`. Ein Schrägstrich am Ende wird immer entfernt.
- Sitemap unter `/sitemap.xml`, dazu `robots.txt` und Vorschaubilder je Sprache.
- Nordische Handysprachen landen auf `/en`, dort ist die Region Nordics vorgeschlagen.

---

## 4. Regionen und Einladungslinks

Die Links sind die offiziellen TikTok-Agentureinladungen. Sie stehen zentral in `src/lib/site.ts`.

| Region | Länder im Formular | Einladungslink |
|---|---|---|
| Balkan, BK+ | Bosnien & Herzegowina, Kroatien, Serbien, Montenegro, Albanien, Nordmazedonien, Slowenien, Bulgarien, Griechenland | https://www.tiktok.com/t/ZMSTR6nbx/ |
| DACH, DE+ | Österreich, Deutschland, Schweiz, Liechtenstein | https://www.tiktok.com/t/ZS2Ax6FXh/ |
| UK, UK+ | Großbritannien, Irland, Malta, dazu auf der Seite Gibraltar, Isle of Man, Kanalinseln | https://www.tiktok.com/t/ZMkR6SRf6/ |
| Nordics, SE+ | Schweden, Norwegen, Dänemark, Finnland, Island, Färöer, Grönland | https://www.tiktok.com/t/ZSqS3n8S4/ |

- Luxemburg ist bewusst gestrichen. Es gehört laut TikTok-Marktliste nicht zu DE+.
- Auf der Seite steht „4 Regionen“, keine Länderzahl.

---

## 5. Kontaktformular

**Ablauf**

1. Der Creator füllt das Formular aus. Pflicht sind der TikTok-Name und dazu Telefon oder E-Mail. Außerdem muss die Zustimmung angehakt sein.
2. Die Seite ruft die Datenbankfunktion `emu.f_website_anfrage` auf. Das geht per POST an `/rest/v1/rpc/f_website_anfrage` mit dem Kopf `Content-Profile: emu` und dem öffentlichen Publishable Key aus `src/lib/site.ts`.
3. Die Funktion legt einen Lead in `emu.leads` an, mit Region, Sprache und Land.
4. Sie legt eine Aufgabe in `emu.aufgaben` für Nadira an, Priorität a, fällig am selben Tag.
5. Der Creator sieht eine Danke-Meldung mit dem Einladungslink seiner Region.

**Schutz**

- Ein verstecktes Feld `website` fängt Spam-Bots ab.
- Es gelten höchstens 30 Anfragen in 10 Minuten.
- Dieselbe Anfrage binnen 24 Stunden wird nicht doppelt angelegt.
- Längengrenzen: TikTok 100, Telefon 50, E-Mail 254, Nachricht 1000 Zeichen.
- Die Funktion läuft als Security Definer. Der anonyme Zugang der Website darf sie ausführen, direkt in die Tabellen schreiben kann er nicht.
- Das Land wird immer mit dem deutschen Namen gespeichert, auch auf der englischen und bosnischen Seite.

**Testanfragen**

- Echte Formulartests nur mit Edins OK.
- Danach den Lead auf `quelle = 'test'` und `status = 'abgelehnt'` setzen und die Aufgabe abbrechen.
- `emu.aufgaben.status` ist eine berechnete Spalte. Abbrechen geht nur über `abgebrochen_am`, `abgebrochen_von` und `abbruch_grund`.
- Die Ampel zählt Leads mit `quelle = 'test'` nicht mit.
- Stand 30.10.2026: In `emu.leads` liegen nur zwei Testleads, beide abgelehnt. Der erste kam aus Lovables Verbindungstest, der zweite aus dem echten Formulartest.

---

## 6. WhatsApp-Support und Superchat

- Alle WhatsApp-Knöpfe führen zu **wa.me/15558584796**, dem offiziellen Kanal des Superchat-Agenten.
- Auf der Website ist kein Superchat-Skript mehr eingebunden, nur noch die wa.me-Links.
- Der Agent „EMU Live Support“ lernt aus der Wissensquelle „emu-live-agentur.at“. Aktiv sind die 11 neuen Seiten, darunter die drei Startseiten, die drei Impressen und die drei Datenschutzseiten.
- Die zwei alten Zeilen vom 05.03. und 20.08. sind ausgeschaltet, nicht gelöscht.
- Nach jeder Textänderung holt Superchat die neue Fassung beim nächsten Abgleich. Bei großen Änderungen den Abgleich in Superchat von Hand anstoßen.

**Wichtig:** Jeder Satz auf der Website ist Futter für den Agenten. Steht dort etwas Falsches, erzählt der Agent es weiter. Deshalb gilt für die Website derselbe Wahrheitsmaßstab wie für die Agenten-Texte.

---

## 7. Domain und DNS bei IONOS

| Eintrag | Wert | Zweck |
|---|---|---|
| A `@` | 185.158.133.1 | Hauptdomain zu Lovable |
| A `www` | 185.158.133.1 | www zu Lovable |
| TXT `_lovable` | von Lovable vorgegeben | Domain-Nachweis |
| TXT `_lovable.www` | von Lovable vorgegeben | Domain-Nachweis für www |
| MX | mx00.ionos.de, mx01.ionos.de | E-Mail es@, **nie ändern** |

- SPF, DMARC, DKIM und autodiscover nie anfassen.
- Es gibt keinen AAAA-Eintrag.
- Das SSL-Zertifikat stellt Lovable selbst aus.
- Vertrag 112928704 bleibt wegen Domain und Postfach aktiv. Nicht kündigen.

---

## 8. Datenschutz und Cookies

**Datenschutzerklärung**, je Sprache 8 Abschnitte, Stand 30. Oktober 2026:

1. Verantwortlicher
2. Kontaktformular, über Supabase in Frankfurt, mit Standardvertragsklauseln für USA und Singapur
3. Kontakt per E-Mail, Telefon oder WhatsApp, über IONOS und Superchat
4. Hosting und Auslieferung, über Lovable und Cloudflare
5. Cookies und lokale Speicherung
6. Externe Links zu TikTok und WhatsApp
7. Weitergabe von Daten
8. Deine Rechte

**Was die Seite wirklich speichert**, live geprüft am 30.10.2026:

| Name | Art | Von | Dauer |
|---|---|---|---|
| `__dpl` | Cookie | Lovable, Auslieferung | bis 7 Tage |
| `__cf_bm` | Cookie | Cloudflare, Bot-Schutz | 30 Minuten |
| Sprachwahl | localStorage | Website | nur nach Klick auf den Sprachumschalter |
| `tsr-scroll-restoration-v1_3` | sessionStorage | Website | bis der Tab zu ist |

- Beide Cookies sind technisch notwendig. Deshalb gibt es kein Cookie-Banner.
- **Visitor analytics in Lovable muss AUS bleiben.** Du findest die Einstellung unter Project settings → General → Publishing. Ist sie an, setzt Lovable ein Statistik-Cookie `session-id` und lädt Zählskripte. Dann stimmt die Datenschutzerklärung nicht mehr und ein Banner wäre nötig.
- Das Lovable-Abzeichen ist ausgeblendet.

---

## 9. Auftragsverarbeitung nach Art. 28 DSGVO

| Anbieter | Stand | Grundlage |
|---|---|---|
| IONOS | erledigt | Seit 19.07.2022 Teil der AGB |
| Superchat | erledigt | AGB Ziffer 15.1, gilt mit Vertragsabschluss |
| Supabase | erledigt | Der DPA ist laut Supabase Teil der Terms of Service. Eine unterschriebene Kopie gibt es optional im Dashboard. |
| Lovable | **offen** | Den DPA nennt Lovable nur für Business und Enterprise. Edins Workspace läuft auf Pro. |

- Lösung für Lovable: Mail an **privacy@lovable.dev** mit der Bitte, den DPA vom 17.11.2025 für den Pro-Workspace zu bestätigen. Der Entwurf liegt im Chat vom 30.10.2026. Versenden muss Edin.
- Kein Planwechsel deswegen. Business kostet ebenfalls 100 € im Monat, gibt aber nur 200 statt 400 Credits.
- Das Risiko ist klein. Lovable sieht nur Verbindungsdaten wie IP-Adressen, die Formulardaten liegen in Supabase.

---

## 10. Code-Aufbau im Lovable-Projekt

Technik: TanStack Start mit Server-Rendering, React, Tailwind, Tests mit Vitest.

| Datei | Inhalt |
|---|---|
| `src/lib/site.ts` | **Zentrale Fakten.** Adresse, Telefon, E-Mail, WhatsApp, TikTok-Profil, Einladungslinks, Länderliste, Team, Testimonials, Formular-Adresse. Fakten nur hier ändern. |
| `src/lib/contact.ts` | Formularprüfung, Längengrenzen, Aufruf der Datenbankfunktion |
| `src/i18n/de.ts`, `en.ts`, `bs.ts` | Alle Texte je Sprache, auch Impressum und Datenschutz unter `legal` |
| `src/components/site/LegalPage.tsx` | Darstellung der Rechtsseiten. Verschachtelte Listen sind Zeilen in einem Absatz, E-Mail und Telefon werden automatisch zu Links. |
| `src/components/site/HomePage.tsx` | Startseite |
| `src/components/site/ContactForm.tsx` | Formular |
| `src/components/site/TeamSection.tsx` | Team mit Edin, Naida und Nadira, Fotos in `public/team/` |
| `src/components/site/Testimonials.tsx` | Creator-Stimmen. Der Bereich bleibt unsichtbar, solange die Liste leer ist. |
| `src/routes/` | Eine Datei je Seite |
| `src/lib/redirects.ts` | Weiterleitungen der alten Adressen |
| `src/test/site-rules.test.ts` | 20 Regeltests: Kontaktdaten, Sprachen, Weiterleitungen, Links, keine Flaggen-Emojis |

Die Team-Fotos `edin.jpg`, `naida.jpg` und `nadira.jpg` liegen in `public/team/`.

---

## 11. Arbeitsregeln

1. **Edin veröffentlicht.** Änderungen laufen als Lovable-Nachricht, danach Publish → Update durch Edin.
2. **Credits sparen.** Mehrere Änderungen in einer Nachricht bündeln.
3. **Nur wahre Texte.** Keine erfundenen Zahlen, Versprechen oder Leistungen, wegen des Superchat-Agenten.
4. **Deutsch ist verbindlich.** Die englischen und bosnischen Rechtsseiten zeigen einen Hinweis darauf.
5. **Creator-Zitate nur mit Einverständnis.** Ohne Einverständnis bleibt `TESTIMONIALS` leer.
6. **Visitor analytics bleibt aus.**
7. **Bei IONOS nur A und TXT anfassen.** MX, SPF, DMARC, DKIM und autodiscover bleiben, wie sie sind.
8. **Formulartests nur mit OK.** Danach als Test markieren, siehe Abschnitt 5.
9. **Keine Datenbank-Migration ohne Edins Entscheidung.** In Lovable die Einstellung „Execute backward incompatible database migrations“ nicht ändern.

---

## 12. So läuft eine Änderung

1. Änderung als Lovable-Nachricht beauftragen. Bei Fakten zuerst `src/lib/site.ts`, bei Texten alle drei Sprachdateien.
2. Prüfen, dass Lovable meldet: alle 20 Tests bestanden.
3. Edin klickt Publish → Update.
4. Live prüfen, zum Beispiel mit `curl -sL https://emu-live-agentur.at/de`. Dabei auf Statuscode, Text und Cookies achten.
5. Bei Textänderungen: Superchat-Abgleich abwarten oder von Hand anstoßen.
6. Bei Änderungen an Cookies, Anbietern oder Formular: Datenschutzerklärung in allen drei Sprachen nachziehen.

---

## 13. Offene Punkte

| Punkt | Wer |
|---|---|
| Mail an Lovable wegen DPA senden und die Antwort ablegen | Edin |
| Datenschutz und Impressum optional juristisch gegenlesen lassen | Edin |
| Alex ist nicht im Team-Bereich, bewusst so entschieden | bei Bedarf Edin |
| Creator-Zitate sammeln, nur mit schriftlichem Einverständnis | Edin, Team |
| Rollenbezeichnungen im Team bestätigen | Edin |

---

## 14. Chronik 30.10.2026

| Zeit | Schritt |
|---|---|
| 08:05 | Edin importiert die alte Homepage in Lovable. Der Import enthält nur die deutsche Startseite. |
| vormittags | Neubau beauftragt: drei Sprachen, Rechtsseiten, Formular über Datenbankfunktion, Team, SEO. Commit `cefd7f0`. |
| vormittags | Vierte Region Nordics, UK+ ergänzt, Luxemburg gestrichen. Commit `9a6d40e`. |
| ~09:15 | Erste Veröffentlichung auf emu-live-agency.lovable.app |
| vormittags | Flaggen als Grafik statt Emoji. Commit `aafe750`. |
| ~10:05 | Domain fertig: Hauptdomain und www zeigen auf Lovable, SSL gültig, E-Mail unverändert. |
| 14:13 | Superchat-Wissensquelle mit den neuen Seiten befüllt |
| ~14:17 | Echter Formulartest: Lead und Aufgabe kamen an, danach als Test markiert |
| nachmittags | Datenschutz an die Wirklichkeit angepasst. Commit `10f58ab`. |
| nachmittags | Visitor analytics aus, Datenschutz gekürzt auf 8 Abschnitte. Commit `accdd79`. |
| ~14:45 | Live geprüft: alle drei Datenschutzseiten korrekt, nur zwei notwendige Cookies |
| danach | Alte Superchat-Zeilen ausgeschaltet. Auftragsverarbeitung geprüft, nur Lovable offen. |
