// EMU Cockpit · Edge Function export-zip (RE20, AU4)
// POST { von, bis, inhalte?, pdfs? } mit dem Login des Inhabers oder einer Buchhaltung mit Exportrecht.
// Daten aus emu.f_export_buchhaltung (prüft das Recht, Teamhonorar nur für den Inhaber), PDFs aus emu-belege.
// Antwort: ZIP als application/octet-stream. Jeder Export steht mit SHA-256 im Export-Protokoll.
import { createClient } from 'npm:@supabase/supabase-js@2';
import { LISTEN, type Liste, paket } from './paket.ts';

const SUPABASE_URL = Deno.env.get('SUPABASE_URL') ?? '';
const SERVICE_KEY = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') ?? '';
const ANON_KEY = Deno.env.get('SUPABASE_ANON_KEY') ?? '';
const BUCKET = 'emu-belege';
const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
  'Access-Control-Expose-Headers': 'Content-Disposition, X-EMU-Zeilen, X-EMU-Hinweis, X-EMU-Protokoll',
};
const OHNE_SITZUNG = { persistSession: false, autoRefreshToken: false };
const DATUM = /^\d{4}-\d{2}-\d{2}$/;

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
  const jwt = auth.replace(/^Bearer\s+/i, '');
  if (!jwt) return antwort(401, { fehler: 'Anmeldung fehlt.' });
  const nutzer = createClient(SUPABASE_URL, ANON_KEY, { global: { headers: { Authorization: auth } }, auth: OHNE_SITZUNG });
  const { data: wer, error: e0 } = await nutzer.auth.getUser(jwt);
  if (e0 || !wer?.user?.email) return antwort(401, { fehler: 'Anmeldung ungültig.' });

  let eingabe: any;
  try {
    eingabe = await req.json();
  } catch {
    return antwort(400, { fehler: 'JSON mit von und bis erwartet.' });
  }
  const von = String(eingabe?.von ?? '');
  const bis = String(eingabe?.bis ?? '');
  if (!DATUM.test(von) || !DATUM.test(bis) || bis < von) return antwort(400, { fehler: 'Zeitraum von bis im Format JJJJ-MM-TT angeben.' });
  const inhalte: Liste[] = Array.isArray(eingabe?.inhalte) && eingabe.inhalte.length > 0
    ? LISTEN.filter((l) => eingabe.inhalte.includes(l))
    : [...LISTEN];
  if (inhalte.length === 0) return antwort(400, { fehler: 'Mindestens eine Liste wählen.' });
  const mitPdfs = eingabe?.pdfs !== false;

  const db = nutzer.schema('emu');
  const { data: daten, error: e1 } = await db.rpc('f_export_buchhaltung', { p_von: von, p_bis: bis });
  if (e1) return antwort(e1.code === '42501' ? 403 : 400, { fehler: e1.message });

  // PDFs nur zu den Listen, die gewählt sind; Pfade kommen geprüft aus der Datenbank
  const pdfs: Record<string, Uint8Array> = {};
  const fehlend: string[] = [];
  if (mitPdfs) {
    const admin = createClient(SUPABASE_URL, SERVICE_KEY, { auth: OHNE_SITZUNG });
    const gewollt = ((daten?.pdfs ?? []) as { pfad: string; datei: string }[]).filter((p) =>
      p.datei.startsWith('portalbelege/') ? inhalte.includes('portalbelege') : inhalte.includes('ausgangsbelege'));
    for (let i = 0; i < gewollt.length; i += 6) {
      await Promise.all(gewollt.slice(i, i + 6).map(async (p) => {
        const r = await admin.storage.from(BUCKET).download(p.pfad);
        if (r.error || !r.data) fehlend.push(p.datei);
        else pdfs[p.datei] = new Uint8Array(await r.data.arrayBuffer());
      }));
    }
  }

  const erstellt = new Intl.DateTimeFormat('de-AT', { timeZone: 'Europe/Vienna', dateStyle: 'medium', timeStyle: 'short' }).format(new Date());
  const { zip, zeilen, hinweise } = paket(daten, inhalte, pdfs, fehlend, { erstellt, von_wem: wer.user.email });
  const dateiname = `EMU_Buchhaltung_${von}_${bis}.zip`;
  const hash = await sha256(zip);
  const hinweis = hinweise.join(' ') || null;
  const { data: protokollId, error: e2 } = await db.rpc('f_export_protokollieren', {
    p_art: 'buchhaltung', p_filter: { von, bis, inhalte, pdfs: mitPdfs, pdf_anzahl: Object.keys(pdfs).length },
    p_zeilen: zeilen, p_format: 'zip/csv', p_dateiname: dateiname, p_sha256: hash, p_hinweis: hinweis,
  });
  if (e2) return antwort(500, { fehler: `Export-Protokoll gescheitert, kein Download: ${e2.message}` });

  return new Response(zip, {
    headers: {
      ...CORS,
      'Content-Type': 'application/octet-stream',
      'Content-Disposition': `attachment; filename="${dateiname}"`,
      'X-EMU-Zeilen': String(zeilen),
      'X-EMU-Hinweis': encodeURIComponent(hinweis ?? ''),
      'X-EMU-Protokoll': String(protokollId ?? ''),
    },
  });
});
