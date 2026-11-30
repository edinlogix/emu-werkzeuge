// EMU Cockpit · Edge Function beleg-senden (RE13, RE11, S10)
// POST { beleg_id } oder { mahnung_id }, optional an, kopie, betreff, text aus dem Versanddialog. Nur der Inhaber.
// Empfänger, Text und Anhang kommen aus emu.f_versand_vorbereiten (prüft PDF, Rechnungs-E-Mail und Zustimmung).
// Der Anhang wird vor dem Versand gegen den gespeicherten SHA-256 geprüft. Jeder Versuch landet im Versandprotokoll.
// SMTP nur über Port 465 mit TLS (Supabase sperrt 25 und 587).
// Secrets: EMU_SMTP_HOST, EMU_SMTP_USER, EMU_SMTP_PASS, optional EMU_SMTP_PORT (465) und EMU_SMTP_FROM.
import { createClient } from 'npm:@supabase/supabase-js@2';
import nodemailer from 'npm:nodemailer@9';
import { nachricht } from './mail.ts';

const SUPABASE_URL = Deno.env.get('SUPABASE_URL') ?? '';
const SERVICE_KEY = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') ?? '';
const ANON_KEY = Deno.env.get('SUPABASE_ANON_KEY') ?? '';
const BUCKET = 'emu-belege';
const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
};
const OHNE_SITZUNG = { persistSession: false, autoRefreshToken: false };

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
  const start = Date.now();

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
    return antwort(400, { fehler: 'JSON mit beleg_id oder mahnung_id erwartet.' });
  }
  const belegId = Number.isInteger(Number(eingabe?.beleg_id)) && Number(eingabe?.beleg_id) > 0 ? Number(eingabe.beleg_id) : null;
  const mahnungId = Number.isInteger(Number(eingabe?.mahnung_id)) && Number(eingabe?.mahnung_id) > 0 ? Number(eingabe.mahnung_id) : null;
  if (!belegId && !mahnungId) return antwort(400, { fehler: 'beleg_id oder mahnung_id fehlt.' });

  // Prüft Inhaber, PDF, Rechnungs-E-Mail und Zustimmung; liefert Empfänger, Text und Anhang
  const { data: v, error: e1 } = await nutzer.schema('emu').rpc('f_versand_vorbereiten', { p_beleg_id: mahnungId ? null : belegId, p_mahnung_id: mahnungId });
  if (e1) return antwort(e1.code === '42501' ? 403 : 400, { fehler: e1.message });

  const host = Deno.env.get('EMU_SMTP_HOST') ?? '';
  const port = Number(Deno.env.get('EMU_SMTP_PORT') || 465);
  const user = Deno.env.get('EMU_SMTP_USER') ?? '';
  const pass = Deno.env.get('EMU_SMTP_PASS') ?? '';
  if (!host || !user || !pass) {
    const fehlt = [['EMU_SMTP_HOST', host], ['EMU_SMTP_USER', user], ['EMU_SMTP_PASS', pass]].filter(([, w]) => !w).map(([n]) => n);
    return antwort(503, { fehler: `Mailversand ist noch nicht eingerichtet. Es fehlen die Secrets ${fehlt.join(', ')}.`, eingerichtet: false });
  }
  if (port === 25 || port === 587) return antwort(503, { fehler: `Port ${port} ist bei Supabase gesperrt. EMU_SMTP_PORT auf 465 setzen.`, eingerichtet: false });

  const admin = createClient(SUPABASE_URL, SERVICE_KEY, { auth: OHNE_SITZUNG });
  const db = admin.schema('emu');
  const { data: firma } = await db.rpc('f_firma_abzug');
  const absender = { name: String(firma?.name ?? 'EMU Live Agentur'), adresse: String(Deno.env.get('EMU_SMTP_FROM') || v.absender || user).trim() };

  const protokoll = async (ergebnis: 'ok' | 'fehler', fehlertext: string | null, an: string, kopie: string | null, betreff: string, messageId: string | null) => {
    const { data, error } = await db.rpc('f_versand_protokollieren', {
      p_beleg_id: v.beleg_id ?? belegId, p_mahnung_id: mahnungId, p_an: an, p_kopie: kopie, p_blindkopie: v.blindkopie ?? null,
      p_betreff: betreff, p_anhang_pfad: v.anhang_pfad, p_anhang_sha256: v.anhang_sha256, p_absender: absender.adresse,
      p_message_id: messageId, p_ergebnis: ergebnis, p_fehlertext: fehlertext, p_von: wer.user.email,
    });
    if (error) console.error('Versandprotokoll gescheitert', error.message);
    return data ?? null;
  };

  // Anhang laden und gegen den gespeicherten Stand prüfen
  const runter = await admin.storage.from(BUCKET).download(v.anhang_pfad);
  const vorlaeufig = { an: String(eingabe?.an ?? v.an ?? ''), kopie: eingabe?.kopie ?? v.kopie ?? null, betreff: String(eingabe?.betreff ?? v.betreff ?? '') };
  if (runter.error || !runter.data) {
    const text = `Anhang nicht ladbar: ${runter.error?.message ?? 'leer'}`;
    const id = await protokoll('fehler', text, vorlaeufig.an, vorlaeufig.kopie, vorlaeufig.betreff, null);
    return antwort(500, { fehler: text, protokoll_id: id });
  }
  const bytes = new Uint8Array(await runter.data.arrayBuffer());
  if (v.anhang_sha256 && (await sha256(bytes)) !== v.anhang_sha256) {
    const text = 'Das gespeicherte PDF weicht vom ausgestellten Stand ab (SHA-256). Versand gestoppt.';
    const id = await protokoll('fehler', text, vorlaeufig.an, vorlaeufig.kopie, vorlaeufig.betreff, null);
    return antwort(409, { fehler: text, protokoll_id: id });
  }

  const domain = absender.adresse.split('@')[1] ?? 'emu-live-agentur.at';
  const messageId = `<emu-${mahnungId ? 'm' + mahnungId : 'b' + belegId}-${crypto.randomUUID()}@${domain}>`;
  const n: any = nachricht(v, eingabe, absender, bytes, messageId);
  if (n.fehler) return antwort(400, { fehler: n.fehler });

  const transport = nodemailer.createTransport({
    host, port, secure: port === 465, auth: { user, pass },
    connectionTimeout: 10000, greetingTimeout: 10000, socketTimeout: 20000,
  });
  try {
    const info: any = await transport.sendMail(n.optionen);
    const abgelehnt: string[] = (info?.rejected ?? []).map(String);
    const hinweis = abgelehnt.length > 0 ? `Vom Server abgelehnt: ${abgelehnt.join(', ')}` : null;
    const id = await protokoll('ok', hinweis, n.an.join(', '), n.kopie.join(', ') || null, n.betreff, info?.messageId ?? messageId);
    return antwort(200, { ok: true, protokoll_id: id, message_id: info?.messageId ?? messageId, an: n.an, kopie: n.kopie, blindkopie: n.blind, hinweis, dauer_ms: Date.now() - start });
  } catch (e) {
    const text = e instanceof Error ? e.message : String(e);
    const id = await protokoll('fehler', text, n.an.join(', '), n.kopie.join(', ') || null, n.betreff, messageId);
    return antwort(502, { fehler: `Versand gescheitert: ${text}`, protokoll_id: id });
  } finally {
    try {
      transport.close();
    } catch (_) { /* nichts offen */ }
  }
});
