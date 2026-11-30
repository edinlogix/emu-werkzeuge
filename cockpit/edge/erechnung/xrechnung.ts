// EMU Cockpit · erechnung · XRechnung 3.0 in UBL 2.1 aus den eingefrorenen Belegdaten (RE19)
// Reines Erzeugen ohne Netz und ohne Deno, damit lokal gegen den KoSIT-Prüfer testbar.
// Rechnung 380, Korrektur 384, Anzahlung und Teilrechnung 326, Schlussrechnung 380 mit bereits gezahltem Betrag,
// Storno als Gutschriftsanzeige 381 (UBL CreditNote). Angebot, Auszahlungsabrechnung und Portalbelege haben keine E-Rechnung.

export const CUSTOMIZATION = 'urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0';
export const PROFILE = 'urn:fdc:peppol.eu:2017:poacc:billing:01:1.0';

// Feste Abbildung der Belegfelder auf die Begriffe der EN 16931
export const ABBILDUNG: [string, string, string][] = [
  ['BT-1', 'Rechnungsnummer', 'belege.nummer'],
  ['BT-2', 'Rechnungsdatum', 'belege.ausstellungsdatum'],
  ['BT-3', 'Art', 'rechnung 380, korrektur 384, anzahlung und teilrechnung 326, schlussrechnung 380, storno 381'],
  ['BT-5', 'Währung', 'belege.waehrung'],
  ['BT-6', 'Steuerwährung', 'EUR, nur bei Fremdwährung mit Steuer'],
  ['BT-9', 'Fälligkeit', 'belege.faellig_am'],
  ['BT-10', 'Käuferreferenz', 'Kundennummer'],
  ['BT-20', 'Zahlungsbedingung', 'Text aus Fälligkeit'],
  ['BT-22', 'Bemerkung', 'kopftext, fusstext, Steuerhinweis, Abzüge'],
  ['BT-25', 'Vorherige Rechnung', 'Bezugsbeleg bei Korrektur und Storno, Anzahlungen bei Schlussrechnung'],
  ['BT-27', 'Verkäufer', 'aussteller_abzug.name'],
  ['BT-31', 'UID Verkäufer', 'aussteller_abzug.uid'],
  ['BT-34', 'E-Mail Verkäufer', 'aussteller_abzug.email'],
  ['BG-5', 'Anschrift Verkäufer', 'aussteller_abzug strasse, plz, ort, land'],
  ['BG-6', 'Kontakt Verkäufer', 'aussteller_abzug inhaber, telefon, email'],
  ['BT-44', 'Käufer', 'empfaenger_abzug.name'],
  ['BT-46', 'Kennung Käufer', 'Kundennummer'],
  ['BT-48', 'UID Käufer', 'empfaenger_abzug.uid'],
  ['BT-49', 'E-Mail Käufer', 'kunden.rechnung_email'],
  ['BG-8', 'Anschrift Käufer', 'empfaenger_abzug strasse, plz, ort, land'],
  ['BG-14', 'Leistungszeitraum', 'leistung_von, leistung_bis'],
  ['BG-16', 'Zahlung', 'SEPA-Überweisung 58, IBAN, BIC, Kontoinhaber, Verwendungszweck gleich Nummer'],
  ['BG-23', 'Steueraufschlüsselung', 'Steuerregel: AT20, AT13, AT10 S; RC_EU AE; KU und FREI E; DRITTLAND O'],
  ['BT-113', 'Bereits gezahlt', 'abzug_brutto der Schlussrechnung'],
  ['BG-25', 'Positionen', 'beleg_positionen: Bezeichnung, Beschreibung, Menge, Einheit, Einzelpreis, Rabatt, Netto'],
];

export type Fehler = { feld: string; text: string };

const ART_CODE: Record<string, string> = { rechnung: '380', korrektur: '384', anzahlung: '326', teilrechnung: '326', schlussrechnung: '380', storno: '381' };

function esc(v: unknown): string {
  return String(v ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&apos;');
}
function betrag(v: unknown): string {
  const n = Math.round(Number(v ?? 0) * 100) / 100;
  return (Object.is(n, -0) ? 0 : n).toFixed(2);
}
function zahl(v: unknown, stellen = 4): string {
  const n = Number(v ?? 0);
  return String(Math.round(n * 10 ** stellen) / 10 ** stellen);
}
const leer = (v: unknown) => v === null || v === undefined || String(v).trim() === '';
const tag = (name: string, wert: unknown, attr = '') => (leer(wert) ? '' : `<${name}${attr}>${esc(wert)}</${name}>`);

export function einheitCode(text: unknown): string {
  const t = String(text ?? '').trim().toLowerCase();
  if (/^(monat|monate|mon\.?|month|months)$/.test(t)) return 'MON';
  if (/^(stunde|stunden|std\.?|h|hour|hours)$/.test(t)) return 'HUR';
  if (/^(tag|tage|day|days)$/.test(t)) return 'DAY';
  if (/^(woche|wochen|week|weeks)$/.test(t)) return 'WEE';
  if (/^(jahr|jahre|year|years)$/.test(t)) return 'ANN';
  if (/^(pauschale|pauschal|psch\.?|lump sum)$/.test(t)) return 'LS';
  if (/^(stück|stk\.?|stueck|piece|pieces|pcs)$/.test(t)) return 'H87';
  return 'C62';
}

function ibanGueltig(iban: string): boolean {
  const s = iban.replace(/\s+/g, '').toUpperCase();
  if (!/^[A-Z]{2}\d{2}[A-Z0-9]{10,30}$/.test(s)) return false;
  const umgestellt = s.slice(4) + s.slice(0, 4);
  let rest = 0;
  for (const c of umgestellt) {
    const z = c >= 'A' && c <= 'Z' ? String(c.charCodeAt(0) - 55) : c;
    for (const d of z) rest = (rest * 10 + Number(d)) % 97;
  }
  return rest === 1;
}

type Kategorie = { id: string; satz: number; grund?: string; grundCode?: string };
function kategorie(code: string, satz: number, befreiungsgrund: string | null): Kategorie | null {
  switch (code) {
    case 'AT20': case 'AT13': case 'AT10': return { id: 'S', satz };
    case 'RC_EU': return { id: 'AE', satz: 0, grund: 'Reverse Charge, Steuerschuld geht auf den Leistungsempfänger über', grundCode: 'VATEX-EU-AE' };
    case 'KU': return { id: 'E', satz: 0, grund: 'Kleinunternehmer, umsatzsteuerbefreit gemäß § 6 Abs 1 Z 27 UStG' };
    case 'FREI': return { id: 'E', satz: 0, grund: befreiungsgrund ?? '' };
    case 'DRITTLAND': return { id: 'O', satz: 0, grund: 'Nicht im Inland steuerbare Leistung', grundCode: 'VATEX-EU-O' };
    default: return null;
  }
}

function datumDe(iso: unknown): string {
  const s = String(iso ?? '').slice(0, 10);
  const [y, m, d] = s.split('-');
  return d ? `${d}.${m}.${y}` : s;
}

// d: { beleg, positionen, regel: { code, satz_pct }, aussteller, empfaenger, kunde_email, bezug: { nummer, datum } | null,
//      abzuege: [{ nummer, datum, netto, steuer, brutto }] }
export function xrechnung(d: any): { xml: string | null; fehler: Fehler[]; dateiname: string | null } {
  const b = d.beleg ?? {};
  const a = d.aussteller ?? {};
  const e = d.empfaenger ?? {};
  const bank = a.bank ?? {};
  const fehler: Fehler[] = [];
  const f = (feld: string, text: string) => fehler.push({ feld, text });

  const typ = ART_CODE[b.art];
  if (!typ) f('BT-3', `Für die Belegart ${b.art} gibt es keine E-Rechnung.`);
  if (b.status === 'entwurf' || leer(b.nummer)) f('BT-1', 'Nur ausgestellte Belege mit Nummer.');
  const gutschrift = b.art === 'storno';
  const vz = gutschrift ? -1 : 1;
  const w = String(b.waehrung ?? 'EUR');
  const kat = kategorie(String(d.regel?.code ?? b.steuerregel_code ?? ''), Number(d.regel?.satz_pct ?? 0), b.befreiungsgrund ?? null);
  if (!kat) f('BG-23', `Steuerregel ${b.steuerregel_code ?? '–'} hat keine Abbildung in der E-Rechnung.`);
  if (kat?.id === 'E' && leer(kat.grund)) f('BT-120', 'Befreiungsgrund fehlt am Beleg.');

  // Pflichtangaben nach EN 16931 und XRechnung
  if (leer(a.name)) f('BT-27', 'Name des Verkäufers fehlt in den Firmendaten.');
  if (leer(a.strasse) || leer(a.ort) || leer(a.plz) || leer(a.land)) f('BG-5', 'Anschrift des Verkäufers unvollständig (Straße, PLZ, Ort, Land).');
  if (leer(a.email)) f('BT-34', 'E-Mail des Verkäufers fehlt in den Firmendaten.');
  if (leer(a.inhaber)) f('BT-41', 'Kontaktperson des Verkäufers fehlt (Inhaber in den Firmendaten).');
  if (leer(a.telefon) || String(a.telefon).replace(/\D/g, '').length < 3) f('BT-42', 'Telefon des Verkäufers fehlt in den Firmendaten.');
  if (kat && kat.id !== 'O' && leer(a.uid)) f('BT-31', 'UID des Verkäufers fehlt in den Firmendaten.');
  if (leer(e.name)) f('BT-44', 'Name des Käufers fehlt.');
  if (leer(e.ort) || leer(e.plz) || leer(e.land)) f('BG-8', 'Anschrift des Käufers unvollständig (PLZ, Ort, Land). In der Kundenakte ergänzen.');
  if (leer(d.kunde_email)) f('BT-49', 'Rechnungs-E-Mail des Kunden fehlt. In der Kundenakte ergänzen.');
  if (kat?.id === 'AE' && leer(e.uid)) f('BT-48', 'UID des Kunden fehlt, Pflicht bei Reverse Charge.');
  if (!gutschrift) {
    if (leer(bank.iban) || !ibanGueltig(String(bank.iban))) f('BT-84', 'Gültige IBAN fehlt im Bankabzug des Belegs.');
  }
  const referenz = e.kundennummer ?? null;
  if (leer(referenz)) f('BT-10', 'Kundennummer fehlt, sie dient als Käuferreferenz.');
  if ((b.art === 'korrektur' || gutschrift) && !d.bezug?.nummer) f('BT-25', 'Bezug auf die ursprüngliche Rechnung fehlt.');

  const pos: any[] = d.positionen ?? [];
  if (pos.length === 0) f('BG-25', 'Der Beleg hat keine Positionen.');
  const summeNetto = Math.round(pos.reduce((s, p) => s + Number(p.netto ?? 0), 0) * 100) / 100;
  if (Math.abs(summeNetto - Number(b.netto ?? 0)) > 0.005) f('BT-106', `Summe der Positionen ${betrag(summeNetto)} weicht vom Nettobetrag ${betrag(b.netto)} ab.`);
  if (kat && kat.id === 'S') {
    const soll = Math.round(Number(b.netto ?? 0) * kat.satz) / 100;
    if (Math.abs(soll - Number(b.steuer ?? 0)) > 0.005) f('BT-117', `Steuer ${betrag(b.steuer)} passt nicht zu ${kat.satz} % von ${betrag(b.netto)}.`);
  }
  if (kat && kat.id !== 'S' && Math.abs(Number(b.steuer ?? 0)) > 0.005) f('BT-117', 'Bei dieser Steuerregel muss die Steuer 0 sein.');
  if (w !== 'EUR' && Number(b.steuer ?? 0) !== 0 && leer(b.steuer_eur)) f('BT-111', 'Steuerbetrag in EUR fehlt bei Fremdwährung.');

  if (fehler.length > 0 || !typ || !kat) return { xml: null, fehler, dateiname: null };

  const wurzel = gutschrift ? 'CreditNote' : 'Invoice';
  const ns = gutschrift ? 'urn:oasis:names:specification:ubl:schema:xsd:CreditNote-2' : 'urn:oasis:names:specification:ubl:schema:xsd:Invoice-2';
  const cur = ` currencyID="${esc(w)}"`;
  const mitUid = kat.id !== 'O';

  const netto = vz * Number(b.netto ?? 0);
  const steuer = vz * Number(b.steuer ?? 0);
  const brutto = vz * Number(b.brutto ?? 0);
  const prepaid = vz * Number(b.abzug_brutto ?? 0);
  const zahlbar = brutto - prepaid;

  const notizen: string[] = [];
  if (!leer(b.kopftext)) notizen.push(String(b.kopftext));
  if (b.art === 'anzahlung') notizen.push('Anzahlungsrechnung über ein Entgelt vor Ausführung der Leistung.');
  for (const ab of d.abzuege ?? []) {
    notizen.push(`Abzüglich ${ab.nummer} vom ${datumDe(ab.datum)}: netto ${betrag(ab.netto)} ${w}, USt ${betrag(ab.steuer)} ${w}, brutto ${betrag(ab.brutto)} ${w}.`);
  }
  if (!leer(b.fusstext)) notizen.push(String(b.fusstext));

  const anschrift = (x: any) =>
    `<cac:PostalAddress>${tag('cbc:StreetName', x.strasse)}${tag('cbc:CityName', x.ort)}${tag('cbc:PostalZone', x.plz)}` +
    `<cac:Country><cbc:IdentificationCode>${esc(String(x.land ?? '').toUpperCase())}</cbc:IdentificationCode></cac:Country></cac:PostalAddress>`;
  const steuerSchema = (uid: unknown) =>
    leer(uid) || !mitUid ? '' : `<cac:PartyTaxScheme><cbc:CompanyID>${esc(String(uid).replace(/\s+/g, ''))}</cbc:CompanyID><cac:TaxScheme><cbc:ID>VAT</cbc:ID></cac:TaxScheme></cac:PartyTaxScheme>`;
  // Nicht steuerbar (O): kein Satz an der Position (BR-O-05), in der Aufschlüsselung 0 wegen BR-DE-14
  const kategorieXml = (name: string, mitGrund: boolean) =>
    `<cac:${name}><cbc:ID>${kat.id}</cbc:ID>${kat.id === 'O' && name === 'ClassifiedTaxCategory' ? '' : `<cbc:Percent>${zahl(kat.satz, 2)}</cbc:Percent>`}` +
    (mitGrund && kat.grundCode ? `<cbc:TaxExemptionReasonCode>${kat.grundCode}</cbc:TaxExemptionReasonCode>` : '') +
    (mitGrund && kat.grund ? `<cbc:TaxExemptionReason>${esc(kat.grund)}</cbc:TaxExemptionReason>` : '') +
    `<cac:TaxScheme><cbc:ID>VAT</cbc:ID></cac:TaxScheme></cac:${name}>`;

  const verweise: { nummer: string; datum: string | null }[] = [];
  if (d.bezug?.nummer) verweise.push(d.bezug);
  for (const ab of d.abzuege ?? []) verweise.push({ nummer: ab.nummer, datum: ab.datum ?? null });

  const zeitraum = !leer(b.leistung_von) || !leer(b.leistung_bis)
    ? `<cac:InvoicePeriod>${tag('cbc:StartDate', String(b.leistung_von ?? b.leistung_bis).slice(0, 10))}${tag('cbc:EndDate', String(b.leistung_bis ?? b.leistung_von).slice(0, 10))}</cac:InvoicePeriod>`
    : '';

  const zahlungsziel = b.faellig_am && String(b.faellig_am).slice(0, 10) > String(b.ausstellungsdatum).slice(0, 10)
    ? `Zahlbar bis ${datumDe(b.faellig_am)} ohne Abzug.` : 'Zahlbar sofort ohne Abzug.';
  const zahlung = gutschrift
    ? '<cac:PaymentMeans><cbc:PaymentMeansCode>1</cbc:PaymentMeansCode></cac:PaymentMeans>' +
      `<cac:PaymentTerms><cbc:Note>Stornierung von ${esc(d.bezug?.nummer ?? '')}. Bereits gezahlte Beträge werden erstattet oder verrechnet.</cbc:Note></cac:PaymentTerms>`
    : `<cac:PaymentMeans><cbc:PaymentMeansCode name="SEPA credit transfer">58</cbc:PaymentMeansCode><cbc:PaymentID>${esc(b.nummer)}</cbc:PaymentID>` +
      `<cac:PayeeFinancialAccount><cbc:ID>${esc(String(bank.iban).replace(/\s+/g, '').toUpperCase())}</cbc:ID>${tag('cbc:Name', bank.kontoinhaber ?? a.inhaber)}` +
      (leer(bank.bic) ? '' : `<cac:FinancialInstitutionBranch><cbc:ID>${esc(bank.bic)}</cbc:ID></cac:FinancialInstitutionBranch>`) +
      `</cac:PayeeFinancialAccount></cac:PaymentMeans><cac:PaymentTerms><cbc:Note>${esc(zahlungsziel)}</cbc:Note></cac:PaymentTerms>`;

  const steuerEur = w !== 'EUR' && Number(b.steuer ?? 0) !== 0
    ? `<cac:TaxTotal><cbc:TaxAmount currencyID="EUR">${betrag(vz * Number(b.steuer_eur ?? 0))}</cbc:TaxAmount></cac:TaxTotal>` : '';

  // Preis nie negativ (BR-27): negative Positionen tragen das Vorzeichen in der Menge; Rabatt als Nachlass der Position
  const zeilen = pos.map((p, i) => {
    const q = Math.abs(Number(p.menge ?? 1)) || 1;
    const preis = Math.abs(Number(p.einzelpreis ?? 0));
    const zn = vz * Number(p.netto ?? 0);
    const basis = Math.round(q * preis * 100) / 100;
    const diff = Math.round((basis - Math.abs(zn)) * 100) / 100;
    const menge = zn < 0 ? -q : q;
    const qTag = gutschrift ? 'cbc:CreditedQuantity' : 'cbc:InvoicedQuantity';
    const zTag = gutschrift ? 'CreditNoteLine' : 'InvoiceLine';
    // Nur der Betrag, ohne Basis und Prozent: sonst verlangt PEPPOL-EN16931-R040 eine rundungsgenaue Rechnung über den Prozentsatz
    const rabatt = zn >= 0 && Math.abs(diff) >= 0.01
      ? `<cac:AllowanceCharge><cbc:ChargeIndicator>${diff > 0 ? 'false' : 'true'}</cbc:ChargeIndicator>` +
        `<cbc:AllowanceChargeReason>${diff > 0 ? 'Rabatt' : 'Zuschlag'}${Number(p.rabatt_pct ?? 0) > 0 ? ' ' + zahl(p.rabatt_pct, 2) + ' %' : ''}</cbc:AllowanceChargeReason>` +
        `<cbc:Amount${cur}>${betrag(Math.abs(diff))}</cbc:Amount></cac:AllowanceCharge>`
      : '';
    return `<cac:${zTag}><cbc:ID>${p.pos_nr ?? i + 1}</cbc:ID><${qTag} unitCode="${einheitCode(p.einheit)}">${zahl(menge, 3)}</${qTag}>` +
      `<cbc:LineExtensionAmount${cur}>${betrag(zn)}</cbc:LineExtensionAmount>${rabatt}` +
      `<cac:Item>${tag('cbc:Description', p.beschreibung)}<cbc:Name>${esc(leer(p.bezeichnung) ? 'Leistung' : p.bezeichnung)}</cbc:Name>${kategorieXml('ClassifiedTaxCategory', false)}</cac:Item>` +
      `<cac:Price><cbc:PriceAmount${cur}>${zahl(preis, 4)}</cbc:PriceAmount></cac:Price></cac:${zTag}>`;
  }).join('');

  const kopf = gutschrift
    ? `<cbc:CustomizationID>${CUSTOMIZATION}</cbc:CustomizationID><cbc:ProfileID>${PROFILE}</cbc:ProfileID><cbc:ID>${esc(b.nummer)}</cbc:ID>` +
      `<cbc:IssueDate>${esc(String(b.ausstellungsdatum).slice(0, 10))}</cbc:IssueDate><cbc:CreditNoteTypeCode>381</cbc:CreditNoteTypeCode>`
    : `<cbc:CustomizationID>${CUSTOMIZATION}</cbc:CustomizationID><cbc:ProfileID>${PROFILE}</cbc:ProfileID><cbc:ID>${esc(b.nummer)}</cbc:ID>` +
      `<cbc:IssueDate>${esc(String(b.ausstellungsdatum).slice(0, 10))}</cbc:IssueDate>${tag('cbc:DueDate', b.faellig_am ? String(b.faellig_am).slice(0, 10) : null)}` +
      `<cbc:InvoiceTypeCode>${typ}</cbc:InvoiceTypeCode>`;

  const xml = '<?xml version="1.0" encoding="UTF-8"?>\n' +
    `<ubl:${wurzel} xmlns:ubl="${ns}" xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2" xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">` +
    kopf + notizen.map((n) => tag('cbc:Note', n)).join('') +
    `<cbc:DocumentCurrencyCode>${esc(w)}</cbc:DocumentCurrencyCode>` + (steuerEur ? '<cbc:TaxCurrencyCode>EUR</cbc:TaxCurrencyCode>' : '') +
    `<cbc:BuyerReference>${esc(referenz)}</cbc:BuyerReference>` + zeitraum +
    verweise.map((v) => `<cac:BillingReference><cac:InvoiceDocumentReference><cbc:ID>${esc(v.nummer)}</cbc:ID>${tag('cbc:IssueDate', v.datum ? String(v.datum).slice(0, 10) : null)}</cac:InvoiceDocumentReference></cac:BillingReference>`).join('') +
    `<cac:AccountingSupplierParty><cac:Party><cbc:EndpointID schemeID="EM">${esc(a.email)}</cbc:EndpointID>` +
    // Ohne UID im Beleg (nicht steuerbar) braucht der Käufer eine andere Kennung des Verkäufers (BR-CO-26)
    (!mitUid && leer(a.gisa_nr) && !leer(a.uid) ? `<cac:PartyIdentification><cbc:ID>${esc(String(a.uid).replace(/\s+/g, ''))}</cbc:ID></cac:PartyIdentification>` : '') +
    `<cac:PartyName><cbc:Name>${esc(a.name)}</cbc:Name></cac:PartyName>${anschrift(a)}${steuerSchema(a.uid)}` +
    `<cac:PartyLegalEntity><cbc:RegistrationName>${esc(a.name)}</cbc:RegistrationName>${tag('cbc:CompanyID', a.gisa_nr)}</cac:PartyLegalEntity>` +
    `<cac:Contact><cbc:Name>${esc(a.inhaber)}</cbc:Name><cbc:Telephone>${esc(a.telefon)}</cbc:Telephone><cbc:ElectronicMail>${esc(a.email)}</cbc:ElectronicMail></cac:Contact>` +
    `</cac:Party></cac:AccountingSupplierParty>` +
    `<cac:AccountingCustomerParty><cac:Party><cbc:EndpointID schemeID="EM">${esc(d.kunde_email)}</cbc:EndpointID>` +
    `<cac:PartyIdentification><cbc:ID>${esc(referenz)}</cbc:ID></cac:PartyIdentification>${anschrift(e)}${steuerSchema(e.uid)}` +
    `<cac:PartyLegalEntity><cbc:RegistrationName>${esc(e.name)}</cbc:RegistrationName></cac:PartyLegalEntity></cac:Party></cac:AccountingCustomerParty>` +
    zahlung +
    `<cac:TaxTotal><cbc:TaxAmount${cur}>${betrag(steuer)}</cbc:TaxAmount><cac:TaxSubtotal><cbc:TaxableAmount${cur}>${betrag(netto)}</cbc:TaxableAmount>` +
    `<cbc:TaxAmount${cur}>${betrag(steuer)}</cbc:TaxAmount>${kategorieXml('TaxCategory', true)}</cac:TaxSubtotal></cac:TaxTotal>` + steuerEur +
    `<cac:LegalMonetaryTotal><cbc:LineExtensionAmount${cur}>${betrag(netto)}</cbc:LineExtensionAmount><cbc:TaxExclusiveAmount${cur}>${betrag(netto)}</cbc:TaxExclusiveAmount>` +
    `<cbc:TaxInclusiveAmount${cur}>${betrag(brutto)}</cbc:TaxInclusiveAmount>` + (Math.abs(prepaid) >= 0.005 ? `<cbc:PrepaidAmount${cur}>${betrag(prepaid)}</cbc:PrepaidAmount>` : '') +
    `<cbc:PayableAmount${cur}>${betrag(zahlbar)}</cbc:PayableAmount></cac:LegalMonetaryTotal>` +
    zeilen + `</ubl:${wurzel}>\n`;

  return { xml, fehler: [], dateiname: `${String(b.nummer).replace(/[^A-Za-z0-9._-]+/g, '_')}_XRechnung.xml` };
}
