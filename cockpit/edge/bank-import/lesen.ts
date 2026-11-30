// EMU Cockpit · Bank-Import: liest Umsatzlisten von BTV und bank99.
// Gibt nur Zahlungseingänge zurück. Ausgänge verlassen diese Datei nie.
// Erkannt und vorbelegt werden TikTok-Auszahlungen, Rechnungsnummern und Zahlungen von Kunden.

export type Kunde = { id: number | string; name: string | null };
export type Konto = { id: number | string; bezeichnung: string | null; bank: string | null; iban: string | null; aktiv: boolean | null };

export type Eingang = {
  schluessel: string;
  buchungsdatum: string;
  valutadatum: string | null;
  betrag: number;
  waehrung: string;
  partner: string | null;
  partner_iban: string | null;
  partner_bic: string | null;
  verwendungszweck: string | null;
  buchungstext: string | null;
  referenz: string | null;
  original_betrag: number | null;
  original_waehrung: string | null;
  kurs: number | null;
  kurswert_eur: number | null;
  spesen_eur: number | null;
  relevant: boolean;
  grund: string;
};

export type Ergebnis = {
  format: 'btv' | 'bank99';
  eigenes_konto: string | null;
  konto_id: number | string | null;
  konto: string | null;
  zeilen_gesamt: number;
  von: string | null;
  bis: string | null;
  eingaenge: Eingang[];
};

const RECHNUNG = /\b(EMU|AN|AA|ST|GS)-\d{4}-\d{3}\b/i;
const TIKTOK = /PIPO|TIKTOK/i;
// Zahl im Text mit Tausenderpunkt und Dezimalkomma, ohne folgendes Satzzeichen
const ZAHL = '(\\d{1,3}(?:\\.\\d{3})+(?:,\\d+)?|\\d+(?:,\\d+)?)';

// Semikolon-CSV mit Anführungszeichen; Felder dürfen Semikolon und Zeilenumbruch enthalten.
export function csvLesen(text: string): string[][] {
  const zeilen: string[][] = [];
  let feld = '';
  let zeile: string[] = [];
  let inZitat = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (inZitat) {
      if (c === '"') {
        if (text[i + 1] === '"') {
          feld += '"';
          i++;
        } else inZitat = false;
      } else feld += c;
      continue;
    }
    if (c === '"' && feld === '') inZitat = true;
    else if (c === ';') {
      zeile.push(feld);
      feld = '';
    } else if (c === '\n' || c === '\r') {
      if (c === '\r' && text[i + 1] === '\n') i++;
      zeile.push(feld);
      feld = '';
      if (zeile.some((f) => f !== '')) zeilen.push(zeile);
      zeile = [];
    } else feld += c;
  }
  zeile.push(feld);
  if (zeile.some((f) => f !== '')) zeilen.push(zeile);
  return zeilen;
}

export function zahl(s: string | null | undefined): number | null {
  const t = (s ?? '').trim().replace(/\s/g, '');
  if (t === '') return null;
  const n = Number(t.replace(/\./g, '').replace(',', '.'));
  return Number.isFinite(n) ? n : null;
}

export function datum(s: string | null | undefined): string | null {
  const m = /^(\d{2})\.(\d{2})\.(\d{4})$/.exec((s ?? '').trim());
  return m ? `${m[3]}-${m[2]}-${m[1]}` : null;
}

const leer = (s: string | null | undefined) => {
  const t = (s ?? '').replace(/\s+/g, ' ').trim();
  return t === '' ? null : t;
};

async function kurzHash(s: string): Promise<string> {
  const h = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return [...new Uint8Array(h)].slice(0, 8).map((b) => b.toString(16).padStart(2, '0')).join('');
}

const BOM = String.fromCharCode(0xfeff);
const ohneBom = (s: string) => (s.startsWith(BOM) ? s.slice(1) : s);

function entschluesseln(bytes: Uint8Array): { text: string; format: 'btv' | 'bank99' } {
  const utf8 = ohneBom(new TextDecoder('utf-8').decode(bytes));
  if (utf8.startsWith('Buchungsdatum;Valutadatum;Betrag')) return { text: utf8, format: 'btv' };
  const latin = ohneBom(new TextDecoder('windows-1252').decode(bytes));
  if (latin.startsWith('IBAN;Auszugsnummer;Buchungsdatum')) return { text: latin, format: 'bank99' };
  if (utf8.startsWith('IBAN;Auszugsnummer;Buchungsdatum')) return { text: utf8, format: 'bank99' };
  throw new Error('Unbekanntes Format. Erwartet wird die Umsatzliste von BTV oder bank99 als CSV.');
}

function normName(s: string) {
  return s.toLowerCase().replace(/[.,]/g, ' ').replace(/\s+/g, ' ').trim();
}

function erkennen(e: Omit<Eingang, 'relevant' | 'grund'>, kunden: Kunde[]): { relevant: boolean; grund: string } {
  const alles = [e.partner, e.verwendungszweck, e.buchungstext, e.referenz].filter(Boolean).join(' ');
  if (TIKTOK.test(alles)) return { relevant: true, grund: 'TikTok-Auszahlung' };
  const nr = RECHNUNG.exec(alles);
  if (nr) return { relevant: true, grund: `Rechnung ${nr[0].toUpperCase()}` };
  const p = normName(e.partner ?? '');
  if (p.length >= 3) {
    const k = kunden.find((x) => {
      const n = normName(x.name ?? '');
      return n.length >= 3 && (p.includes(n) || n.includes(p));
    });
    if (k) return { relevant: true, grund: `Kunde ${k.name}` };
  }
  return { relevant: false, grund: '' };
}

function spalten(kopf: string[]) {
  const idx = new Map(kopf.map((k, i) => [k.trim().toLowerCase(), i]));
  return (zeile: string[], name: string) => {
    const i = idx.get(name.toLowerCase());
    return i === undefined ? '' : (zeile[i] ?? '');
  };
}

function kontoFinden(eigenes: string | null, konten: Konto[]) {
  if (!eigenes) return null;
  const e = eigenes.replace(/\s/g, '').toUpperCase();
  return konten.find((k) => {
    const iban = (k.iban ?? '').replace(/\s/g, '').toUpperCase();
    return k.aktiv !== false && iban !== '' && (iban === e || (e.length >= 6 && iban.includes(e)));
  }) ?? null;
}

export async function lesen(bytes: Uint8Array, kunden: Kunde[] = [], konten: Konto[] = []): Promise<Ergebnis> {
  const { text, format } = entschluesseln(bytes);
  const [kopf, ...daten] = csvLesen(text);
  if (!kopf) throw new Error('Die Datei ist leer.');
  const f = spalten(kopf);
  const eingaenge: Eingang[] = [];
  const zaehler = new Map<string, number>();
  const eigene = new Map<string, number>();
  let von: string | null = null;
  let bis: string | null = null;

  for (const z of daten) {
    const bd = datum(f(z, 'Buchungsdatum'));
    if (!bd) continue;
    if (!von || bd < von) von = bd;
    if (!bis || bd > bis) bis = bd;
    const betrag = zahl(f(z, 'Betrag'));
    if (betrag === null || betrag <= 0) continue;

    let roh: Omit<Eingang, 'relevant' | 'grund'>;
    if (format === 'bank99') {
      const eigenesKonto = leer(f(z, 'IBAN'));
      if (eigenesKonto) eigene.set(eigenesKonto, (eigene.get(eigenesKonto) ?? 0) + 1);
      const waehrung = leer(f(z, 'Waehrung')) ?? 'EUR';
      const origW = leer(f(z, 'Original Währung'));
      const umsatztext = leer(f(z, 'Umsatztext'));
      const kurs = zahl(new RegExp(`Kurs\\s*:\\s*${ZAHL}`, 'i').exec(umsatztext ?? '')?.[1]);
      const fremd = origW !== null && origW !== waehrung;
      const zeit = leer(f(z, 'Umsatzzeit'));
      const basis = zeit ? `b99|${eigenesKonto}|${zeit}|${betrag}` : `b99|${eigenesKonto}|${bd}|${betrag}|${await kurzHash(umsatztext ?? '')}`;
      roh = {
        schluessel: basis,
        buchungsdatum: bd,
        valutadatum: datum(f(z, 'Valutadatum')),
        betrag,
        waehrung,
        partner: leer(f(z, 'Name des Partners')) ?? leer(f(z, 'Name des ultimate Auftraggebers')),
        partner_iban: leer(f(z, 'Kontoverbindung des Partners')),
        partner_bic: leer(f(z, 'Partner BIC')),
        verwendungszweck: leer(f(z, 'Verwendungszweck')) ?? umsatztext,
        buchungstext: leer(f(z, 'Buchungstext')),
        referenz: leer(f(z, 'Zahlungsreferenz')) ?? leer(f(z, 'Auftraggeberreferenz')) ?? leer(f(z, 'Eigene Referenz')),
        original_betrag: fremd ? zahl(f(z, 'Original Auftragsbetrag')) : null,
        original_waehrung: fremd ? origW : null,
        kurs: fremd ? kurs : null,
        kurswert_eur: betrag,
        spesen_eur: 0,
      };
    } else {
      const textFeld = leer(f(z, 'Text')) ?? '';
      const zweck = leer(f(z, 'Verwendungszweck'));
      const eigenesKonto = leer(f(z, 'Empfänger IBAN/Kto.Nr.'));
      if (eigenesKonto) eigene.set(eigenesKonto, (eigene.get(eigenesKonto) ?? 0) + 1);
      const orig = new RegExp(`ORIGINALBETRAG:\\s*([A-Z]{3})\\s*${ZAHL}`, 'i').exec(textFeld);
      const kurs = zahl(new RegExp(`KURS:\\s*1\\s*EUR\\s*=\\s*[A-Z]{3}\\s*${ZAHL}`, 'i').exec(textFeld)?.[1]);
      const kurswert = zahl(new RegExp(`KURSWERT\\s+EUR\\s*${ZAHL}`, 'i').exec(textFeld)?.[1]);
      const geb = /GEBUEHREN:(.*)$/i.exec(textFeld)?.[1] ?? '';
      const spesen = [...geb.matchAll(new RegExp(`EUR\\s*${ZAHL}`, 'gi'))].reduce((s, m) => s + (zahl(m[1]) ?? 0), 0);
      const auftraggeber = leer(f(z, 'Auftraggebername')) ?? leer(/(?:^|,\s*)1\/([^,]+)/.exec(textFeld)?.[1]);
      const basis = `btv|${bd}|${f(z, 'Valutadatum')}|${betrag}|${await kurzHash(textFeld + '|' + (zweck ?? ''))}`;
      const n = (zaehler.get(basis) ?? 0) + 1;
      zaehler.set(basis, n);
      roh = {
        schluessel: `${basis}#${n}`,
        buchungsdatum: bd,
        valutadatum: datum(f(z, 'Valutadatum')),
        betrag,
        waehrung: leer(f(z, 'Währung')) ?? 'EUR',
        partner: auftraggeber,
        partner_iban: leer(f(z, 'Auftraggeber IBAN/Kto.Nr.')),
        partner_bic: leer(f(z, 'Auftraggeber BIC/BLZ')),
        verwendungszweck: zweck ?? textFeld,
        buchungstext: textFeld || null,
        referenz: leer(/\/ROC\/([A-Z0-9]+)/i.exec(textFeld)?.[1]),
        original_betrag: orig ? zahl(orig[2]) : null,
        original_waehrung: orig ? orig[1].toUpperCase() : null,
        kurs: orig ? kurs : null,
        kurswert_eur: kurswert ?? betrag,
        spesen_eur: Math.round(spesen * 100) / 100,
      };
    }
    eingaenge.push({ ...roh, ...erkennen(roh, kunden) });
  }

  const eigenes = [...eigene.entries()].sort((a, b) => b[1] - a[1])[0]?.[0] ?? null;
  const konto = kontoFinden(eigenes, konten);
  return {
    format,
    eigenes_konto: eigenes,
    konto_id: konto?.id ?? null,
    konto: konto ? (konto.bezeichnung ?? konto.bank) : null,
    zeilen_gesamt: daten.length,
    von,
    bis,
    eingaenge,
  };
}
