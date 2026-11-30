// ===== EMU Live Agentur – Interaktionen =====

// Sobald das Superchat-Widget-Snippet in index.html eingefügt ist,
// hier auf true setzen -> der Fallback-Chat-Button verschwindet.
const SUPERCHAT_AKTIV = true;

// TikTok-Einladungslinks pro Region.
// DE/UK-Links hier eintragen, sobald vorhanden -> werden dann automatisch
// im Onboarding-Erfolg und in den Regionen-Karten aktiv.
const REGION_LINKS = {
  bk: 'https://www.tiktok.com/t/ZMSTR6nbx/',
  de: 'https://www.tiktok.com/t/ZS2Ax6FXh/',
  uk: 'https://www.tiktok.com/t/ZMkR6SRf6/',
};

// Land (Onboarding-Auswahl) -> Region
const LAND_ZU_REGION = {
  'Bosnien & Herzegowina': 'bk',
  'Kroatien': 'bk',
  'Serbien': 'bk',
  'Montenegro': 'bk',
  'Albanien': 'bk',
  'Nordmazedonien': 'bk',
  'Slowenien': 'bk',
  'Bulgarien': 'bk',
  'Griechenland': 'bk',
  'Deutschland': 'de',
  'Österreich': 'de',
  'Schweiz': 'de',
  'Liechtenstein': 'de',
  'Luxemburg': 'de',
  'Großbritannien': 'uk',
};

// Aktive Seitensprache (DE-Seite: "de", BKS-Seite: "bs" — gesetzt im <html lang>-Attribut)
const SPRACHE = document.documentElement.lang === 'bs' ? 'bs' : 'de';
const TEXTE = {
  de: { beitreten: 'Jetzt beitreten →', senden: 'Wird gesendet…' },
  bs: { beitreten: 'Pridruži se odmah →', senden: 'Šalje se…' },
};

// ----- Mobiles Menü -----
const navToggle = document.getElementById('navToggle');
const navLinks = document.getElementById('navLinks');

navToggle.addEventListener('click', () => {
  navLinks.classList.toggle('open');
});

navLinks.querySelectorAll('a').forEach(link => {
  link.addEventListener('click', () => navLinks.classList.remove('open'));
});

// ----- Onboarding-Wizard -----
const form = document.getElementById('onboardingForm');
const panels = [...form.querySelectorAll('.wizard-panel')];
const dots = [...document.querySelectorAll('.wizard-step-dot')];
const formSuccess = document.getElementById('formSuccess');
let currentStep = 1;

function showStep(step) {
  currentStep = step;
  panels.forEach(p => p.classList.toggle('active', +p.dataset.panel === step));
  dots.forEach(d => {
    const n = +d.dataset.step;
    d.classList.toggle('active', n === step);
    d.classList.toggle('done', n < step);
  });
}

// Pflichtfelder des aktuellen Schritts prüfen
function validateStep(step) {
  const panel = panels.find(p => +p.dataset.panel === step);
  let ok = true;
  panel.querySelectorAll('[required]').forEach(field => {
    const valid = field.type === 'checkbox' ? field.checked : field.checkValidity();
    field.classList.toggle('field-error', !valid);
    if (!valid) ok = false;
  });
  if (!ok) panel.querySelector('.field-error')?.focus();
  return ok;
}

form.addEventListener('click', (e) => {
  if (e.target.matches('[data-next]')) {
    if (validateStep(currentStep)) showStep(currentStep + 1);
  }
  if (e.target.matches('[data-prev]')) {
    showStep(currentStep - 1);
  }
});

// Fehler-Markierung entfernen, sobald der User tippt/auswählt
form.addEventListener('input', (e) => e.target.classList.remove('field-error'));

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  if (!validateStep(currentStep)) return;

  const senden = form.querySelector('button[type="submit"]');
  const fehlerBox = document.getElementById('formError');
  fehlerBox.hidden = true;
  senden.disabled = true;
  const knopfText = senden.textContent;
  senden.textContent = TEXTE[SPRACHE].senden;

  // Bewerbung an den Server schicken (bewerbung.php versendet die E-Mail)
  try {
    const antwort = await fetch('/bewerbung.php', { method: 'POST', body: new FormData(form) });
    const daten = await antwort.json();
    if (!antwort.ok || !daten.ok) throw new Error(daten.fehler || 'Versand fehlgeschlagen');
  } catch (fehler) {
    senden.disabled = false;
    senden.textContent = knopfText;
    fehlerBox.hidden = false;
    return;
  }

  form.hidden = true;
  document.getElementById('wizardProgress').querySelectorAll('.wizard-step-dot').forEach(d => {
    const n = +d.dataset.step;
    d.classList.toggle('done', n < 4);
    d.classList.toggle('active', n === 4);
  });
  // Passenden Regions-Einladungslink anzeigen (falls vorhanden)
  const region = LAND_ZU_REGION[document.getElementById('land').value];
  const link = region ? REGION_LINKS[region] : null;
  if (link) {
    document.getElementById('regionInviteBtn').href = link;
    document.getElementById('regionInvite').hidden = false;
  }

  formSuccess.hidden = false;
  formSuccess.scrollIntoView({ behavior: 'smooth', block: 'center' });
});

// Regionen-Karten: Links aus REGION_LINKS übernehmen
document.querySelectorAll('.region-card').forEach(card => {
  const link = REGION_LINKS[card.dataset.region];
  if (link) {
    card.href = link;
    card.target = '_blank';
    card.classList.remove('region-soon');
    const cta = card.querySelector('.region-cta');
    if (cta) cta.textContent = TEXTE[SPRACHE].beitreten;
  }
});

// ----- EMU Live Support (Fallback-Chat, bis Superchat aktiv ist) -----
const chatFab = document.getElementById('chatFab');
const chatPopup = document.getElementById('chatPopup');
const chatClose = document.getElementById('chatClose');
const openChatBtn = document.getElementById('openChatBtn');

if (SUPERCHAT_AKTIV) {
  // Superchat bringt seinen eigenen Button mit -> Fallback ausblenden
  chatFab.style.display = 'none';
} else {
  chatFab.addEventListener('click', () => {
    chatPopup.hidden = !chatPopup.hidden;
  });
  chatClose.addEventListener('click', () => { chatPopup.hidden = true; });
}

// "Live Chat"-Karte im Support-Bereich öffnet den Chat
openChatBtn.addEventListener('click', (e) => {
  e.preventDefault();
  if (SUPERCHAT_AKTIV && window.Superchat) {
    // Superchat-Widget öffnen (API laut Superchat-Doku)
    window.Superchat.open?.();
  } else {
    chatPopup.hidden = false;
    chatPopup.scrollIntoView({ behavior: 'smooth', block: 'end' });
  }
});
