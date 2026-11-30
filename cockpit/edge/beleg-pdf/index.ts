// EMU Cockpit · Edge Function beleg-pdf (RE7, RE8, RE11)
// POST { id } mit dem Login des Inhabers: erzeugt das PDF aus den eingefrorenen Daten eines ausgestellten Belegs,
// legt es unter emu-belege/{jahr}/{nummer}.pdf ab (nie überschreiben) und meldet Pfad und SHA-256 an die Datenbank.
// POST { id, vorschau: true }: PDF eines Entwurfs direkt zurück, mit Wasserzeichen, ohne Ablage.
// POST { mahnung_id }: PDF einer erstellten Mahnung unter emu-belege/{jahr}/mahnungen/{nummer}-M{stufe}.pdf.
// Übernommene Belege (Quelle migration) bekommen ihr Original über den Datei-Import, nie ein neues PDF.
// Fehler beim Erzeugen: Hinweis am Beleg oder an der Mahnung, die Nummer bleibt.
import { createClient } from 'npm:@supabase/supabase-js@2';
import * as PDFLib from 'npm:pdf-lib@1.17.1';
import fontkit from 'npm:@pdf-lib/fontkit@1.1.1';
import { belegPdf } from './pdf.ts';
import { LOGO_PNG_B64 } from './logo.ts';

const SUPABASE_URL = Deno.env.get('SUPABASE_URL') ?? '';
const SERVICE_KEY = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') ?? '';
const ANON_KEY = Deno.env.get('SUPABASE_ANON_KEY') ?? '';
const SCHRIFT_URL = 'https://cdn.jsdelivr.net/gh/notofonts/notofonts.github.io/fonts/NotoSans/hinted/ttf/';
const BUCKET = 'emu-belege';
const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
};
const OHNE_SITZUNG = { persistSession: false, autoRefreshToken: false };

const LOGO = Uint8Array.from(atob(LOGO_PNG_B64), (c) => c.charCodeAt(0));

let schriften: Promise<{ normal: Uint8Array; fett: Uint8Array; kursiv: Uint8Array }> | null = null;
function ladeSchriften() {
  schriften ??= (async () => {
    const hole = async (datei: string) => {
      const r = await fetch(SCHRIFT_URL + datei);
      if (!r.ok) throw new Error(`Schrift ${datei} nicht ladbar (HTTP ${r.status}).`);
      return new Uint8Array(await r.arrayBuffer());
    };
    const [normal, fett, kursiv] = await Promise.all([hole('NotoSans-Regular.ttf'), hole('NotoSans-Bold.ttf'), hole('NotoSans-Italic.ttf')]);
    return { normal, fett, kursiv };
  })().catch((e) => {
    schriften = null;
    throw e;
  });
  return schriften;
}

function antwort(status: number, inhalt: unknown) {
  return new Response(JSON.stringify(inhalt), { status, headers: { ...CORS, 'Content-Type': 'application/json' } });
}

async function sha256(bytes: Uint8Array): Promise<string> {
  const h = await crypto.subtle.digest('SHA-256', bytes);
  return [...new Uint8Array(h)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

function datumWien(zeit: string | Date): string {
  return new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Vienna' }).format(new Date(zeit));
}

function heuteWien(): string {
  return datumWien(new Date());
}

function plusTage(iso: string, tage: number): string {
  const d = new Date(iso + 'T00:00:00Z');
  d.setUTCDate(d.getUTCDate() + tage);
  return d.toISOString().slice(0, 10);
}

async function ausstellerLive(db: any) {
  const [f, k] = await Promise.all([db.rpc('f_firma_abzug'), db.rpc('f_bank_abzug')]);
  if (f.error) return f;
  if (k.error) return k;
  return { data: f.data ? { ...f.data, bank: k.data } : null, error: null };
}

// Ablegen ohne Überschreiben; liegt schon eine Datei dort, gilt die gespeicherte Fassung
async function ablegen(admin: any, pfad: string, bytes: Uint8Array, warnungen: string[]) {
  let hash = await sha256(bytes);
  const hoch = await admin.storage.from(BUCKET).upload(pfad, bytes, { contentType: 'application/pdf', upsert: false });
  if (hoch.error) {
    const runter = await admin.storage.from(BUCKET).download(pfad);
    if (runter.error || !runter.data) throw new Error(`Ablage gescheitert: ${hoch.error.message}`);
    hash = await sha256(new Uint8Array(await runter.data.arrayBuffer()));
    warnungen.push('PDF lag schon im Speicher, die gespeicherte Fassung gilt.');
  }
  return hash;
}

async function mahnungPdf(admin: any, db: any, mahnungId: number) {
  const { data: m, error: e1 } = await db.from('mahnungen').select('*').eq('id', mahnungId).maybeSingle();
  if (e1) return antwort(500, { fehler: e1.message });
  if (!m) return antwort(404, { fehler: 'Mahnung nicht gefunden.' });
  if (m.status !== 'erstellt' && m.status !== 'versendet') return antwort(400, { fehler: 'Erst die Mahnung erstellen.' });
  if (m.pdf_pfad) return antwort(200, { ok: true, schon_vorhanden: true, pfad: m.pdf_pfad, sha256: m.pdf_sha256 });
  try {
    const { data: beleg, error: e4 } = await db.from('belege').select('*').eq('id', m.beleg_id).maybeSingle();
    if (e4 || !beleg) throw new Error(e4?.message ?? 'Beleg zur Mahnung fehlt.');
    const sprache = beleg.sprache === 'en' ? 'en' : 'de';
    const [titel, aussteller, zins] = await Promise.all([
      db.rpc('f_mahnstufe_text', { p_stufe: m.stufe, p_sprache: sprache }),
      ausstellerLive(db),
      db.from('einstellungen').select('wert').eq('schluessel', 'basiszinssatz_pct').maybeSingle(),
    ]);
    for (const r of [titel, aussteller, zins] as any[]) {
      if (r.error) throw new Error(r.error.message);
    }
    if (!aussteller.data?.name) throw new Error('Firmendaten fehlen.');
    if (!beleg.empfaenger_abzug?.name) throw new Error('Empfängerdaten des Belegs fehlen.');
    // Beträge zum Stand der Mahnung, damit Rechnungsbetrag minus bezahlt genau den offenen Betrag ergibt
    const soll = Number(beleg.brutto) - Number(beleg.abzug_brutto ?? 0);
    const offen = Number(m.offen_betrag ?? 0);
    const daten = {
      sprache, aussteller: aussteller.data, empfaenger: beleg.empfaenger_abzug,
      mahnung: {
        titel: titel.data, datum: m.erstellt_am ? datumWien(m.erstellt_am) : heuteWien(), beleg_nummer: beleg.nummer, beleg_datum: beleg.ausstellungsdatum,
        faellig: beleg.faellig_am, brutto: soll, bezahlt: Math.max(0, Math.round((soll - offen) * 100) / 100), offen,
        zinsen: m.zinsen_eur, pauschale: m.pauschale_eur, zinssatz: Number(zins.data?.wert ?? 0) + 9.2, frist: m.neue_frist, waehrung: m.waehrung ?? beleg.waehrung,
      },
    };
    const { bytes, warnungen } = await belegPdf(PDFLib, fontkit, daten, { schriften: await ladeSchriften(), logo: LOGO });
    const { data: pfad, error: e2 } = await db.rpc('f_mahnung_pdf_pfad_kern', { p_id: mahnungId });
    if (e2 || !pfad) throw new Error(e2?.message ?? 'Ablagepfad fehlt.');
    const hash = await ablegen(admin, pfad, bytes, warnungen);
    const { error: e3 } = await db.rpc('f_mahnung_pdf_setzen', { p_id: mahnungId, p_pfad: pfad, p_sha256: hash });
    if (e3) throw new Error(e3.message);
    return antwort(200, { ok: true, pfad, sha256: hash, warnungen });
  } catch (e) {
    const text = e instanceof Error ? e.message : String(e);
    await db.rpc('f_mahnung_pdf_fehler', { p_id: mahnungId, p_text: text });
    return antwort(500, { fehler: text });
  }
}

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response('ok', { headers: CORS });
  if (req.method !== 'POST') return antwort(405, { fehler: 'Nur POST.' });

  const auth = req.headers.get('Authorization') ?? '';
  const dienst = SERVICE_KEY !== '' && auth === `Bearer ${SERVICE_KEY}`;
  if (!dienst) {
    const nutzer = createClient(SUPABASE_URL, ANON_KEY, { global: { headers: { Authorization: auth } }, auth: OHNE_SITZUNG });
    const { data, error } = await nutzer.schema('emu').rpc('f_ist_inhaber');
    if (error || data !== true) return antwort(403, { fehler: 'Nur der Inhaber erzeugt Beleg-PDFs.' });
  }

  let eingabe: any;
  try {
    eingabe = await req.json();
  } catch {
    return antwort(400, { fehler: 'JSON mit id erwartet.' });
  }
  const admin = createClient(SUPABASE_URL, SERVICE_KEY, { auth: OHNE_SITZUNG });
  const db = admin.schema('emu');

  const mahnungId = Number(eingabe?.mahnung_id);
  if (Number.isInteger(mahnungId) && mahnungId > 0) return await mahnungPdf(admin, db, mahnungId);

  const id = Number(eingabe?.id);
  const vorschau = eingabe?.vorschau === true;
  if (!Number.isInteger(id) || id <= 0) return antwort(400, { fehler: 'id fehlt.' });

  try {
    const { data: b, error: e1 } = await db.from('belege').select('*').eq('id', id).maybeSingle();
    if (e1) throw new Error(e1.message);
    if (!b) return antwort(404, { fehler: 'Beleg nicht gefunden.' });
    if (b.art === 'extern_tiktok') return antwort(400, { fehler: 'Portalbelege kommen als PDF aus dem TikTok-Portal.' });
    if (vorschau && b.status !== 'entwurf') return antwort(400, { fehler: 'Vorschau nur für Entwürfe. Ausgestellte Belege: gespeichertes PDF öffnen.' });
    if (!vorschau && b.status === 'entwurf') return antwort(400, { fehler: 'Entwürfe gibt es nur als Vorschau.' });
    if (!vorschau && b.pdf_pfad) return antwort(200, { ok: true, schon_vorhanden: true, pfad: b.pdf_pfad, sha256: b.pdf_sha256 });
    if (!vorschau && b.quelle === 'migration') {
      return antwort(400, { fehler: 'Übernommene Belege bekommen ihr Original-PDF über Verwaltung → Datei-Import, nicht neu erzeugt.' });
    }

    const heute = heuteWien();
    const regelAbfrage = db.from('steuerregeln').select('code, version, satz_pct, hinweis_de, hinweis_en').eq('code', b.steuerregel_code);
    const abzugQuelle = b.art === 'storno' ? b.bezug_beleg_id : b.id;
    const [pos, regel, aussteller, empfaenger, abz] = await Promise.all([
      db.from('beleg_positionen').select('pos_nr, bezeichnung, beschreibung, menge, einheit, einzelpreis, rabatt_pct, netto').eq('beleg_id', id).order('pos_nr'),
      b.steuerregel_version != null
        ? regelAbfrage.eq('version', b.steuerregel_version).maybeSingle()
        : regelAbfrage.lte('gueltig_ab', heute).order('version', { ascending: false }).limit(1).maybeSingle(),
      b.aussteller_abzug ? Promise.resolve({ data: b.aussteller_abzug, error: null }) : ausstellerLive(db),
      b.empfaenger_abzug
        ? Promise.resolve({ data: b.empfaenger_abzug, error: null })
        : b.empfaenger_typ === 'kunde'
        ? db.rpc('f_kunde_abzug', { p_id: Number(b.empfaenger_id) })
        : b.empfaenger_typ === 'creator'
        ? db.rpc('f_creator_abzug', { p_creator_id: b.empfaenger_id })
        : Promise.resolve({ data: null, error: null }),
      Number(b.abzug_brutto ?? 0) !== 0 && abzugQuelle
        ? db.from('beleg_abzuege').select('anzahlung_id, netto, steuer, brutto').eq('schluss_id', abzugQuelle)
        : Promise.resolve({ data: [], error: null }),
    ]);
    for (const r of [pos, regel, aussteller, empfaenger, abz] as any[]) {
      if (r.error) throw new Error(r.error.message);
    }
    if (!aussteller.data?.name) throw new Error('Firmendaten fehlen.');
    if (!empfaenger.data?.name) throw new Error('Empfängerdaten fehlen.');

    // Abgesetzte Anzahlungen mit Nummer und Datum; beim Storno mit umgekehrtem Vorzeichen
    let abzuege: any[] = [];
    const zeilen = (abz.data ?? []) as any[];
    if (zeilen.length > 0) {
      const { data: anz, error: e4 } = await db.from('belege').select('id, nummer, ausstellungsdatum').in('id', zeilen.map((z) => z.anzahlung_id));
      if (e4) throw new Error(e4.message);
      const vz = b.art === 'storno' ? -1 : 1;
      abzuege = zeilen.map((z) => {
        const x = (anz ?? []).find((y: any) => y.id === z.anzahlung_id);
        return { nummer: x?.nummer ?? '–', datum: x?.ausstellungsdatum ?? null, netto: vz * Number(z.netto), steuer: vz * Number(z.steuer), brutto: vz * Number(z.brutto) };
      });
    }

    const ausgestellt = b.ausstellungsdatum ?? heute;
    const daten = {
      vorschau, art: b.art, nummer: b.nummer, sprache: b.sprache,
      ausstellungsdatum: ausgestellt, leistung_von: b.leistung_von, leistung_bis: b.leistung_bis, gueltig_bis: b.gueltig_bis,
      faellig_am: b.faellig_am ?? (b.art === 'angebot' ? null : plusTage(ausgestellt, b.zahlungsziel_tage ?? 0)),
      waehrung: b.waehrung, kurs_eur: b.kurs_eur, kurs_methode: b.kurs_methode,
      netto: b.netto, steuer: b.steuer, brutto: b.brutto, steuer_eur: b.steuer_eur, abzug_brutto: b.abzug_brutto, abzuege,
      kopftext: b.kopftext, fusstext: b.fusstext, befreiungsgrund: b.befreiungsgrund,
      aussteller: aussteller.data, empfaenger: empfaenger.data, positionen: pos.data ?? [], regel: regel.data,
    };
    const { bytes, warnungen } = await belegPdf(PDFLib, fontkit, daten, { schriften: await ladeSchriften(), logo: LOGO });

    if (vorschau) {
      return new Response(bytes, {
        headers: { ...CORS, 'Content-Type': 'application/pdf', 'Content-Disposition': `inline; filename="Entwurf-${id}.pdf"` },
      });
    }

    const { data: pfad, error: e2 } = await db.rpc('f_beleg_pdf_pfad_kern', { p_id: id });
    if (e2 || !pfad) throw new Error(e2?.message ?? 'Ablagepfad fehlt.');
    const hash = await ablegen(admin, pfad, bytes, warnungen);
    const { error: e3 } = await db.rpc('f_beleg_pdf_setzen', { p_id: id, p_pfad: pfad, p_sha256: hash });
    if (e3) {
      const { data: neu } = await db.from('belege').select('pdf_pfad, pdf_sha256').eq('id', id).maybeSingle();
      if (neu?.pdf_pfad) return antwort(200, { ok: true, schon_vorhanden: true, pfad: neu.pdf_pfad, sha256: neu.pdf_sha256 });
      throw new Error(e3.message);
    }
    return antwort(200, { ok: true, pfad, sha256: hash, warnungen });
  } catch (e) {
    const text = e instanceof Error ? e.message : String(e);
    if (!vorschau) await db.rpc('f_beleg_pdf_fehler', { p_id: id, p_text: text });
    return antwort(500, { fehler: text });
  }
});
