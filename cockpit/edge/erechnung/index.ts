// EMU Cockpit · Edge Function erechnung (RE19)
// POST { id } mit dem Login des Inhabers: XRechnung 3.0 (UBL 2.1) aus den eingefrorenen Daten eines ausgestellten Belegs.
// Vor dem Erzeugen prüft xrechnung.ts alle Pflichtfelder; fehlt etwas, kommt 422 mit der Liste der Felder und kein Export.
// Geprüft gegen die KoSIT-Konfiguration XRechnung 3.0.2 (Stand 31.08.2026): XSD, EN 16931 und XRechnung-Regeln ohne Fehler.
import { createClient } from 'npm:@supabase/supabase-js@2';
import { xrechnung } from './xrechnung.ts';

const SUPABASE_URL = Deno.env.get('SUPABASE_URL') ?? '';
const SERVICE_KEY = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') ?? '';
const ANON_KEY = Deno.env.get('SUPABASE_ANON_KEY') ?? '';
const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
  'Access-Control-Expose-Headers': 'Content-Disposition',
};
const OHNE_SITZUNG = { persistSession: false, autoRefreshToken: false };

function antwort(status: number, inhalt: unknown) {
  return new Response(JSON.stringify(inhalt), { status, headers: { ...CORS, 'Content-Type': 'application/json' } });
}

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response('ok', { headers: CORS });
  if (req.method !== 'POST') return antwort(405, { fehler: 'Nur POST.' });

  const auth = req.headers.get('Authorization') ?? '';
  const nutzer = createClient(SUPABASE_URL, ANON_KEY, { global: { headers: { Authorization: auth } }, auth: OHNE_SITZUNG });
  const { data: inhaber, error: e0 } = await nutzer.schema('emu').rpc('f_ist_inhaber');
  if (e0 || inhaber !== true) return antwort(403, { fehler: 'Nur der Inhaber erzeugt E-Rechnungen.' });

  let eingabe: any;
  try {
    eingabe = await req.json();
  } catch {
    return antwort(400, { fehler: 'JSON mit id erwartet.' });
  }
  const id = Number(eingabe?.id);
  if (!Number.isInteger(id) || id <= 0) return antwort(400, { fehler: 'id fehlt.' });

  const db = createClient(SUPABASE_URL, SERVICE_KEY, { auth: OHNE_SITZUNG }).schema('emu');
  const { data: b, error: e1 } = await db.from('belege').select('*').eq('id', id).maybeSingle();
  if (e1) return antwort(500, { fehler: e1.message });
  if (!b) return antwort(404, { fehler: 'Beleg nicht gefunden.' });
  if (b.status === 'entwurf') return antwort(400, { fehler: 'E-Rechnungen gibt es nur für ausgestellte Belege.' });

  const regelAbfrage = db.from('steuerregeln').select('code, version, satz_pct').eq('code', b.steuerregel_code);
  const abzugQuelle = b.art === 'storno' ? b.bezug_beleg_id : b.id;
  const [pos, regel, kunde, bezug, abz] = await Promise.all([
    db.from('beleg_positionen').select('pos_nr, bezeichnung, beschreibung, menge, einheit, einzelpreis, rabatt_pct, netto').eq('beleg_id', id).order('pos_nr'),
    b.steuerregel_version != null
      ? regelAbfrage.eq('version', b.steuerregel_version).maybeSingle()
      : regelAbfrage.order('version', { ascending: false }).limit(1).maybeSingle(),
    b.empfaenger_typ === 'kunde'
      ? db.from('kunden').select('rechnung_email').eq('id', Number(b.empfaenger_id)).maybeSingle()
      : Promise.resolve({ data: null, error: null }),
    b.bezug_beleg_id
      ? db.from('belege').select('nummer, ausstellungsdatum').eq('id', b.bezug_beleg_id).maybeSingle()
      : Promise.resolve({ data: null, error: null }),
    Number(b.abzug_brutto ?? 0) !== 0 && abzugQuelle
      ? db.from('beleg_abzuege').select('anzahlung_id, netto, steuer, brutto').eq('schluss_id', abzugQuelle)
      : Promise.resolve({ data: [], error: null }),
  ]);
  for (const r of [pos, regel, kunde, bezug, abz] as any[]) {
    if (r.error) return antwort(500, { fehler: r.error.message });
  }

  let abzuege: any[] = [];
  const zeilen = (abz.data ?? []) as any[];
  if (zeilen.length > 0 && b.art === 'schlussrechnung') {
    const { data: anz, error: e2 } = await db.from('belege').select('id, nummer, ausstellungsdatum').in('id', zeilen.map((z) => z.anzahlung_id));
    if (e2) return antwort(500, { fehler: e2.message });
    abzuege = zeilen.map((z) => {
      const x = (anz ?? []).find((y: any) => y.id === z.anzahlung_id);
      return { nummer: x?.nummer ?? '–', datum: x?.ausstellungsdatum ?? null, netto: z.netto, steuer: z.steuer, brutto: z.brutto };
    });
  }

  const r = xrechnung({
    beleg: b, positionen: pos.data ?? [], regel: regel.data, aussteller: b.aussteller_abzug ?? {}, empfaenger: b.empfaenger_abzug ?? {},
    kunde_email: (kunde.data as any)?.rechnung_email ?? b.empfaenger_abzug?.rechnung_email ?? null,
    bezug: bezug.data ? { nummer: (bezug.data as any).nummer, datum: (bezug.data as any).ausstellungsdatum } : null,
    abzuege,
  });
  if (r.fehler.length > 0 || !r.xml) return antwort(422, { fehler: 'E-Rechnung nicht möglich. Bitte ergänzen:', felder: r.fehler });

  return new Response(r.xml, {
    headers: { ...CORS, 'Content-Type': 'application/xml; charset=utf-8', 'Content-Disposition': `attachment; filename="${r.dateiname}"` },
  });
});
