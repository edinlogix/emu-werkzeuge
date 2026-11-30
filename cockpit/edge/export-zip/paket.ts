// EMU Cockpit · export-zip · CSV-Listen und ZIP ohne Netz und ohne Deno, damit lokal prüfbar (RE20)
// Format bis zur Vorgabe der Steuerberatung: CSV mit Semikolon, UTF-8 mit BOM, Dezimalkomma, Datum TT.MM.JJJJ.
import { strToU8, zipSync } from 'npm:fflate@0.8.2';

export const LISTEN = ['ausgangsbelege', 'portalbelege', 'zahlungen', 'auszahlungen', 'ausgaben'] as const;
export type Liste = typeof LISTEN[number];

type Spalte = [string, string, 'text' | 'betrag' | 'kurs' | 'datum' | 'janein' | 'zahl'];

const SPALTEN: Record<Liste, { datei: string; spalten: Spalte[] }> = {
  ausgangsbelege: {
    datei: 'Ausgangsbelege.csv',
    spalten: [
      ['Nummer', 'nummer', 'text'], ['Art', 'art', 'text'], ['Datum', 'datum', 'datum'], ['Empfänger', 'empfaenger', 'text'],
      ['Kundennummer', 'kundennummer', 'text'], ['UID Empfänger', 'uid', 'text'], ['Leistung von', 'leistung_von', 'datum'],
      ['Leistung bis', 'leistung_bis', 'datum'], ['Währung', 'waehrung', 'text'], ['Kurs EUR', 'kurs', 'kurs'], ['Kursmethode', 'kurs_methode', 'text'],
      ['Steuerregel', 'steuerregel', 'text'], ['Steuersatz %', 'steuersatz', 'zahl'], ['Netto', 'netto', 'betrag'], ['Steuer', 'steuer', 'betrag'],
      ['Brutto', 'brutto', 'betrag'], ['Abzug Anzahlungen brutto', 'abzug_brutto', 'betrag'], ['Steuer EUR', 'steuer_eur', 'betrag'],
      ['Status', 'status', 'text'], ['Bezug', 'bezug', 'text'], ['Fällig', 'faellig', 'datum'], ['PDF', 'pdf', 'janein'],
    ],
  },
  portalbelege: {
    datei: 'TikTok-Portalbelege.csv',
    spalten: [
      ['Nummer', 'nummer', 'text'], ['Datum', 'datum', 'datum'], ['Monat', 'monat', 'text'], ['Markt', 'markt', 'text'],
      ['Betrag USD', 'betrag_usd', 'betrag'], ['Status', 'status', 'text'], ['Eingang EUR', 'eingang_eur', 'betrag'],
      ['Eingang am', 'eingang_am', 'datum'], ['PDF', 'pdf', 'janein'],
    ],
  },
  zahlungen: {
    datei: 'Zahlungen.csv',
    spalten: [
      ['Datum', 'datum', 'datum'], ['Beleg', 'beleg', 'text'], ['Betrag', 'betrag', 'betrag'], ['Währung', 'waehrung', 'text'],
      ['Betrag EUR', 'betrag_eur', 'betrag'], ['Kurs', 'kurs', 'kurs'], ['Konto', 'konto', 'text'], ['Referenz', 'referenz', 'text'],
      ['Notiz', 'notiz', 'text'], ['Gegenbuchung', 'gegenbuchung', 'janein'],
    ],
  },
  auszahlungen: {
    datei: 'Auszahlungen-Creator.csv',
    spalten: [
      ['Bezahlt am', 'bezahlt_am', 'datum'], ['Monat', 'monat', 'text'], ['Creator', 'creator', 'text'], ['Liste', 'liste', 'text'],
      ['Art', 'art', 'text'], ['Betrag EUR', 'betrag_eur', 'betrag'], ['Zahlungsweg', 'zahlungsweg', 'text'], ['Notiz', 'notiz', 'text'],
      ['Hinweis', 'hinweis', 'text'],
    ],
  },
  ausgaben: {
    datei: 'Ausgaben.csv',
    spalten: [
      ['Bezahlt am', 'bezahlt_am', 'datum'], ['Monat', 'monat', 'text'], ['Kategorie', 'kategorie', 'text'], ['Bezeichnung', 'bezeichnung', 'text'],
      ['Betrag EUR', 'betrag_eur', 'betrag'], ['Netto EUR', 'netto_eur', 'betrag'], ['Vorsteuer EUR', 'vorsteuer_eur', 'betrag'], ['Partner', 'partner', 'text'],
    ],
  },
};

function zahl(v: unknown, stellen: number | null): string {
  if (v === null || v === undefined || v === '') return '';
  const n = Number(v);
  if (!Number.isFinite(n)) return '';
  const s = stellen === null ? String(n) : n.toFixed(stellen);
  return s.replace('.', ',');
}

export function datum(v: unknown): string {
  if (!v) return '';
  const [y, m, d] = String(v).slice(0, 10).split('-');
  return d && m && y ? `${d}.${m}.${y}` : String(v);
}

function zelle(v: unknown, typ: Spalte[2]): string {
  let s: string;
  switch (typ) {
    case 'betrag': s = zahl(v, 2); break;
    case 'kurs': s = zahl(v, null); break;
    case 'zahl': s = zahl(v, null); break;
    case 'datum': s = datum(v); break;
    case 'janein': s = v === null || v === undefined ? '' : v ? 'ja' : 'nein'; break;
    default: {
      s = v === null || v === undefined ? '' : String(v);
      // Schutz vor Formeln beim Öffnen in Excel
      if (/^[=+\-@\t\r]/.test(s)) s = "'" + s;
    }
  }
  return /[;"\r\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

export function csv(liste: Liste, zeilen: any[]): string {
  const { spalten } = SPALTEN[liste];
  const kopf = spalten.map(([t]) => zelle(t, 'text')).join(';');
  const rumpf = zeilen.map((z) => spalten.map(([, feld, typ]) => zelle(z?.[feld], typ)).join(';'));
  return '﻿' + [kopf, ...rumpf].join('\r\n') + '\r\n';
}

export function dateiname(liste: Liste): string {
  return SPALTEN[liste].datei;
}

// daten: Ergebnis von emu.f_export_buchhaltung; pdfs: Pfad im ZIP → Bytes; fehlend: PDFs, die nicht ladbar waren
export function paket(daten: any, inhalte: Liste[], pdfs: Record<string, Uint8Array>, fehlend: string[], meta: { erstellt: string; von_wem: string }) {
  const dateien: Record<string, any> = {};
  const zaehler: Record<string, number> = {};
  for (const l of inhalte) {
    const zeilen = (daten?.[l] ?? []) as any[];
    zaehler[l] = zeilen.length;
    dateien[dateiname(l)] = [strToU8(csv(l, zeilen)), { level: 6 }];
  }
  for (const [pfad, bytes] of Object.entries(pdfs)) dateien[pfad] = [bytes, { level: 0 }];

  const hinweise: string[] = [];
  if (Number(daten?.entwuerfe ?? 0) > 0) hinweise.push(`${daten.entwuerfe} Entwürfe im Zeitraum sind nie Teil des Exports.`);
  if (Number(daten?.ohne_pdf ?? 0) > 0) hinweise.push(`${daten.ohne_pdf} ausgestellte Belege haben noch kein PDF.`);
  if (fehlend.length > 0) hinweise.push(`${fehlend.length} PDFs waren nicht ladbar: ${fehlend.join(', ')}.`);
  const ohneDatum = inhalte.includes('auszahlungen') ? ((daten?.auszahlungen ?? []) as any[]).filter((a) => !a?.bezahlt_am).length : 0;
  if (ohneDatum > 0) hinweise.push(`${ohneDatum} Auszahlungen ohne Zahlungsdatum aus dem Excel, zugeordnet nach Abrechnungsmonat.`);

  const z = daten?.zeitraum ?? {};
  const liesmich = [
    'EMU Live Agentur · Buchhaltungsexport',
    `Zeitraum: ${datum(z.von)} bis ${datum(z.bis)}`,
    `Erstellt: ${meta.erstellt} von ${meta.von_wem}`,
    '',
    'Inhalt:',
    ...inhalte.map((l) => `- ${dateiname(l)}: ${zaehler[l]} Zeilen`),
    `- PDFs: ${Object.keys(pdfs).length} (Ordner belege, portalbelege, mahnungen)`,
    '',
    'Format: CSV mit Semikolon, UTF-8 mit BOM, Dezimalkomma ohne Tausenderpunkt, Datum TT.MM.JJJJ.',
    'Beträge in der Belegwährung; EUR-Werte in eigenen Spalten. Ausgangsbelege nach Ausstellungsdatum, Zahlungen nach Zahlungsdatum.',
    'Stornobelege stehen mit negativen Beträgen und Verweis auf das Original in der Spalte Bezug.',
    '',
    'Hinweise:',
    ...(hinweise.length > 0 ? hinweise.map((h) => `- ${h}`) : ['- keine']),
    '',
  ].join('\r\n');
  dateien['LIESMICH.txt'] = [strToU8('﻿' + liesmich), { level: 6 }];

  const zip = zipSync(dateien, { level: 6 });
  const zeilen = Object.values(zaehler).reduce((s, n) => s + n, 0);
  return { zip, zeilen, zaehler, hinweise };
}
