// EMU Cockpit · Beleg-PDF (RE8, S10) · reines Layout, pdf-lib und fontkit werden übergeben.
// A4: Kopf mit Logo und Absender, Absenderzeile, Empfänger, Titel mit Nummer, Metazeile, Positionen, Summen,
// Steuerhinweis, Zahlungsblock mit Verwendungszweck gleich Nummer, Fußzeile mit allen Firmendaten auf jeder Seite.
// Belegarten: Rechnung, Korrektur, Storno (nie „Gutschrift“, § 11 Abs 7 UStG), Anzahlung, Teil- und Schlussrechnung
// mit abgesetzten Teilentgelten (§ 11 Abs 1 Z 4), Angebot, Auszahlungsabrechnung, Gutschrift; dazu Mahnungen (RE11).

const A4: [number, number] = [595.28, 841.89];
const RAND = 50;
const OBEN = 46;
const UNTEN = 78;
const BREITE = A4[0] - 2 * RAND;

const MONATE: Record<string, string[]> = {
  de: ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'],
  en: ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
};

const TEXTE: Record<string, any> = {
  de: {
    titel: {
      rechnung: 'Rechnung', korrektur: 'Korrekturrechnung', storno: 'Stornorechnung', anzahlung: 'Anzahlungsrechnung',
      teilrechnung: 'Teilrechnung', schlussrechnung: 'Schlussrechnung', angebot: 'Angebot', gutschrift: 'Gutschrift',
      auszahlungsabrechnung: 'Auszahlungsabrechnung',
    },
    entwurf: 'Entwurf', wasserzeichen: 'ENTWURF', datum: 'Rechnungsdatum', datumAngebot: 'Angebotsdatum', datumAllg: 'Datum',
    zeitraum: 'Leistungszeitraum', tag: 'Leistungsdatum', abrZeitraum: 'Abrechnungszeitraum', gueltigBis: 'Gültig bis',
    faellig: 'Fällig', auszahlungBis: 'Auszahlung bis', sofort: 'sofort', kundennr: 'Kundennummer', uidKunde: 'UID Kunde',
    pos: 'Beschreibung', menge: 'Menge', einheit: 'Einheit', preis: 'Einzelpreis', rabatt: 'Rabatt', betrag: 'Betrag',
    netto: 'Nettobetrag', ust: 'Umsatzsteuer', summe: 'Rechnungsbetrag', summeStorno: 'Stornobetrag', summeAngebot: 'Angebotssumme',
    gesamt: 'Gesamtbetrag', auszahlung: 'Auszahlungsbetrag', ustEur: 'Umsatzsteuer in EUR', rest: 'Restbetrag',
    abzug: (nr: string, d: string, n: string, s: string) => `abzüglich ${nr}${d && d !== '–' ? ' vom ' + d : ''} (netto ${n}, USt ${s})`,
    kurs: (w: string, k: string, m: string) => `Umrechnung der Umsatzsteuer nach § 20 Abs 6 UStG: 1 ${w} = ${k} EUR${m ? ', ' + m : ''}.`,
    zahlbarSofort: 'Zahlbar sofort ohne Abzug auf folgendes Konto:',
    zahlbarBis: (d: string) => `Zahlbar bis ${d} ohne Abzug auf folgendes Konto:`,
    kontoinhaber: 'Kontoinhaber', zweck: 'Verwendungszweck', inhaber: 'Inhaber', seite: (a: number, n: number) => `Seite ${a} von ${n}`,
    keinKonto: 'Bankverbindung fehlt.',
    m: {
      rechnung: 'Rechnung', rechnungsdatum: 'Rechnungsdatum', faelligSeit: 'Fällig seit', bezahlt: 'Bezahlt', offen: 'Offen',
      zinsen: (p: string) => `Verzugszinsen (${p} % p. a., § 456 UGB)`, pauschale: 'Pauschale für Betreibungskosten (§ 458 UGB)', zuZahlen: 'Zu zahlen',
      einleitung: (nr: string, d: string) => `laut unserer Buchhaltung ist die Rechnung ${nr} vom ${d} noch nicht vollständig bezahlt.`,
      bitte: (d: string) => `Bitte überweisen Sie den offenen Betrag bis ${d} auf folgendes Konto:`,
      schluss: 'Falls Sie bereits bezahlt haben, betrachten Sie dieses Schreiben bitte als gegenstandslos.',
      anrede: 'Sehr geehrte Damen und Herren,',
    },
  },
  en: {
    titel: {
      rechnung: 'Invoice', korrektur: 'Corrected invoice', storno: 'Cancellation invoice', anzahlung: 'Advance payment invoice',
      teilrechnung: 'Partial invoice', schlussrechnung: 'Final invoice', angebot: 'Quotation', gutschrift: 'Self-billed invoice',
      auszahlungsabrechnung: 'Payout statement',
    },
    entwurf: 'Draft', wasserzeichen: 'DRAFT', datum: 'Invoice date', datumAngebot: 'Quotation date', datumAllg: 'Date',
    zeitraum: 'Service period', tag: 'Date of service', abrZeitraum: 'Period', gueltigBis: 'Valid until',
    faellig: 'Due', auszahlungBis: 'Payout by', sofort: 'immediately', kundennr: 'Customer no.', uidKunde: 'Customer VAT ID',
    pos: 'Description', menge: 'Qty', einheit: 'Unit', preis: 'Unit price', rabatt: 'Discount', betrag: 'Amount',
    netto: 'Net amount', ust: 'VAT', summe: 'Total', summeStorno: 'Cancelled amount', summeAngebot: 'Quotation total',
    gesamt: 'Total amount', auszahlung: 'Payout amount', ustEur: 'VAT in EUR', rest: 'Amount due',
    abzug: (nr: string, d: string, n: string, s: string) => `less ${nr}${d && d !== '–' ? ' of ' + d : ''} (net ${n}, VAT ${s})`,
    kurs: (w: string, k: string, m: string) => `VAT conversion: 1 ${w} = ${k} EUR${m ? ', ' + m : ''}.`,
    zahlbarSofort: 'Payable immediately without deduction to the following account:',
    zahlbarBis: (d: string) => `Payable by ${d} without deduction to the following account:`,
    kontoinhaber: 'Account holder', zweck: 'Payment reference', inhaber: 'Owner', seite: (a: number, n: number) => `Page ${a} of ${n}`,
    keinKonto: 'Bank details missing.',
    m: {
      rechnung: 'Invoice', rechnungsdatum: 'Invoice date', faelligSeit: 'Due since', bezahlt: 'Paid', offen: 'Open',
      zinsen: (p: string) => `Default interest (${p}% p. a.)`, pauschale: 'Flat-rate recovery costs', zuZahlen: 'Amount due',
      einleitung: (nr: string, d: string) => `according to our records, invoice ${nr} of ${d} has not yet been paid in full.`,
      bitte: (d: string) => `Please transfer the open amount by ${d} to the following account:`,
      schluss: 'If you have already paid, please disregard this letter.',
      anrede: 'Dear Sir or Madam,',
    },
  },
};

const LAENDER: Record<string, [string, string]> = {
  AT: ['Österreich', 'Austria'], DE: ['Deutschland', 'Germany'], GB: ['Vereinigtes Königreich', 'United Kingdom'],
  CH: ['Schweiz', 'Switzerland'], LI: ['Liechtenstein', 'Liechtenstein'], IT: ['Italien', 'Italy'], SI: ['Slowenien', 'Slovenia'],
  HR: ['Kroatien', 'Croatia'], BA: ['Bosnien und Herzegowina', 'Bosnia and Herzegovina'], RS: ['Serbien', 'Serbia'],
  ME: ['Montenegro', 'Montenegro'], MK: ['Nordmazedonien', 'North Macedonia'], HU: ['Ungarn', 'Hungary'], SE: ['Schweden', 'Sweden'],
  US: ['Vereinigte Staaten', 'United States'], IE: ['Irland', 'Ireland'], NL: ['Niederlande', 'Netherlands'], FR: ['Frankreich', 'France'],
};

function land(code: string | null | undefined, sprache: string): string {
  const c = String(code ?? '').toUpperCase();
  if (!c) return '';
  if (c.length !== 2) return String(code);
  try {
    const n = new (Intl as any).DisplayNames([sprache === 'en' ? 'en-GB' : 'de-AT'], { type: 'region' }).of(c);
    if (n && n !== c) return n;
  } catch (_) { /* Rückfall unten */ }
  return LAENDER[c]?.[sprache === 'en' ? 1 : 0] ?? c;
}

function zahl(v: number, min: number, max: number, sprache: string): string {
  return new Intl.NumberFormat(sprache === 'en' ? 'en-GB' : 'de-DE', { minimumFractionDigits: min, maximumFractionDigits: max }).format(v);
}

function geld(v: any, waehrung: string, sprache: string, min = 2, max = 2): string {
  const n = Number(v ?? 0);
  const z = zahl(Math.abs(n), min, max, sprache);
  const s = waehrung === 'USD' ? '$' : waehrung === 'EUR' ? '€' : waehrung + ' ';
  const minus = n < 0 ? '-' : '';
  return sprache === 'en' ? `${minus}${s}${z}` : `${s} ${minus}${z}`;
}

function datum(iso: string | null | undefined, sprache: string): string {
  if (!iso) return '–';
  const [y, m, d] = String(iso).slice(0, 10).split('-');
  return sprache === 'en' ? `${d}/${m}/${y}` : `${d}.${m}.${y}`;
}

function monat(iso: string, sprache: string): string {
  const [y, m] = iso.slice(0, 10).split('-');
  return `${MONATE[sprache === 'en' ? 'en' : 'de'][Number(m) - 1]} ${y}`;
}

function zeitraum(von: string | null, bis: string | null, sprache: string): { label: 'tag' | 'zeitraum'; text: string } | null {
  const v = (von ?? bis ?? '').slice(0, 10);
  const b = (bis ?? von ?? '').slice(0, 10);
  if (!v) return null;
  if (v === b) return { label: 'tag', text: datum(v, sprache) };
  const dv = new Date(v + 'T00:00:00Z');
  const db = new Date(b + 'T00:00:00Z');
  const monatsende = new Date(Date.UTC(db.getUTCFullYear(), db.getUTCMonth() + 1, 0)).getUTCDate() === db.getUTCDate();
  if (dv.getUTCDate() === 1 && monatsende) {
    return { label: 'zeitraum', text: v.slice(0, 7) === b.slice(0, 7) ? monat(v, sprache) : `${monat(v, sprache)} – ${monat(b, sprache)}` };
  }
  return { label: 'zeitraum', text: `${datum(v, sprache)} – ${datum(b, sprache)}` };
}

function iban(s: string | null | undefined): string {
  return String(s ?? '').replace(/\s+/g, '').replace(/(.{4})/g, '$1 ').trim();
}

function farbe(lib: any, hex: string) {
  const n = parseInt(hex.replace('#', ''), 16);
  return lib.rgb(((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255);
}

// Zeilenumbruch nach Wörtern, überlange Wörter hart getrennt, Zeilenumbrüche im Text bleiben erhalten
function umbrechen(text: string, font: any, groesse: number, breite: number): string[] {
  const zeilen: string[] = [];
  for (const absatz of String(text ?? '').split(/\r?\n/)) {
    const woerter = absatz.split(/\s+/).filter(Boolean);
    if (woerter.length === 0) {
      zeilen.push('');
      continue;
    }
    let z = '';
    for (const wort of woerter) {
      const probe = z ? z + ' ' + wort : wort;
      if (font.widthOfTextAtSize(probe, groesse) <= breite) {
        z = probe;
        continue;
      }
      if (z) zeilen.push(z);
      let rest = wort;
      while (font.widthOfTextAtSize(rest, groesse) > breite && rest.length > 1) {
        let n = rest.length - 1;
        while (n > 1 && font.widthOfTextAtSize(rest.slice(0, n), groesse) > breite) n--;
        zeilen.push(rest.slice(0, n));
        rest = rest.slice(n);
      }
      z = rest;
    }
    zeilen.push(z);
  }
  return zeilen;
}

// daten: siehe index.ts (Beleg mit eingefrorenen Abzügen, Positionen, Steuerregel, Abzüge, Mahnung)
// mittel: { schriften: { normal, fett, kursiv }: Uint8Array, logo?: Uint8Array }
export async function belegPdf(lib: any, fontkit: any, daten: any, mittel: any): Promise<{ bytes: Uint8Array; warnungen: string[] }> {
  const warnungen: string[] = [];
  const sp = daten.sprache === 'en' ? 'en' : 'de';
  const t = TEXTE[sp];
  const w = daten.waehrung ?? 'EUR';
  const a = daten.aussteller ?? {};
  const e = daten.empfaenger ?? {};
  const bank = a.bank ?? null;
  const art = daten.mahnung ? 'mahnung' : (daten.art ?? 'rechnung');
  const storno = art === 'storno';
  const angebot = art === 'angebot';
  const abrechnung = art === 'auszahlungsabrechnung' || art === 'gutschrift';

  const doc = await lib.PDFDocument.create();
  doc.registerFontkit(fontkit);
  const normal = await doc.embedFont(mittel.schriften.normal, { subset: true });
  const fett = await doc.embedFont(mittel.schriften.fett, { subset: true });
  const kursiv = await doc.embedFont(mittel.schriften.kursiv, { subset: true });
  let logo: any = null;
  if (mittel.logo) {
    try {
      logo = await doc.embedPng(mittel.logo);
    } catch (_) {
      warnungen.push('Logo konnte nicht eingebettet werden, PDF ohne Logo.');
    }
  } else {
    warnungen.push('Logo fehlt, PDF ohne Logo.');
  }

  const SCHWARZ = farbe(lib, '#111111');
  const TEXT = farbe(lib, '#1a1a1a');
  const GRAU = farbe(lib, '#444444');
  const HELL = farbe(lib, '#888888');
  const LINIE = farbe(lib, '#dddddd');
  const KOPF_BG = farbe(lib, '#f0f1f6');
  const KOPF_LINIE = farbe(lib, '#d5d7e2');
  const ZEILE_LINIE = farbe(lib, '#e7e8ef');

  const seiten: any[] = [];
  let seite: any;
  let y = 0;

  const schreib = (s: string, x: number, yy: number, o: any = {}) => {
    const f = o.font ?? normal;
    const g = o.groesse ?? 9.5;
    const breite = f.widthOfTextAtSize(s, g);
    const xx = o.ausrichtung === 'rechts' ? x - breite : o.ausrichtung === 'mitte' ? x - breite / 2 : x;
    seite.drawText(s, { x: xx, y: yy, size: g, font: f, color: o.farbe ?? TEXT });
    return breite;
  };
  const linie = (x1: number, y1: number, x2: number, y2: number, staerke = 0.75, f = LINIE) =>
    seite.drawLine({ start: { x: x1, y: y1 }, end: { x: x2, y: y2 }, thickness: staerke, color: f });

  const titelText = daten.mahnung
    ? daten.mahnung.titel
    : (t.titel[art] ?? t.titel.rechnung) + (daten.vorschau ? ` · ${t.entwurf}` : daten.nummer ? ` ${daten.nummer}` : '');

  const neueSeite = () => {
    seite = doc.addPage(A4);
    seiten.push(seite);
    y = A4[1] - OBEN;
    if (daten.vorschau) {
      seite.drawText(t.wasserzeichen, {
        x: 120, y: 260, size: 96, font: fett, color: farbe(lib, '#eceef4'), rotate: lib.degrees(35),
      });
    }
    if (seiten.length > 1) {
      schreib(titelText, RAND, y - 10, { font: fett, groesse: 10, farbe: SCHWARZ });
      y -= 30;
    }
  };
  const absatz = (text: string, f: any, g: number, c: any) => {
    for (const z of umbrechen(text, f, g, BREITE)) {
      if (y < UNTEN + 10) neueSeite();
      schreib(z, RAND, y, { font: f, groesse: g, farbe: c });
      y -= g + 4;
    }
  };

  // ---------- Seite 1: Kopf ----------
  neueSeite();
  if (logo) {
    seite.drawImage(logo, { x: RAND, y: y - 64, width: 64, height: 64 });
  }
  const absender = [
    [a.name, fett, 12.5, SCHWARZ],
    [a.inhaber, normal, 8.5, GRAU],
    [a.strasse, normal, 8.5, GRAU],
    [[`${a.plz ?? ''} ${a.ort ?? ''}`.trim(), land(a.land, sp)].filter(Boolean).join(' · '), normal, 8.5, GRAU],
    [a.uid ? `UID: ${a.uid}` : '', normal, 8.5, GRAU],
    [[a.email, a.telefon].filter(Boolean).join(' · '), normal, 8.5, GRAU],
    [a.web ?? '', normal, 8.5, GRAU],
  ].filter((z) => z[0]);
  let ya = y - 11;
  for (const [s, f, g, c] of absender as any[]) {
    schreib(String(s), A4[0] - RAND, ya, { font: f, groesse: g, farbe: c, ausrichtung: 'rechts' });
    ya -= g > 10 ? 15 : 11.5;
  }
  y = Math.min(y - 78, ya) - 34;

  // Absenderzeile und Empfänger
  const absZeile = [a.name, a.strasse, `${a.plz ?? ''} ${a.ort ?? ''}`.trim()].filter(Boolean).join(' · ');
  const bAbs = schreib(absZeile, RAND, y, { groesse: 7, farbe: HELL });
  linie(RAND, y - 2.5, RAND + bAbs, y - 2.5, 0.5);
  y -= 17;
  const angels = ['GB', 'US', 'IE', 'CA'].includes(String(e.land ?? '').toUpperCase());
  const ortZeile = angels ? `${e.ort ?? ''} ${e.plz ?? ''}`.trim() : `${e.plz ?? ''} ${e.ort ?? ''}`.trim();
  const empf = [e.name, e.strasse, ortZeile, land(e.land, sp)].filter(Boolean);
  for (const [i, s] of empf.entries()) {
    for (const z of umbrechen(String(s), i === 0 ? fett : normal, 10, 260)) {
      schreib(z, RAND, y, { font: i === 0 ? fett : normal, groesse: 10, farbe: TEXT });
      y -= 13.5;
    }
  }
  y = Math.min(y, A4[1] - 262) - 14;

  // Titel und Metazeile
  schreib(titelText, RAND, y, { font: fett, groesse: 17, farbe: SCHWARZ });
  y -= 26;
  const zr = zeitraum(daten.leistung_von, daten.leistung_bis, sp);
  const sofort = !daten.faellig_am || String(daten.faellig_am).slice(0, 10) <= String(daten.ausstellungsdatum).slice(0, 10);
  let meta: (string[] | null)[];
  if (daten.mahnung) {
    const m = daten.mahnung;
    meta = [
      [t.datumAllg, datum(m.datum, sp)], [t.m.rechnung, m.beleg_nummer], [t.m.rechnungsdatum, datum(m.beleg_datum, sp)],
      [t.m.faelligSeit, datum(m.faellig, sp)], e.kundennummer ? [t.kundennr, e.kundennummer] : null,
    ];
  } else if (angebot) {
    meta = [
      [t.datumAngebot, datum(daten.ausstellungsdatum, sp)], zr ? [t[zr.label], zr.text] : null,
      [t.gueltigBis, datum(daten.gueltig_bis, sp)], e.kundennummer ? [t.kundennr, e.kundennummer] : null, e.uid ? [t.uidKunde, e.uid] : null,
    ];
  } else if (abrechnung) {
    meta = [
      [t.datumAllg, datum(daten.ausstellungsdatum, sp)], zr ? [t.abrZeitraum, zr.text] : null,
      daten.faellig_am ? [t.auszahlungBis, datum(daten.faellig_am, sp)] : null, e.uid ? [t.uidKunde, e.uid] : null,
    ];
  } else {
    meta = [
      [t.datum, datum(daten.ausstellungsdatum, sp)], zr ? [t[zr.label], zr.text] : null,
      storno ? null : [t.faellig, sofort ? t.sofort : datum(daten.faellig_am, sp)],
      e.kundennummer ? [t.kundennr, e.kundennummer] : null, e.uid ? [t.uidKunde, e.uid] : null,
    ];
  }
  let xm = RAND;
  for (const [label, wert] of meta.filter(Boolean) as string[][]) {
    schreib(label, xm, y + 11, { groesse: 7.5, farbe: HELL });
    const bw = Math.max(normal.widthOfTextAtSize(label, 7.5), fett.widthOfTextAtSize(String(wert), 9.5));
    schreib(String(wert), xm, y, { font: fett, groesse: 9.5, farbe: SCHWARZ });
    xm += bw + 26;
  }
  y -= 26;

  const zahlungsblock = (einleitung: string, zweck: string) => {
    const zeilen: [string, any][] = [];
    if (bank && bank.iban) {
      zeilen.push([einleitung, normal]);
      zeilen.push([`${t.kontoinhaber}: ${bank.kontoinhaber ?? a.inhaber ?? ''}${bank.bank ? ' · ' + bank.bank : ''}`, normal]);
      zeilen.push([`IBAN: ${iban(bank.iban)}${bank.bic ? ' · BIC: ' + bank.bic : ''}`, fett]);
      zeilen.push([`${t.zweck}: ${zweck}`, normal]);
    } else {
      zeilen.push([t.keinKonto, fett]);
      warnungen.push('Kein Bankkonto im Abzug.');
    }
    if (y - (zeilen.length * 13 + 22) < UNTEN) neueSeite();
    y -= 4;
    linie(RAND, y + 8, A4[0] - RAND, y + 8, 0.75);
    y -= 8;
    for (const [z, f] of zeilen) {
      schreib(z, RAND, y, { font: f, groesse: 9, farbe: farbe(lib, '#333333') });
      y -= 13;
    }
  };

  const summenBlock = (summen: [string, string, boolean][]) => {
    if (y - (summen.length * 16 + 14) < UNTEN) neueSeite();
    const xs = A4[0] - RAND - 280;
    for (const [label, wert, gesamt] of summen) {
      if (gesamt) {
        y -= 4;
        linie(xs, y + 11, A4[0] - RAND, y + 11, 1.4, farbe(lib, '#222222'));
        y -= 4;
      }
      const zeilen = umbrechen(label, gesamt ? fett : normal, gesamt ? 11 : 9.5, 190);
      for (const [i, z] of zeilen.entries()) {
        schreib(z, xs, y, { font: gesamt ? fett : normal, groesse: gesamt ? 11 : 9.5, farbe: gesamt ? SCHWARZ : GRAU });
        if (i === 0) schreib(wert, A4[0] - RAND, y, { font: gesamt ? fett : normal, groesse: gesamt ? 11 : 9.5, farbe: gesamt ? SCHWARZ : GRAU, ausrichtung: 'rechts' });
        if (i < zeilen.length - 1) y -= 12;
      }
      y -= gesamt ? 18 : 15;
    }
    y -= 8;
  };

  if (daten.mahnung) {
    // ---------- Mahnung ----------
    const m = daten.mahnung;
    const mw = m.waehrung ?? 'EUR';
    absatz(t.m.anrede, normal, 9.5, TEXT);
    y -= 4;
    absatz(t.m.einleitung(m.beleg_nummer, datum(m.beleg_datum, sp)), normal, 9.5, TEXT);
    y -= 8;
    const summen: [string, string, boolean][] = [
      [`${t.m.rechnung} ${m.beleg_nummer}`, geld(m.brutto, mw, sp), false],
      [t.m.bezahlt, geld(-Number(m.bezahlt ?? 0), mw, sp), false],
      [t.m.offen, geld(m.offen, mw, sp), false],
    ];
    if (Number(m.zinsen ?? 0) > 0) summen.push([t.m.zinsen(zahl(Number(m.zinssatz ?? 0), 2, 2, sp)), geld(m.zinsen, 'EUR', sp), false]);
    if (Number(m.pauschale ?? 0) > 0) summen.push([t.m.pauschale, geld(m.pauschale, 'EUR', sp), false]);
    const neben = Number(m.zinsen ?? 0) + Number(m.pauschale ?? 0);
    // Zinsen und Pauschale sind EUR-Beträge; bei Fremdwährung getrennt ausweisen statt zu addieren
    summen.push([
      t.m.zuZahlen,
      mw === 'EUR' || neben === 0 ? geld(Number(m.offen ?? 0) + neben, mw, sp) : `${geld(m.offen, mw, sp)} + ${geld(neben, 'EUR', sp)}`,
      true,
    ]);
    summenBlock(summen);
    zahlungsblock(t.m.bitte(datum(m.frist, sp)), m.beleg_nummer);
    y -= 10;
    absatz(t.m.schluss, normal, 9.5, TEXT);
  } else {
    if (daten.kopftext) {
      absatz(daten.kopftext, normal, 9.5, TEXT);
      y -= 8;
    }

    // ---------- Positionen ----------
    const pos: any[] = daten.positionen ?? [];
    const mitRabatt = pos.some((p) => Number(p.rabatt_pct ?? 0) > 0);
    const spalten = mitRabatt
      ? [['pos', BREITE - 300, 'l'], ['menge', 50, 'r'], ['einheit', 58, 'l'], ['preis', 72, 'r'], ['rabatt', 45, 'r'], ['betrag', 75, 'r']]
      : [['pos', BREITE - 280, 'l'], ['menge', 50, 'r'], ['einheit', 66, 'l'], ['preis', 82, 'r'], ['betrag', 82, 'r']];
    const PAD = 6;
    const kopfZeile = () => {
      seite.drawRectangle({ x: RAND, y: y - 18, width: BREITE, height: 20, color: KOPF_BG });
      linie(RAND, y - 18, RAND + BREITE, y - 18, 1.2, KOPF_LINIE);
      let x = RAND;
      for (const [k, b, ausr] of spalten as any[]) {
        schreib(t[k], ausr === 'r' ? x + b - PAD : x + PAD, y - 11.5, { font: fett, groesse: 8, farbe: farbe(lib, '#333333'), ausrichtung: ausr === 'r' ? 'rechts' : 'links' });
        x += b;
      }
      y -= 18;
    };
    kopfZeile();
    for (const p of pos) {
      const posBreite = (spalten[0][1] as number) - 2 * PAD;
      const zBez = umbrechen(p.bezeichnung ?? '', normal, 9, posBreite);
      const zBes = p.beschreibung ? umbrechen(p.beschreibung, normal, 8, posBreite) : [];
      const einheitZ = umbrechen(p.einheit ?? '', normal, 9, (spalten[2][1] as number) - 2 * PAD);
      const hoehe = PAD * 2 + Math.max(zBez.length * 12 + zBes.length * 10.5, einheitZ.length * 12);
      if (y - hoehe < UNTEN) {
        neueSeite();
        kopfZeile();
      }
      const yo = y - PAD - 9;
      let yy = yo;
      for (const z of zBez) {
        schreib(z, RAND + PAD, yy, { groesse: 9 });
        yy -= 12;
      }
      for (const z of zBes) {
        schreib(z, RAND + PAD, yy + 1, { groesse: 8, farbe: GRAU });
        yy -= 10.5;
      }
      let x = RAND + (spalten[0][1] as number);
      const werte: Record<string, string> = {
        menge: zahl(Number(p.menge ?? 0), 0, 3, sp),
        preis: geld(p.einzelpreis, w, sp, 2, 4),
        rabatt: Number(p.rabatt_pct ?? 0) > 0 ? `${zahl(Number(p.rabatt_pct), 0, 2, sp)}${sp === 'en' ? '%' : ' %'}` : '',
        betrag: geld(p.netto, w, sp),
      };
      for (const [k, b, ausr] of spalten.slice(1) as any[]) {
        if (k === 'einheit') {
          let ye = yo;
          for (const z of einheitZ) {
            schreib(z, x + PAD, ye, { groesse: 9 });
            ye -= 12;
          }
        } else {
          schreib(werte[k], ausr === 'r' ? x + b - PAD : x + PAD, yo, { groesse: 9, ausrichtung: ausr === 'r' ? 'rechts' : 'links' });
        }
        x += b;
      }
      y -= hoehe;
      linie(RAND, y, RAND + BREITE, y, 0.6, ZEILE_LINIE);
    }
    y -= 14;

    // ---------- Summen ----------
    const satz = Number(daten.regel?.satz_pct ?? 0);
    const fremdSteuer = w !== 'EUR' && Number(daten.steuer ?? 0) !== 0;
    const abzuege: any[] = daten.abzuege ?? [];
    const summen: [string, string, boolean][] = [];
    if (abrechnung && satz === 0) {
      summen.push([t.auszahlung, geld(daten.brutto, w, sp), true]);
    } else {
      summen.push([t.netto, geld(daten.netto, w, sp), false]);
      summen.push([`${t.ust} ${zahl(satz, 0, 2, sp)}${sp === 'en' ? '%' : ' %'}`, geld(daten.steuer, w, sp), false]);
      if (fremdSteuer && daten.steuer_eur != null) summen.push([t.ustEur, geld(daten.steuer_eur, 'EUR', sp), false]);
      const ende = storno ? t.summeStorno : angebot ? t.summeAngebot : abzuege.length > 0 ? t.gesamt : abrechnung ? t.auszahlung : t.summe;
      summen.push([ende, geld(daten.brutto, w, sp), abzuege.length === 0]);
      if (abzuege.length > 0) {
        for (const ab of abzuege) {
          summen.push([t.abzug(ab.nummer, datum(ab.datum, sp), geld(ab.netto, w, sp), geld(ab.steuer, w, sp)), geld(-Number(ab.brutto ?? 0), w, sp), false]);
        }
        summen.push([t.rest, geld(Number(daten.brutto ?? 0) - Number(daten.abzug_brutto ?? 0), w, sp), true]);
      }
    }
    summenBlock(summen);

    // ---------- Steuerhinweis, Kurs, Fußtext ----------
    const hinweis = sp === 'en' ? daten.regel?.hinweis_en : daten.regel?.hinweis_de;
    if (hinweis) {
      absatz(String(hinweis).replaceAll('{land}', land(e.land, sp)).replaceAll('{grund}', daten.befreiungsgrund ?? ''), kursiv, 8.5, GRAU);
      y -= 6;
    } else if (daten.befreiungsgrund) {
      absatz(daten.befreiungsgrund, kursiv, 8.5, GRAU);
      y -= 6;
    }
    if (fremdSteuer && daten.kurs_eur) {
      absatz(t.kurs(w, zahl(Number(daten.kurs_eur), 2, 6, sp), daten.kurs_methode ?? ''), kursiv, 8.5, GRAU);
      y -= 6;
    }
    if (daten.fusstext) {
      absatz(daten.fusstext, normal, 9.5, TEXT);
      y -= 6;
    }

    // ---------- Zahlung ----------
    if (!storno && !angebot && !abrechnung) {
      zahlungsblock(sofort ? t.zahlbarSofort : t.zahlbarBis(datum(daten.faellig_am, sp)), daten.vorschau || !daten.nummer ? '–' : daten.nummer);
    }
  }

  // ---------- Fußzeile auf jeder Seite ----------
  const fuss1 = [a.name, a.inhaber ? `${t.inhaber}: ${a.inhaber}` : '', a.strasse, `${a.plz ?? ''} ${a.ort ?? ''}`.trim(), land(a.land, sp)]
    .filter(Boolean).join(' · ');
  const fuss2 = [a.uid ? `UID: ${a.uid}` : '', a.gisa_nr ? `GISA: ${a.gisa_nr}` : '', a.email, a.telefon, a.web].filter(Boolean).join(' · ');
  const fussZeilen = [fuss1, fuss2, a.fusszeile ?? ''].filter(Boolean).flatMap((s) => umbrechen(s, normal, 7, BREITE - 70));
  for (const [i, s] of seiten.entries()) {
    seite = s;
    linie(RAND, 30 + fussZeilen.length * 9.5, A4[0] - RAND, 30 + fussZeilen.length * 9.5, 0.6);
    let yf = 22 + (fussZeilen.length - 1) * 9.5;
    for (const z of fussZeilen) {
      schreib(z, RAND, yf, { groesse: 7, farbe: HELL });
      yf -= 9.5;
    }
    schreib(t.seite(i + 1, seiten.length), A4[0] - RAND, 22 + (fussZeilen.length - 1) * 9.5, { groesse: 7, farbe: HELL, ausrichtung: 'rechts' });
  }

  const titelMeta = daten.mahnung ? `${daten.mahnung.titel} ${daten.mahnung.beleg_nummer}` : (t.titel[art] ?? t.titel.rechnung) + (daten.nummer ? ` ${daten.nummer}` : '');
  doc.setTitle(titelMeta);
  doc.setAuthor(a.name ?? 'EMU Live Agentur');
  doc.setSubject(`${titelMeta}${e.name ? (sp === 'en' ? ' to ' : ' an ') + e.name : ''}`);
  doc.setCreator('EMU Cockpit');
  doc.setProducer('EMU Cockpit beleg-pdf');
  doc.setLanguage(sp === 'en' ? 'en-GB' : 'de-AT');
  doc.setCreationDate(new Date());
  doc.setModificationDate(new Date());
  return { bytes: await doc.save(), warnungen };
}
