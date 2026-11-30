// EMU Cockpit · Edge Function bank-import (RE10)
// POST { datei: <Base64 der CSV>, dateiname } mit dem Login des Inhabers.
// Liest die Umsatzliste von BTV oder bank99 und gibt nur die Zahlungseingänge zurück, erkannte vorbelegt.
// Schreibt nichts. Übernommen werden nur die Zeilen, die der Inhaber abhakt, über emu.f_bank_import.
import { createClient } from 'npm:@supabase/supabase-js@2';
import { lesen, type Konto, type Kunde } from './lesen.ts';

const SUPABASE_URL = Deno.env.get('SUPABASE_URL') ?? '';
const ANON_KEY = Deno.env.get('SUPABASE_ANON_KEY') ?? '';
const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
};
const OHNE_SITZUNG = { persistSession: false, autoRefreshToken: false };
const MAX_BYTES = 5 * 1024 * 1024;

function antwort(status: number, inhalt: unknown) {
  return new Response(JSON.stringify(inhalt), { status, headers: { ...CORS, 'Content-Type': 'application/json' } });
}

async function sha256(bytes: Uint8Array): Promise<string> {
  const h = await crypto.subtle.digest('SHA-256', bytes);
  return [...new Uint8Array(h)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response('ok', { headers: CORS });
  if (req.method !== 'POST') return antwort(405, { fehler: 'Nur POST.' });

  const auth = req.headers.get('Authorization') ?? '';
  const nutzer = createClient(SUPABASE_URL, ANON_KEY, { global: { headers: { Authorization: auth } }, auth: OHNE_SITZUNG });
  const db = nutzer.schema('emu');
  const { data: inhaber, error: fehlerRolle } = await db.rpc('f_ist_inhaber');
  if (fehlerRolle || inhaber !== true) return antwort(403, { fehler: 'Nur der Inhaber importiert Bankumsätze.' });

  let eingabe: { datei?: unknown; dateiname?: unknown };
  try {
    eingabe = await req.json();
  } catch {
    return antwort(400, { fehler: 'JSON mit datei erwartet.' });
  }
  if (typeof eingabe?.datei !== 'string' || eingabe.datei.length === 0) return antwort(400, { fehler: 'Datei fehlt.' });

  let bytes: Uint8Array;
  try {
    bytes = Uint8Array.from(atob(eingabe.datei.replace(/^data:[^,]*,/, '')), (c) => c.charCodeAt(0));
  } catch {
    return antwort(400, { fehler: 'Datei ist kein gültiges Base64.' });
  }
  if (bytes.length > MAX_BYTES) return antwort(413, { fehler: 'Datei ist größer als 5 MB.' });

  const [kunden, konten] = await Promise.all([
    db.from('kunden').select('id,name').eq('aktiv', true).limit(1000),
    db.from('bankkonten').select('id,bezeichnung,bank,iban,aktiv').limit(100),
  ]);
  if (kunden.error || konten.error) return antwort(500, { fehler: 'Kunden oder Konten nicht lesbar.' });

  try {
    const ergebnis = await lesen(bytes, (kunden.data ?? []) as Kunde[], (konten.data ?? []) as Konto[]);
    const dateiname = typeof eingabe.dateiname === 'string' ? eingabe.dateiname.slice(0, 255) : null;
    return antwort(200, { ...ergebnis, dateiname, sha256: await sha256(bytes) });
  } catch (e) {
    return antwort(422, { fehler: e instanceof Error ? e.message : String(e) });
  }
});
