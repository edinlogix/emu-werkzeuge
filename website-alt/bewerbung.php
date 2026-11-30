<?php
// ===== EMU Live Agentur – Onboarding-Formular-Handler =====
// Nimmt die Bewerbung per POST entgegen, sendet sie per E-Mail an die
// Agentur und sichert sie zusätzlich in /bewerbungen.csv (eine Ebene
// über /public, daher nicht öffentlich abrufbar).

header('Content-Type: application/json; charset=utf-8');

$EMPFAENGER = 'edin.salkic_emu@outlook.com'; // EMU-Hauptpostfach (aktiv genutzt)
$KOPIE_AN   = 'es@emu-live-agentur.at'; // Domain-Adresse (Kopie, bis Postfach sauber eingerichtet ist)
$ABSENDER   = 'es@emu-live-agentur.at'; // muss eine echte Domain-Adresse sein (Zustellbarkeit)

// Nur POST erlauben
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['ok' => false, 'fehler' => 'Methode nicht erlaubt']);
    exit;
}

// Honeypot: Bots füllen das unsichtbare Feld aus -> still verwerfen
if (!empty($_POST['website'])) {
    echo json_encode(['ok' => true]);
    exit;
}

// Eingaben einsammeln und säubern
function feld($name, $max = 200) {
    $wert = isset($_POST[$name]) ? trim((string)$_POST[$name]) : '';
    $wert = strip_tags($wert);
    // Header-Injection verhindern
    $wert = str_replace(["\r", "\n"], ' ', $wert);
    return mb_substr($wert, 0, $max);
}

$name      = feld('name');
$email     = feld('email');
$telefon   = feld('telefon');
$land      = feld('land');
$tiktok    = feld('tiktok');
$follower  = feld('follower');
$erfahrung = feld('erfahrung');
$zeit      = feld('zeit');
$ziele     = isset($_POST['ziele']) ? mb_substr(strip_tags(trim((string)$_POST['ziele'])), 0, 2000) : '';

// Pflichtfelder prüfen
if ($name === '' || $email === '' || $land === '' || $tiktok === '' || $erfahrung === '' || $zeit === '') {
    http_response_code(422);
    echo json_encode(['ok' => false, 'fehler' => 'Pflichtfelder fehlen']);
    exit;
}
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
    http_response_code(422);
    echo json_encode(['ok' => false, 'fehler' => 'E-Mail ungültig']);
    exit;
}

// E-Mail zusammenbauen
$betreff = 'Neue Creator-Bewerbung: ' . $name . ' (' . $land . ')';
$inhalt  = "Neue Onboarding-Bewerbung über emu-live-agentur.at\n";
$inhalt .= "Eingegangen: " . date('d.m.Y H:i') . " Uhr\n";
$inhalt .= "------------------------------------------\n\n";
$inhalt .= "Name:            $name\n";
$inhalt .= "E-Mail:          $email\n";
$inhalt .= "Telefon:         " . ($telefon !== '' ? $telefon : '—') . "\n";
$inhalt .= "Land:            $land\n\n";
$inhalt .= "TikTok-Username: $tiktok\n";
$inhalt .= "Follower:        " . ($follower !== '' ? $follower : '—') . "\n";
$inhalt .= "Live-Erfahrung:  $erfahrung\n";
$inhalt .= "Zeit pro Woche:  $zeit\n\n";
$inhalt .= "Ziele:\n" . ($ziele !== '' ? $ziele : '—') . "\n";

$header  = "From: EMU Live Website <$ABSENDER>\r\n";
$header .= "Reply-To: $name <$email>\r\n";
$header .= "MIME-Version: 1.0\r\n";
$header .= "Content-Type: text/plain; charset=UTF-8\r\n";
$header .= "Content-Transfer-Encoding: 8bit\r\n";

$betreffCodiert = '=?UTF-8?B?' . base64_encode($betreff) . '?=';
$gesendet  = @mail($EMPFAENGER, $betreffCodiert, $inhalt, $header);
$gesendet2 = @mail($KOPIE_AN, $betreffCodiert, $inhalt, $header);
$gesendet  = $gesendet || $gesendet2; // Erfolg, wenn mindestens ein Versand klappt

// ===== Region bestimmen =====
$REGIONEN = [
  'Bosnien & Herzegowina'=>'bk','Kroatien'=>'bk','Serbien'=>'bk','Montenegro'=>'bk','Albanien'=>'bk',
  'Nordmazedonien'=>'bk','Slowenien'=>'bk','Bulgarien'=>'bk','Griechenland'=>'bk',
  'Deutschland'=>'de','Österreich'=>'de','Schweiz'=>'de','Liechtenstein'=>'de','Luxemburg'=>'de','Großbritannien'=>'uk'
];
$LINKS = [
  'bk'=>'https://www.tiktok.com/t/ZMSTR6nbx/',
  'de'=>'https://www.tiktok.com/t/ZS2Ax6FXh/',
  'uk'=>'https://www.tiktok.com/t/ZMkR6SRf6/'
];
$region = isset($REGIONEN[$land]) ? $REGIONEN[$land] : null;

// ===== Lead in Supabase-Pipeline ablegen (Fehler hier blockieren nichts) =====
if (function_exists('curl_init')) {
    $lead = json_encode([
        'quelle'=>'website','name'=>$name,'email'=>$email,'telefon'=>$telefon,'land'=>$land,
        'region'=>$region,'tiktok'=>$tiktok,'follower'=>$follower,'erfahrung'=>$erfahrung,
        'zeit'=>$zeit,'ziele'=>$ziele
    ], JSON_UNESCAPED_UNICODE);
    $ch = curl_init('https://jgqzocybgempovnloonj.supabase.co/rest/v1/leads');
    curl_setopt_array($ch, [
        CURLOPT_POST=>true, CURLOPT_POSTFIELDS=>$lead, CURLOPT_RETURNTRANSFER=>true, CURLOPT_TIMEOUT=>6,
        CURLOPT_HTTPHEADER=>[
            'apikey: sb_publishable_tW9qH11YulYhN4OJZnEDXA_OWU3NyOi',
            'Content-Type: application/json',
            'Content-Profile: emu'
        ]
    ]);
    @curl_exec($ch); @curl_close($ch);
}

// ===== Automatische Willkommens-Mail an den Bewerber (Sprache je Region) =====
if ($gesendet && filter_var($email, FILTER_VALIDATE_EMAIL)) {
    $link = $region ? $LINKS[$region] : 'https://emu-live-agentur.at';
    if ($region === 'bk') {
        $wBetreff = 'Dobrodošao/la u EMU Live! 🎉';
        $wText = "Zdravo $name!\n\nHvala na prijavi — tvoja aplikacija je stigla i javljamo ti se u roku od 48 sati.\n\n"
               . "Želiš odmah početi? Pridruži se EMU agenciji direktno preko TikToka:\n$link\n\n"
               . "Imaš pitanja? Naš EMU Live Support ti odgovara 24/7 na WhatsAppu: https://wa.me/15558584796\n\nTvoj EMU Live tim\nemu-live-agentur.at/bs/";
    } elseif ($region === 'uk') {
        $wBetreff = 'Welcome to EMU Live! 🎉';
        $wText = "Hi $name!\n\nThanks for your application — we received it and will get back to you within 48 hours.\n\n"
               . "Want to start right away? Join the EMU agency directly on TikTok:\n$link\n\n"
               . "Questions? Our EMU Live Support answers 24/7 on WhatsApp: https://wa.me/15558584796\n\nYour EMU Live Team\nemu-live-agentur.at";
    } else {
        $wBetreff = 'Willkommen bei EMU Live! 🎉';
        $wText = "Hallo $name!\n\nDanke für deine Bewerbung — sie ist bei uns angekommen und wir melden uns innerhalb von 48 Stunden.\n\n"
               . "Du willst sofort loslegen? Tritt der EMU-Agentur direkt über TikTok bei:\n$link\n\n"
               . "Fragen? Unser EMU Live Support antwortet 24/7 auf WhatsApp: https://wa.me/15558584796\n\nDein EMU-Live-Team\nemu-live-agentur.at";
    }
    $wHeader = "From: EMU Live Agentur <$ABSENDER>\r\nMIME-Version: 1.0\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: 8bit\r\n";
    @mail($email, '=?UTF-8?B?' . base64_encode($wBetreff) . '?=', $wText, $wHeader);
}

// Backup in CSV (außerhalb von /public -> nicht öffentlich abrufbar)
$csvZeile = [date('Y-m-d H:i:s'), $name, $email, $telefon, $land, $tiktok, $follower, $erfahrung, $zeit, str_replace(["\r", "\n"], ' | ', $ziele)];
$csvDatei = __DIR__ . '/../bewerbungen.csv';
$fh = @fopen($csvDatei, 'a');
if ($fh) {
    if (filesize($csvDatei) === 0) {
        @fputcsv($fh, ['Datum', 'Name', 'E-Mail', 'Telefon', 'Land', 'TikTok', 'Follower', 'Erfahrung', 'Zeit/Woche', 'Ziele'], ';');
    }
    @fputcsv($fh, $csvZeile, ';');
    @fclose($fh);
}

if ($gesendet) {
    echo json_encode(['ok' => true]);
} else {
    // Mail fehlgeschlagen, aber CSV-Backup existiert vermutlich
    http_response_code(500);
    echo json_encode(['ok' => false, 'fehler' => 'Versand fehlgeschlagen']);
}
