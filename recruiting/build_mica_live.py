# Baut die gemeinsame Live-Seite fuer Mica (Artifact mit artifact-Capability).
#
# WICHTIG fuer Live-Dokumente:
#  - Inhalte stehen als HTML IN der Seite und werden im Klick-Handler direkt
#    geaendert (kein Rendern aus JS-Objekten – das wuerde nicht gespeichert).
#  - <select>/<textarea>-Werte werden NICHT uebertragen -> Status per data-Attribut,
#    Notizen als <input>, Vorlage als contenteditable.
#  - Persoenliche Ansichtssachen (Suche, Filter, Zaehler) liegen in <artifact-local>
#    bzw. auf data-local-* und bleiben beim jeweiligen Betrachter.

import json, os, sys, html

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
ZIEL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASIS, "mica_live.html")

bestand = json.load(open(os.path.join(BASIS, "tikleap_bestand.json"), encoding="utf-8"))
geprueft = set()
pfad_g = os.path.join(BASIS, "geprueft.txt")
if os.path.exists(pfad_g):
    geprueft = {z.strip().lower() for z in open(pfad_g, encoding="utf-8")
                if z.strip() and not z.startswith("#")}

# Von Backstage abgelehnte Handles (Handle;Grund) – die kommen gar nicht in die Liste
import re as _re
abgelehnt = {}
_pfad_n = os.path.join(BASIS, "nicht_einladbar.txt")
if os.path.exists(_pfad_n):
    for z in open(_pfad_n, encoding="utf-8"):
        z = z.strip()
        if z and not z.startswith("#"):
            teile = _re.split(r'[;	]', z, maxsplit=1)
            abgelehnt[teile[0].strip().lower().lstrip("@")] = teile[1].strip() if len(teile) > 1 else ""

# ECHTE Handles: tikleap_import strippt fuehrende/anhaengende . und _ (_x_ -> x).
# Ohne diese Karte stehen in der Liste Handles, die es auf TikTok nicht gibt und
# die in der Backstage-Suche nichts finden. Pflegen mit handles_original_bauen.py.
original = {}
_pfad_o = os.path.join(BASIS, "handles_original.json")
if os.path.exists(_pfad_o):
    original = json.load(open(_pfad_o, encoding="utf-8"))

# Nur die in Backstage geprueften und einladbaren Creator – keine Sackgassen fuer Mica
creator = []
for k, v in bestand.items():
    if k not in geprueft or k in abgelehnt:
        continue
    creator.append({
        "handle": original.get(k, v["username"]),
        "dia": round(v.get("dia_tag_max") or 0),
        "liga": ",".join(v.get("ligen", [])),
    })
creator.sort(key=lambda x: -x["dia"])

zeilen = []
for i, c in enumerate(creator, 1):
    h = html.escape(c["handle"])
    zeilen.append(
        f'<tr data-status="offen" data-h="{h}">'
        f'<td class="nr">{i}</td>'
        f'<td class="hd"><a href="https://www.tiktok.com/@{h}" target="_blank" rel="noopener">@{h}</a></td>'
        f'<td class="dia">{c["dia"]:,}</td>'.replace(",", ".") +
        f'<td class="lg">{html.escape(c["liga"])}</td>'
        f'<td class="ak">'
        f'<a class="btn live" href="https://www.tiktok.com/@{h}/live" target="_blank" rel="noopener">LIVE</a>'
        f'<button class="btn hnd" data-h="{h}" title="Kopiraj korisničko ime (za pretragu u Backstage-u)">🔍 Ime</button>'
        f'<button class="btn kop" data-h="{h}" title="Kopiraj tekst poruke">✉ Tekst</button>'
        f'</td>'
        f'<td class="stz">'
        f'<button class="s s1" data-set="angeschrieben" title="poslana poruka">✉</button>'
        f'<button class="s s2" data-set="geantwortet" title="odgovorio">💬</button>'
        f'<button class="s s3e" data-set="eingeladen" title="poslan poziv">✅</button>'
        f'<button class="s s3" data-set="beigetreten" title="pridružio se">🎉</button>'
        f'<button class="s s4" data-set="raus" title="nije moguće / odbio">⛔</button>'
        f'</td>'
        f'<td class="nt"><input type="text" placeholder="Napomena …" aria-label="Napomena za {h}"></td>'
        f'</tr>')

VORLAGE = """Ćao [HANDLE]! 👋 Mica ovdje, iz EMU Live agencije — zvanični TikTok partner (vidiš i značku pored mog imena ✔).

Nisam ti pisala slučajno: primijetili smo te na LIVE rang listama za Balkan. Redovno si live — a upravo takvi creatori kod nas najbrže rastu.

Šta dobijaš kod nas (sve besplatno):
📱 podršku 24/7 preko WhatsAppa — pitaš bilo šta, odgovaramo odmah
⚔️ meč strategiju i savjete za rast — konkretno za tvoj profil
🛟 pomoć kod problema — banovi, žalbe, tehnička pitanja

I da odmah bude jasno: ulazak ide isključivo preko zvaničnog TikTok linka. Nikad ti ne tražimo šifre, uplate ni pristup nalogu — bježi od svakog ko to traži. 🚫

Samo jedno pitanje prije svega (moram po pravilima 🙂): jesi li trenutno u nekoj agenciji ili u procesu ulaska u neku?

Ako nisi — javi mi i šaljem ti detalje. Bez obaveze, bez pritiska. 💙"""

seite = """<title>EMU Recruiting – lista kreatora</title>
<style>
  :root{
    --navy:#0b1e3a; --navy2:#16305c; --pink:#fe2c55; --cyan:#0e9fa5;
    --bg:#f4f6fb; --karte:#ffffff; --text:#16213a; --grau:#5d6879; --linie:#e2e7f0;
    --gruen:#0f7a52; --gruenbg:#e8f8f0; --gelbbg:#fff6e0; --rotbg:#fdecef; --blaubg:#eaf2ff;
  }
  @media (prefers-color-scheme: dark){
    :root:not([data-theme="light"]){
      --navy:#0a1628; --navy2:#12233f; --pink:#ff4d6d; --cyan:#25d0d6;
      --bg:#0d1420; --karte:#151f2e; --text:#e6ecf5; --grau:#94a2b8; --linie:#25334a;
      --gruen:#4ade9b; --gruenbg:#12301f; --gelbbg:#2f2510; --rotbg:#331419; --blaubg:#12233f;
    }
  }
  :root[data-theme="dark"]{
    --navy:#0a1628; --navy2:#12233f; --pink:#ff4d6d; --cyan:#25d0d6;
    --bg:#0d1420; --karte:#151f2e; --text:#e6ecf5; --grau:#94a2b8; --linie:#25334a;
    --gruen:#4ade9b; --gruenbg:#12301f; --gelbbg:#2f2510; --rotbg:#331419; --blaubg:#12233f;
  }
  *{box-sizing:border-box;}
  body{margin:0;font-family:'Segoe UI',system-ui,-apple-system,sans-serif;
       background:var(--bg);color:var(--text);font-size:14px;line-height:1.45;}
  header{background:linear-gradient(135deg,var(--navy),var(--navy2));color:#fff;padding:18px 20px;}
  header h1{margin:0;font-size:1.25rem;}
  header h1 .p{color:var(--pink);}
  header p{margin:4px 0 0;color:#9db0d4;font-size:.8rem;}
  .wrap{padding:0 20px 40px;}
  details.vorl{margin:16px 0;background:var(--karte);border:1px solid var(--linie);border-radius:10px;}
  details.vorl summary{padding:12px 16px;cursor:pointer;font-weight:600;color:var(--pink);}
  details.vorl .in{padding:0 16px 16px;}
  #vorlage{border:1px solid var(--linie);border-radius:8px;padding:12px;background:var(--bg);
       white-space:pre-wrap;font-size:.87rem;min-height:120px;outline:none;}
  #vorlage:focus{border-color:var(--pink);}
  .merk{margin-top:10px;font-size:.78rem;background:var(--gelbbg);border:1px solid #e0b34d;
        border-radius:7px;padding:9px 12px;}
  .tools{display:flex;gap:9px;flex-wrap:wrap;align-items:center;margin:14px 0 10px;}
  .tools input[type=search]{padding:8px 12px;border:1px solid var(--linie);border-radius:8px;
       background:var(--karte);color:var(--text);min-width:170px;}
  .chip{border:1px solid var(--linie);background:var(--karte);color:var(--text);border-radius:20px;
        padding:6px 13px;font-size:.8rem;cursor:pointer;}
  .chip[data-local-on="1"]{background:var(--navy);color:#fff;border-color:var(--navy);}
  .kpis{display:flex;gap:8px;flex-wrap:wrap;margin-left:auto;}
  .kpi{background:var(--karte);border:1px solid var(--linie);border-radius:8px;padding:5px 12px;font-size:.78rem;}
  .kpi b{font-size:1rem;color:var(--pink);}
  .trichter{display:flex;gap:0;flex-wrap:wrap;align-items:stretch;margin:0 0 12px;font-size:.76rem;}
  .trichter .st{background:var(--karte);border:1px solid var(--linie);padding:7px 14px;
        border-radius:8px;margin-right:6px;min-width:118px;}
  .trichter .st b{display:block;font-size:1.15rem;color:var(--navy);}
  .trichter .st span{color:var(--grau);}
  .trichter .st i{color:var(--gruen);font-style:normal;font-weight:600;}
  table{width:100%;border-collapse:collapse;background:var(--karte);border-radius:10px;overflow:hidden;}
  th,td{padding:7px 9px;border-bottom:1px solid var(--linie);text-align:left;vertical-align:middle;}
  th{background:var(--blaubg);font-size:.68rem;text-transform:uppercase;letter-spacing:.5px;color:var(--grau);}
  td.nr{color:var(--grau);font-size:.78rem;width:34px;}
  td.hd a{color:var(--text);font-weight:600;text-decoration:none;}
  td.hd a:hover{color:var(--pink);text-decoration:underline;}
  td.dia{color:var(--pink);font-weight:600;white-space:nowrap;}
  td.lg{color:var(--grau);font-size:.78rem;}
  .btn{display:inline-block;font-size:.7rem;font-weight:600;padding:4px 8px;border-radius:6px;
       text-decoration:none;border:0;cursor:pointer;margin-right:3px;}
  .btn.live{background:var(--pink);color:#fff;}
  .btn.kop{background:var(--cyan);color:#fff;}
  .btn.hnd{background:var(--navy);color:#fff;}
  button.s{border:1px solid var(--linie);background:var(--karte);border-radius:6px;
       padding:3px 6px;font-size:.85rem;cursor:pointer;margin-right:2px;}
  button.s:hover{border-color:var(--pink);}
  td.nt input{width:100%;border:1px solid transparent;background:transparent;color:var(--text);
       border-radius:5px;padding:4px 6px;font-size:.8rem;font-family:inherit;}
  td.nt input:focus{border-color:var(--linie);background:var(--bg);outline:none;}
  tr[data-status=angeschrieben]{background:var(--gelbbg);}
  tr[data-status=geantwortet]{background:var(--blaubg);}
  tr[data-status=eingeladen]{background:var(--gelbbg);box-shadow:inset 4px 0 0 var(--cyan);}
  tr[data-status=beigetreten]{background:var(--gruenbg);box-shadow:inset 4px 0 0 var(--gruen);}
  tr[data-status=raus]{opacity:.42;}
  tr[data-status=raus] td.hd a{text-decoration:line-through;}
  tr[data-status=angeschrieben] .s1,tr[data-status=geantwortet] .s2,
  tr[data-status=eingeladen] .s3e,tr[data-status=beigetreten] .s3,
  tr[data-status=raus] .s4{background:var(--navy);color:#fff;border-color:var(--navy);}
  tr[data-local-hidden]{display:none;}
  .hinweis{font-size:.76rem;color:var(--grau);margin-top:12px;}
  .tabwrap{overflow-x:auto;}
</style>

<header>
  <h1>EMU<span class="p">.</span> Recruiting &mdash; lista kreatora</h1>
  <p>__ANZ__ kreatora provjerenih u Backstage-u (region BK) &middot; promjene statusa vide svi</p>
</header>

<div class="wrap">

<details class="vorl">
  <summary>&#9993;&#65039; &Scaron;ablon za prvu poruku &mdash; klikni, prilagodi, kopiraj</summary>
  <div class="in">
    <div id="vorlage" contenteditable="true" spellcheck="false">__VORLAGE__</div>
    <div class="merk"><b>Obavezno ostaviti:</b> prvo pitanje &bdquo;Da li si trenutno u nekoj agenciji?&ldquo; &mdash;
      to je za&scaron;tita od poaching-a. Ne navoditi procente bonusa. Ne reklamirati u tu&#273;im LIVE prenosima.
      Promjene ovog teksta vide svi.</div>
  </div>
</details>

<artifact-local>
<div class="tools">
  <input type="search" id="suche" placeholder="Tra&#382;i korisni&#269;ko ime &hellip;">
  <span class="chip" id="fOffen">samo otvoreni</span>
  <span class="chip" id="fAktiv">samo aktivni razgovori</span>
  <div class="kpis">
    <span class="kpi"><b id="kOffen">0</b> otvoreno</span>
    <span class="kpi"><b id="kAnge">0</b> poslano</span>
    <span class="kpi"><b id="kAnt">0</b> odgovorili</span>
    <span class="kpi"><b id="kEin">0</b> pozvani</span>
    <span class="kpi" style="border-color:var(--gruen)"><b id="kBei">0</b> pridru&#382;ili se</span>
    <span class="kpi"><b id="kRaus">0</b> otpalo</span>
  </div>
</div>
<div class="trichter" id="trichter"></div>
<div class="tools" style="margin-top:0">
</div>
</artifact-local>

<div class="tabwrap">
<table>
  <thead><tr><th>#</th><th>Kreator</th><th>&#128142;/dan</th><th>Liga</th><th>Kontakt</th>
    <th>&#9993; &#128172; &#9989; &#127881; &#9940;</th><th>Napomena</th></tr></thead>
  <tbody id="body">
__ZEILEN__
  </tbody>
</table>
</div>

<p class="hinweis">Postupak (Backstage &rarr; Poruke): klikni <b>&#128269; Ime</b> &rarr; zalijepi u polje
  &bdquo;Creator*innen-Anmeldename&ldquo; i otvori chat &rarr; klikni <b>&#9993; Tekst</b> i zalijepi poruku.
  Ako odgovori: <b>&#128172;</b>. Kad po&scaron;alje&scaron; poziv u Backstage-u: <b>&#9989;</b>.
  Ako se pridru&#382;i: <b>&#127881;</b>. Ako ne ide: <b>&#9940;</b>.
  Tempo: 10&ndash;15 poruka dnevno, da TikTok ne ozna&#269;i ra&#269;un kao spam.</p>

</div>

<script>
// --- Zaehler: rein persoenliche Anzeige, liegt in <artifact-local> ---
function zaehle(){
  const z={offen:0,angeschrieben:0,geantwortet:0,eingeladen:0,beigetreten:0,raus:0};
  document.querySelectorAll('#body tr').forEach(tr=>{
    const s=tr.dataset.status||'offen'; if(s in z) z[s]++;
  });
  const setz=(id,v)=>{const e=document.getElementById(id); if(e) e.textContent=v;};
  setz('kOffen',z.offen); setz('kAnge',z.angeschrieben); setz('kAnt',z.geantwortet);
  setz('kEin',z.eingeladen); setz('kBei',z.beigetreten); setz('kRaus',z.raus);

  // Trichter: wie viele bleiben auf jeder Stufe uebrig?
  const ges=document.querySelectorAll('#body tr').length;
  const kontaktiert=z.angeschrieben+z.geantwortet+z.eingeladen+z.beigetreten;
  const geantw=z.geantwortet+z.eingeladen+z.beigetreten;
  const einge=z.eingeladen+z.beigetreten;
  const stufen=[
    ['Leadovi',ges,null],
    ['Kontaktirano',kontaktiert,ges],
    ['Odgovorili',geantw,kontaktiert],
    ['Pozvani',einge,geantw],
    ['Pridružili se',z.beigetreten,einge]
  ];
  const t=document.getElementById('trichter');
  if(t) t.innerHTML=stufen.map(([n,v,b])=>{
    const q=(b&&b>0)?' <i>'+Math.round(v/b*100)+'%</i>':'';
    return '<div class="st"><b>'+v+'</b><span>'+n+q+'</span></div>';
  }).join('');
}

// --- Filtern/Suchen: nur fuer diesen Betrachter (data-local-*) ---
function filtern(){
  const q=(document.getElementById('suche')?.value||'').toLowerCase();
  const nurOffen=document.getElementById('fOffen')?.dataset.localOn==='1';
  const nurAktiv=document.getElementById('fAktiv')?.dataset.localOn==='1';
  document.querySelectorAll('#body tr').forEach(tr=>{
    const s=tr.dataset.status||'offen';
    let weg=false;
    if(q && !(tr.dataset.h||'').toLowerCase().includes(q)) weg=true;
    if(nurOffen && s!=='offen') weg=true;
    if(nurAktiv && !(s==='angeschrieben'||s==='geantwortet'||s==='eingeladen')) weg=true;
    if(weg) tr.setAttribute('data-local-hidden','1');
    else tr.removeAttribute('data-local-hidden');
  });
}

// --- Status setzen: aendert data-status auf der Zeile -> wird geteilt ---
document.addEventListener('click',ev=>{
  const b=ev.target.closest('button.s');
  if(b){
    const tr=b.closest('tr');
    const neu=b.dataset.set;
    tr.dataset.status=(tr.dataset.status===neu)?'offen':neu;   // nochmal klicken = zurueck
    zaehle(); filtern();
    return;
  }
  const hb=ev.target.closest('button.hnd');
  if(hb){
    navigator.clipboard.writeText(hb.dataset.h).then(()=>{
      const alt=hb.textContent; hb.textContent='✅';
      setTimeout(()=>{hb.textContent=alt;},1200);
    });
    return;
  }
  const k=ev.target.closest('button.kop');
  if(k){
    const tr=k.closest('tr');
    // textContent statt innerText: bei zugeklapptem <details> waere innerText leer
    const txt=(document.getElementById('vorlage')?.textContent||'')
                .replace(/\\[HANDLE\\]/g,'@'+k.dataset.h).trim();
    if(!txt){ k.textContent='\\u26a0 \\u0161ablon prazan'; return; }
    navigator.clipboard.writeText(txt).then(()=>{
      const alt=k.textContent; k.textContent='\\u2705 kopirano';
      if(!tr.dataset.status||tr.dataset.status==='offen'){ tr.dataset.status='angeschrieben'; }
      zaehle(); filtern();
      setTimeout(()=>{k.textContent=alt;},1500);
    }).catch(()=>{ k.textContent='\\u26a0 Ctrl+C'; });
    return;
  }
  const c=ev.target.closest('.chip');
  if(c){
    c.dataset.localOn = c.dataset.localOn==='1' ? '0' : '1';
    filtern();
  }
});
document.addEventListener('input',ev=>{ if(ev.target.id==='suche') filtern(); });
// Wenn jemand anders etwas aendert, Zaehler nachziehen
document.addEventListener('claude:edit',()=>{ zaehle(); filtern(); });
zaehle();
</script>
"""

seite = (seite.replace("__ZEILEN__", "\n".join(zeilen))
              .replace("__ANZ__", str(len(creator)))
              .replace("__VORLAGE__", html.escape(VORLAGE)))

with open(ZIEL, "w", encoding="utf-8") as f:
    f.write(seite)
print(f"Live-Seite geschrieben: {ZIEL} ({len(creator)} geprüfte Creator)")
