# EMU Recruiting – Arbeitsliste fuer Mica
#
# Baut aus tikleap_bestand.json + geprueft.txt eine klickbare HTML-Liste:
# je Creator ein Profil-Link, die Diamanten-Zahl und eine Status-Ampel, die
# Mica direkt in der Seite fuehren kann (angeschrieben / geantwortet / eingeladen /
# beigetreten / abgelehnt). Der Status wird lokal im Browser gespeichert
# (localStorage) und kann als CSV exportiert werden.

import json, os, sys, html

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
ZIEL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASIS, "Mica_Recruiting_Liste.html")

bestand = json.load(open(os.path.join(BASIS, "tikleap_bestand.json"), encoding="utf-8"))

# Ergebnis der Backstage-Vorpruefung: nicht-einladbare markieren
# (Handles in geprueft.txt, aber wir kennen nur die Gesamtquote je Tranche –
#  daher zeigen wir alle Geprueften als "vorgeprueft" an.)
geprueft = set()
pfad_g = os.path.join(BASIS, "geprueft.txt")
if os.path.exists(pfad_g):
    geprueft = {z.strip().lower() for z in open(pfad_g, encoding="utf-8")
                if z.strip() and not z.startswith("#")}

creator = []
for k, v in bestand.items():
    creator.append({
        "handle": v["username"],
        "dia": round(v.get("dia_tag_max") or 0),
        "liga": ",".join(v.get("ligen", [])),
        "tranche": v.get("tranche"),
        "vorgeprueft": k in geprueft,
    })
# Staerkste zuerst – Mica soll oben anfangen
creator.sort(key=lambda x: -x["dia"])

daten_json = json.dumps(creator, ensure_ascii=False)

seite = """<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>EMU Recruiting – Arbeitsliste</title>
<style>
  :root{--navy:#0b1e3a;--navy2:#16305c;--pink:#fe2c55;--cyan:#25f4ee;
        --papier:#f5f7fb;--karte:#fff;--text:#16213a;--grau:#697488;--linie:#e3e7f0;}
  *{box-sizing:border-box;margin:0;padding:0;}
  body{font-family:'Segoe UI',system-ui,sans-serif;background:var(--papier);color:var(--text);font-size:14px;}
  header{background:linear-gradient(135deg,var(--navy),var(--navy2));color:#fff;padding:18px 24px;}
  header h1{font-size:1.3rem;}header h1 .p{color:var(--pink);}
  header p{color:#9db0d4;font-size:.8rem;margin-top:3px;}
  .leiste{position:sticky;top:0;background:var(--papier);padding:12px 24px;display:flex;
          gap:10px;flex-wrap:wrap;align-items:center;border-bottom:1px solid var(--linie);z-index:5;}
  .kpi{background:var(--karte);border:1px solid var(--linie);border-radius:8px;padding:6px 14px;font-size:.82rem;}
  .kpi b{font-size:1.1rem;color:var(--navy);}
  input#suche{flex:1;min-width:180px;max-width:280px;padding:8px 12px;border:1px solid #d3dae8;border-radius:8px;}
  button.exp{margin-left:auto;background:var(--navy);color:#fff;border:0;border-radius:8px;padding:8px 16px;cursor:pointer;font-weight:600;}
  table{width:100%;border-collapse:collapse;background:var(--karte);}
  th,td{padding:8px 10px;border-bottom:1px solid var(--linie);text-align:left;vertical-align:middle;}
  th{background:#eef1f8;font-size:.72rem;text-transform:uppercase;letter-spacing:.5px;color:var(--grau);position:sticky;top:59px;}
  td.h{font-weight:600;}
  td.h a{color:var(--navy);text-decoration:none;}td.h a:hover{color:var(--pink);text-decoration:underline;}
  .dia{color:var(--pink);font-weight:600;}
  .status-sel{padding:5px 8px;border-radius:6px;border:1px solid #d3dae8;font-size:.82rem;cursor:pointer;}
  tr[data-s="beigetreten"]{background:#eafaf1;}
  tr[data-s="abgelehnt"],tr[data-s="kein-kontakt"]{opacity:.5;}
  tr[data-s="eingeladen"]{background:#fff7e6;}
  .live{display:inline-block;background:var(--pink);color:#fff;font-size:.72rem;font-weight:600;
        padding:4px 9px;border-radius:6px;text-decoration:none;margin-right:4px;}
  .prof{color:var(--navy);font-size:.72rem;text-decoration:none;border:1px solid #d3dae8;padding:4px 9px;border-radius:6px;}
  button.msg{margin-left:4px;background:var(--cyan);border:0;border-radius:6px;padding:4px 8px;cursor:pointer;font-size:.8rem;}
  tr[data-s="nicht-einladbar"]{opacity:.4;text-decoration:line-through;}
  .note{width:100%;border:1px solid #eef;border-radius:5px;padding:4px 6px;font-size:.8rem;}
  .hint{padding:10px 24px;font-size:.76rem;color:var(--grau);}
  details.vorlage{margin:14px 24px;background:var(--karte);border:1px solid var(--linie);border-radius:9px;}
  details.vorlage summary{padding:11px 16px;cursor:pointer;font-weight:600;color:var(--navy);}
  details.vorlage .inhalt{padding:0 16px 16px;}
  details.vorlage textarea{width:100%;min-height:190px;font-family:'Segoe UI',sans-serif;font-size:.86rem;
        line-height:1.5;border:1px solid #d3dae8;border-radius:7px;padding:11px;resize:vertical;}
  details.vorlage .kopier{margin-top:9px;background:var(--pink);color:#fff;border:0;border-radius:7px;
        padding:8px 16px;cursor:pointer;font-weight:600;}
  details.vorlage .warn{margin-top:9px;font-size:.78rem;color:#8a6100;background:#fff7e6;
        border:1px solid #f0c14b;border-radius:6px;padding:8px 11px;}
</style>
</head>
<body>
<header>
  <h1>EMU<span class="p">.</span> Recruiting-Arbeitsliste <small style="font-weight:400;font-size:.8rem">für Mica</small></h1>
  <p>Vorgeprüfte BK-Creator · Status wird im Browser gespeichert · Stand: __STAND__</p>
</header>
<div class="leiste">
  <span class="kpi"><b id="k_offen">0</b> offen</span>
  <span class="kpi"><b id="k_ange">0</b> angeschrieben</span>
  <span class="kpi"><b id="k_einge">0</b> eingeladen</span>
  <span class="kpi" style="border-color:var(--cyan)"><b id="k_bei">0</b> beigetreten</span>
  <input id="suche" type="search" placeholder="Handle suchen …">
  <label style="font-size:.82rem;cursor:pointer"><input type="checkbox" id="nurOffen"> nur offene zeigen</label>
  <button class="exp" onclick="exportCsv()">⬇ CSV exportieren</button>
</div>
<details class="vorlage">
  <summary>✉️ Ansprache-Vorlage (BKS) — anklicken, anpassen, kopieren</summary>
  <div class="inhalt">
    <textarea id="vorlage">Zdravo [HANDLE]! 👋

Prati&#353;em tvoje LIVE prenose i vidim da ozbiljno radi&#353;. Ja sam iz EMU Live agencije — radimo sa creatorima iz Bosne, Srbije, Hrvatske i cijelog regiona.

Prvo pitanje: da li si trenutno u nekoj agenciji? Ako jesi, nema problema — samo mi reci i ne&#263;u ti vi&#353;e pisati.

Ako nisi, evo &#353;ta dobija&#353; kod nas:
&#8226; Podr&#353;ka preko WhatsAppa — pita&#353; &#353;ta god ti treba, odgovaramo brzo
&#8226; Tvoj li&#269;ni branding: animacije, alerts, pozadine za LIVE
&#8226; Savjeti kako da pove&#263;a&#353; zaradu — battle strategije, raspored, sve konkretno

Bez pritiska. Ako te zanima, samo odgovori i objasnim ti detalje. 🙂

emu-live-agentur.at</textarea>
    <button class="kopier" onclick="vorlageKopieren(this)">📋 Text kopieren</button>
    <div class="warn"><b>Wichtig:</b> Die Erstfrage „Bist du bei einer Agentur?" muss drin bleiben —
      das ist die Poaching-Absicherung. Keine konkreten Bonus-Prozente nennen (Fee Policy ist vertraulich).
      Text gern anpassen; Änderungen bleiben in diesem Browser gespeichert.</div>
  </div>
</details>
<table>
  <thead><tr><th>#</th><th>Creator</th><th>💎/Tag</th><th>Liga</th><th>Kontakt</th><th>Status</th><th>Notiz</th></tr></thead>
  <tbody id="body"></tbody>
</table>
<p class="hint">Poaching-Regel: Erstfrage immer „Bist du bei einer Agentur?". Nur über offizielle Kanäle ansprechen
   (Backstage-IM, DM), nie in fremden LIVE-Rooms. Beim Onboarding nach Zweitkonten fragen.</p>
<script>
const DATEN = __DATEN__;
const STATUS = ["offen","nicht-einladbar","angeschrieben","geantwortet","eingeladen","beigetreten","abgelehnt"];
const LABEL = {"offen":"offen","nicht-einladbar":"⛔ nicht einladbar","angeschrieben":"angeschrieben",
  "geantwortet":"hat geantwortet","eingeladen":"eingeladen","beigetreten":"✓ beigetreten","abgelehnt":"abgelehnt"};
const store = JSON.parse(localStorage.getItem("emuMica")||"{}");

function speichern(){localStorage.setItem("emuMica",JSON.stringify(store));zaehle();}
function zaehle(){
  let offen=0,ange=0,einge=0,bei=0;
  for(const c of DATEN){const s=(store[c.handle]||{}).status||"offen";
    if(s==="offen"||s==="kein-kontakt")offen++;
    if(s==="angeschrieben"||s==="geantwortet")ange++;
    if(s==="eingeladen")einge++;
    if(s==="beigetreten")bei++;}
  k_offen.textContent=offen;k_ange.textContent=ange;k_einge.textContent=einge;k_bei.textContent=bei;
}
function zeichne(){
  const q=suche.value.toLowerCase();const b=document.getElementById("body");b.innerHTML="";
  DATEN.forEach((c,i)=>{
    if(q&&!c.handle.toLowerCase().includes(q))return;
    const st=store[c.handle]||{};const s=st.status||"offen";
    if(nurOffen.checked&&s!=="offen")return;
    const tr=document.createElement("tr");tr.dataset.s=s;
    const opts=STATUS.map(x=>`<option value="${x}"${x===s?" selected":""}>${LABEL[x]}</option>`).join("");
    tr.innerHTML=
      `<td>${i+1}</td>`+
      `<td class="h"><a href="https://www.tiktok.com/@${c.handle}" target="_blank">@${c.handle}</a></td>`+
      `<td class="dia">${(c.dia||0).toLocaleString("de")}</td>`+
      `<td>${c.liga||"?"}</td>`+
      `<td><a class="live" href="https://www.tiktok.com/@${c.handle}/live" target="_blank">LIVE</a>`+
      `<a class="prof" href="https://www.tiktok.com/@${c.handle}" target="_blank">Profil</a>`+
      `<button class="msg" data-h="${c.handle}" title="Ansprache-Text für diesen Creator kopieren">✉️</button></td>`+
      `<td><select class="status-sel" data-h="${c.handle}">${opts}</select></td>`+
      `<td><input class="note" data-h="${c.handle}" value="${(st.note||"").replace(/"/g,"&quot;")}" placeholder="…"></td>`;
    b.appendChild(tr);
  });
}
// Ansprache-Text für EINEN Creator kopieren und Status gleich auf "angeschrieben" setzen
document.addEventListener("click",e=>{
  const b=e.target.closest(".msg");
  if(!b)return;
  const h=b.dataset.h;
  const txt=document.getElementById("vorlage").value.replace(/\[HANDLE\]/g,"@"+h);
  navigator.clipboard.writeText(txt).then(()=>{
    b.textContent="✅";
    const sel=document.querySelector(`.status-sel[data-h="${h}"]`);
    if(sel&&(sel.value==="offen")){sel.value="angeschrieben";
      store[h]=store[h]||{};store[h].status="angeschrieben";
      sel.closest("tr").dataset.s="angeschrieben";speichern();}
    setTimeout(()=>{b.textContent="✉️";},1400);
  });
});
document.addEventListener("change",e=>{
  if(e.target.classList.contains("status-sel")){
    const h=e.target.dataset.h;store[h]=store[h]||{};store[h].status=e.target.value;
    e.target.closest("tr").dataset.s=e.target.value;speichern();}
});
document.addEventListener("input",e=>{
  if(e.target.classList.contains("note")){
    const h=e.target.dataset.h;store[h]=store[h]||{};store[h].note=e.target.value;speichern();}
  if(e.target.id==="suche")zeichne();
});
function exportCsv(){
  let csv="Handle;Diamanten_Tag;Liga;Status;Notiz\\n";
  for(const c of DATEN){const st=store[c.handle]||{};
    csv+=`${c.handle};${c.dia||0};${c.liga||""};${LABEL[st.status||"offen"]};"${(st.note||"").replace(/"/g,"'")}"\\n`;}
  const bl=new Blob([csv],{type:"text/csv"});const a=document.createElement("a");
  a.href=URL.createObjectURL(bl);a.download="EMU_Recruiting_Status.csv";a.click();
}
// Ansprache-Vorlage: Aenderungen merken und kopieren
const vt = document.getElementById("vorlage");
const gespeichert = localStorage.getItem("emuVorlage");
if (gespeichert) vt.value = gespeichert;
vt.addEventListener("input", () => localStorage.setItem("emuVorlage", vt.value));
function vorlageKopieren(btn){
  navigator.clipboard.writeText(vt.value).then(()=>{
    const alt = btn.textContent; btn.textContent = "✅ Kopiert!";
    setTimeout(()=>{btn.textContent = alt;}, 1600);
  });
}
document.getElementById("nurOffen").addEventListener("change",zeichne);
zeichne();zaehle();
</script>
</body>
</html>"""

seite = (seite.replace("__DATEN__", daten_json)
              .replace("__STAND__", html.escape(__import__("datetime").date.today().strftime("%d.%m.%Y"))))
with open(ZIEL, "w", encoding="utf-8") as f:
    f.write(seite)
print(f"Mica-Liste geschrieben: {ZIEL} ({len(creator)} Creator)")
