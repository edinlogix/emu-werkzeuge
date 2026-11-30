// EMU Cockpit · beleg-senden · Aufbau der Nachricht ohne Netz und ohne Deno, damit lokal prüfbar
import { Buffer } from 'node:buffer';

const ADRESSE = /^[^\s@,;<>"()]+@[^\s@,;<>"()]+\.[^\s@,;<>"()]{2,}$/;

export function adressen(s: unknown): string[] {
  if (Array.isArray(s)) return s.flatMap((x) => adressen(x));
  return String(s ?? '').split(/[,;\s]+/).map((x) => x.trim()).filter(Boolean);
}

// v: Ergebnis von emu.f_versand_vorbereiten; eingabe: Änderungen aus dem Versanddialog
export function nachricht(v: any, eingabe: any, absender: { name: string; adresse: string }, anhang: Uint8Array, messageId: string) {
  const an = adressen(eingabe?.an ?? v.an);
  const kopie = adressen(eingabe?.kopie ?? v.kopie);
  const blind = adressen(v.blindkopie);
  const betreff = String(eingabe?.betreff ?? v.betreff ?? '').replace(/[\r\n]+/g, ' ').trim();
  const text = String(eingabe?.text ?? v.text ?? '').replace(/\r\n/g, '\n').trim();
  if (an.length === 0) return { fehler: 'Empfänger fehlt.' };
  const falsch = [...an, ...kopie, ...blind].filter((x) => !ADRESSE.test(x));
  if (falsch.length > 0) return { fehler: `Ungültige E-Mail-Adresse: ${falsch.join(', ')}` };
  if (!ADRESSE.test(absender.adresse)) return { fehler: `Absenderadresse ungültig: ${absender.adresse}` };
  if (!betreff) return { fehler: 'Betreff fehlt.' };
  if (betreff.length > 250) return { fehler: 'Betreff ist zu lang.' };
  if (!text) return { fehler: 'Text fehlt.' };
  if (!v.dateiname || anhang.length === 0) return { fehler: 'Anhang fehlt.' };
  const antwortAn = v.absender && String(v.absender).toLowerCase() !== absender.adresse.toLowerCase() ? String(v.absender) : undefined;
  return {
    an, kopie, blind, betreff,
    optionen: {
      from: { name: absender.name, address: absender.adresse },
      replyTo: antwortAn,
      to: an,
      cc: kopie.length > 0 ? kopie : undefined,
      bcc: blind.length > 0 ? blind : undefined,
      subject: betreff,
      text,
      messageId,
      attachments: [{ filename: String(v.dateiname), content: Buffer.from(anhang), contentType: 'application/pdf' }],
    },
  };
}
