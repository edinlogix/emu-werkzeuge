# EMU Radar – baut aus den Scan-Dateien (scans/*.json) eine klickbare
# HTML-Uebersicht aller gefundenen Live-Streamer.
# Aufruf: python build_radar.py [Zielpfad]

import json, glob, os, sys, html, datetime, collections

BASIS = os.path.dirname(os.path.abspath(__file__))
ZIEL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASIS, "EMU_Radar.html")

LAENDER = {
    "BA": ("🇧🇦", "Bosnien"), "RS": ("🇷🇸", "Serbien"), "HR": ("🇭🇷", "Kroatien"),
    "ME": ("🇲🇪", "Montenegro"), "MK": ("🇲🇰", "Nordmazedonien"), "AL": ("🇦🇱", "Albanien"),
    "SI": ("🇸🇮", "Slowenien"), "BG": ("🇧🇬", "Bulgarien"), "GR": ("🇬🇷", "Griechenland"),
    "DE": ("🇩🇪", "Deutschland"), "AT": ("🇦🇹", "Österreich"), "GB": ("🇬🇧", "UK"),
}
BK_FEEDS = {"BA", "RS", "HR", "ME", "MK", "AL", "SI", "BG", "GR"}

# ---- Scans einlesen: alle Dateien, Sichtungen pro Streamer aggregieren ----
streamer = {}
scan_zeiten = []
for datei in sorted(glob.glob(os.path.join(BASIS, "scans", "scan_*.json"))):
    d = json.load(open(datei, encoding="utf-8"))
    if d.get("anzahl", 0) == 0:
        continue
    scan_zeiten.append(d["zeitpunkt"])
    for s in d["streamer"]:
        name = s["username"]
        e = streamer.setdefault(name, {
            "username": name, "laender": set(), "sichtungen": 0, "kontext": [],
            "zuletzt": d["zeitpunkt"],
        })
        e["laender"].add(d["land"])
        e["sichtungen"] += 1
        e["zuletzt"] = max(e["zuletzt"], d["zeitpunkt"])
        for t in s.get("kontext", []):
            t = t.strip()
            if (t and t not in e["kontext"] and len(t) > 1 and t != "LIVE"
                    and "Predlo" not in t and "Vorgeschlagene" not in t
                    and "Suggested" not in t and "Предложени" not in t
                    and "Προτειν" not in t and "Predlagani" not in t
                    and t.lower() != name.lower()):
                e["kontext"].append(t)

from bks_filter import bks_score

def bks_verdacht(username, nickname, bio, sprache=""):
    """Nutzt den scharfen BKS-Filter (trennt von Bulgarisch/Russisch/Slowenisch)."""
    ist, land, konf = bks_score(username, nickname, bio, sprache)
    return ist

# ---- Profil-Anreicherung dazuladen (falls vorhanden) ----
profile = {}
prof_datei = os.path.join(BASIS, "profile", "angereichert.json")
if os.path.exists(prof_datei):
    for p in json.load(open(prof_datei, encoding="utf-8")):
        if p.get("status") == "ok":
            profile[p["username"]] = p

# ---- Diamanten-Ranglisten (Euler Stream) dazuladen ----
# ACHTUNG: Die Board-Region ist die ABFRAGE-Region, NICHT das Land des Creators.
# Deshalb werden Boards als Herkunftsangabe (Text) gefuehrt, nicht als Laenderflaggen.
# Diamanten (DAILY_RANK) und Fan-Team-Punkte (FANS_TEAM_RANK) bleiben strikt getrennt.
ranglisten = {}
rang_stand = None
for datei in sorted(glob.glob(os.path.join(BASIS, "rankings", "euler_*.json"))):
    d = json.load(open(datei, encoding="utf-8"))
    rang_stand = max(rang_stand or "", d.get("abgerufen", ""))
    for c in d.get("creator", []):
        r = ranglisten.setdefault(c["username"], {
            "diamanten": None, "diamanten_rang": None, "fanteam_punkte": None,
            "boards": set(), "follower": None, "nickname": c.get("nickname", ""),
        })
        if c.get("diamanten") and (r["diamanten"] or 0) < c["diamanten"]:
            r["diamanten"] = c["diamanten"]
            r["diamanten_rang"] = c.get("diamanten_rang")
        if c.get("fanteam_punkte"):
            r["fanteam_punkte"] = max(r["fanteam_punkte"] or 0, c["fanteam_punkte"])
        r["boards"].update(c.get("boards", []))
        if c.get("follower"):
            r["follower"] = max(r["follower"] or 0, c["follower"])

liste = []
for e in streamer.values():
    region = "bk" if e["laender"] & BK_FEEDS else "westen"
    p = profile.get(e["username"], {})
    r = ranglisten.get(e["username"], {})
    liste.append({
        "username": e["username"],
        "laender": sorted(e["laender"]),
        "boards": sorted(r.get("boards", set())),
        "fanteam": r.get("fanteam_punkte"),
        "sichtungen": e["sichtungen"],
        "kontext": e["kontext"][:4],
        "zuletzt": e["zuletzt"][:16].replace("T", " "),
        "region": region,
        "follower": p.get("follower") or r.get("follower"),
        "likes": p.get("likes"),
        "videos": p.get("videos"),
        "sprache": p.get("sprache") or "",
        "verifiziert": p.get("verifiziert", False),
        "bio": p.get("bio") or "",
        "nickname": p.get("nickname") or r.get("nickname") or "",
        "bks": bks_verdacht(e["username"], p.get("nickname", ""), p.get("bio", ""), p.get("sprache", "")),
        "diamanten": r.get("diamanten"),
        "rang": r.get("diamanten_rang"),
        "quelle": "beide" if r else "feed",
    })

# Creator, die NUR in den Ranglisten stehen, als eigene Eintraege dazu
bekannt = {e["username"] for e in liste}
BK_BOARDS = {"BA", "RS", "HR", "SI", "MK", "AL", "BG", "GR"}
for u, r in ranglisten.items():
    if u in bekannt:
        continue
    # Region aus den Board-Etiketten ableiten (z. B. "RS+GR/DAILY" -> {RS, GR})
    board_laender = set()
    for etikett in r["boards"]:
        board_laender.update(etikett.split("/")[0].split("+"))
    liste.append({
        "username": u,
        "laender": [],                       # keine Feed-Sichtung
        "boards": sorted(r["boards"]),
        "fanteam": r.get("fanteam_punkte"),
        "sichtungen": 0,
        "kontext": [],
        "zuletzt": (rang_stand or "")[:16].replace("T", " "),
        "region": "bk" if board_laender & BK_BOARDS else "westen",
        "follower": r.get("follower"),
        "likes": None, "videos": None, "sprache": "",
        "verifiziert": False, "bio": "",
        "nickname": r.get("nickname") or "",
        "bks": bks_verdacht(u, r.get("nickname", ""), "", ""),
        "diamanten": r.get("diamanten"),
        "rang": r.get("diamanten_rang"),
        "quelle": "rangliste",
    })

# Diamanten schlagen Follower: wer Umsatz macht, steht oben
liste.sort(key=lambda x: (-(x["diamanten"] or 0), -(x["follower"] or 0),
                          -len(x["laender"]), x["username"]))

alle_zeiten = scan_zeiten + ([rang_stand] if rang_stand else [])
stand = max(alle_zeiten)[:16].replace("T", " ") if alle_zeiten else "–"
anz_bk = sum(1 for x in liste if x["region"] == "bk")
anz_dia = sum(1 for x in liste if x.get("diamanten"))

daten_json = json.dumps(liste, ensure_ascii=False)
laender_json = json.dumps({k: v for k, (f, v) in LAENDER.items()}, ensure_ascii=False)
flaggen_json = json.dumps({k: f for k, (f, v) in LAENDER.items()}, ensure_ascii=False)

seite = """<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>EMU Radar – Live-Streamer-Funde</title>
<style>
  :root { --navy:#0b1e3a; --navy2:#132b52; --pink:#fe2c55; --cyan:#25f4ee;
          --papier:#f6f7fb; --karte:#ffffff; --text:#16213a; --grau:#68738c; }
  * { box-sizing:border-box; margin:0; padding:0; }
  body { font-family:'Segoe UI',system-ui,sans-serif; background:var(--papier); color:var(--text); }
  header { background:linear-gradient(135deg,var(--navy) 0%,var(--navy2) 100%);
           color:#fff; padding:26px 28px 20px; }
  header h1 { font-size:1.45rem; letter-spacing:.4px; }
  header h1 .punkt { color:var(--pink); }
  header p { color:#9fb0d0; font-size:.85rem; margin-top:4px; }
  .kacheln { display:flex; gap:14px; margin-top:16px; flex-wrap:wrap; }
  .kachel { background:rgba(255,255,255,.08); border:1px solid rgba(255,255,255,.14);
            border-radius:10px; padding:10px 18px; min-width:130px; }
  .kachel b { font-size:1.5rem; display:block; }
  .kachel span { font-size:.72rem; color:#9fb0d0; text-transform:uppercase; letter-spacing:.6px; }
  .leiste { padding:16px 28px; display:flex; gap:10px; flex-wrap:wrap; align-items:center;
            position:sticky; top:0; background:var(--papier); z-index:5;
            border-bottom:1px solid #e3e7f0; }
  .leiste input { flex:1 1 220px; max-width:340px; padding:9px 14px; border:1px solid #d4dae8;
                  border-radius:8px; font-size:.9rem; background:var(--karte); }
  .chip { border:1px solid #d4dae8; background:var(--karte); border-radius:20px;
          padding:7px 14px; font-size:.82rem; cursor:pointer; user-select:none; }
  .chip.aktiv { background:var(--navy); color:#fff; border-color:var(--navy); }
  main { padding:18px 28px 60px; display:grid; gap:12px;
         grid-template-columns:repeat(auto-fill,minmax(330px,1fr)); }
  .streamer { background:var(--karte); border:1px solid #e3e7f0; border-radius:12px;
              padding:14px 16px; display:flex; flex-direction:column; gap:8px;
              box-shadow:0 1px 3px rgba(11,30,58,.05); }
  .streamer .kopf { display:flex; justify-content:space-between; align-items:baseline; gap:8px; }
  .streamer .name { font-weight:600; font-size:1.02rem; word-break:break-all; }
  .streamer .flaggen { font-size:1.05rem; letter-spacing:2px; white-space:nowrap; }
  .streamer .info { font-size:.8rem; color:var(--grau); min-height:1.1em;
                    overflow:hidden; text-overflow:ellipsis; }
  .badge { display:inline-block; font-size:.68rem; font-weight:600; letter-spacing:.5px;
           padding:2px 8px; border-radius:10px; background:#eef1f8; color:var(--grau); }
  .badge.mehrfach { background:#fff0f3; color:var(--pink); }
  .aktionen { display:flex; gap:8px; margin-top:2px; }
  .aktionen a { flex:1; text-align:center; text-decoration:none; font-size:.82rem;
                font-weight:600; padding:8px 0; border-radius:8px; }
  .aktionen .live { background:var(--pink); color:#fff; }
  .aktionen .profil { background:#eef1f8; color:var(--navy); }
  .fuss { font-size:.75rem; color:var(--grau); padding:0 28px 30px; }
  .leer { grid-column:1/-1; text-align:center; color:var(--grau); padding:40px 0; }
</style>
</head>
<body>
<header>
  <h1>EMU Radar<span class="punkt">.</span> <small style="font-weight:400;font-size:.9rem;">Live-Streamer-Funde</small></h1>
  <p>Regionale TikTok-LIVE-Scans &middot; Stand: __STAND__ Uhr</p>
  <div class="kacheln">
    <div class="kachel"><b>__GESAMT__</b><span>Creator gesamt</span></div>
    <div class="kachel"><b>__DIA__</b><span>mit 💎 Diamanten-Daten</span></div>
    <div class="kachel"><b>__BK__</b><span>Region BK (Balkan)</span></div>
    <div class="kachel"><b>__FEEDS__</b><span>Länder</span></div>
  </div>
</header>
<div class="leiste">
  <input id="suche" type="search" placeholder="Streamer suchen …">
  <span class="chip aktiv" data-f="alle">Alle</span>
  <span class="chip" data-f="bk">Balkan-Feeds</span>
  <span class="chip" data-f="westen">DACH &amp; UK</span>
  <span class="chip" data-f="mehrfach">Mehrfach gesehen</span>
  <span class="chip" data-f="diamanten">💎 Top-Verdiener</span>
  <span class="chip" data-f="1k">1k+ Follower</span>
  <span class="chip" data-f="bks">Sprache BKS</span>
  <span class="chip" data-f="auswahl">Meine Auswahl</span>
  <span class="chip export" id="export" style="background:var(--pink);color:#fff;border-color:var(--pink);font-weight:600">📦 Für Backstage kopieren (0/30)</span>
</div>
<main id="liste"></main>
<p class="fuss">Hinweis fürs Ansprechen: Poaching-Regel beachten — Erstfrage immer „Bist du bei einer Agentur?“.
   Quelle: öffentliche TikTok-LIVE-Feeds (Gast-Ansicht) der jeweiligen Länder.</p>
<script>
const DATEN = __DATEN__;
const NAMEN = __NAMEN__;
const FLAGGEN = __FLAGGEN__;
let filter = "alle";
let auswahl = new Set(JSON.parse(localStorage.getItem("emuRadarAuswahl") || "[]"));

function speichereAuswahl() {
  localStorage.setItem("emuRadarAuswahl", JSON.stringify([...auswahl]));
  const btn = document.getElementById("export");
  btn.textContent = "📦 Für Backstage kopieren (" + auswahl.size + "/30)";
  btn.style.background = auswahl.size > 30 ? "#b32d43" : "var(--pink)";
}

function zeichne() {
  const q = document.getElementById("suche").value.toLowerCase();
  const ziel = document.getElementById("liste");
  ziel.innerHTML = "";
  let n = 0;
  for (const s of DATEN) {
    if (filter === "bk" && s.region !== "bk") continue;
    if (filter === "westen" && s.region !== "westen") continue;
    if (filter === "mehrfach" && s.laender.length < 2) continue;
    if (filter === "1k" && (s.follower || 0) < 1000) continue;
    if (filter === "bks" && !s.bks) continue;
    if (filter === "diamanten" && !s.diamanten) continue;
    if (filter === "auswahl" && !auswahl.has(s.username)) continue;
    if (q && !(s.username.toLowerCase().includes(q) ||
               (s.nickname || "").toLowerCase().includes(q) ||
               (s.bio || "").toLowerCase().includes(q))) continue;
    n++;
    const flaggen = s.laender.map(l => FLAGGEN[l] || l).join(" ");
    const laenderNamen = s.laender.length
      ? "Im Live-Feed gesehen: " + s.laender.map(l => NAMEN[l] || l).join(", ")
      : "";
    const zahl = x => x == null ? "?" : x >= 1e6 ? (x/1e6).toFixed(1)+"M" : x >= 1e3 ? (x/1e3).toFixed(1)+"k" : x;
    let stats = "";
    if (s.diamanten) {
      stats += '<b style="color:var(--pink)">💎 ' + zahl(s.diamanten) + '</b> Diamanten' +
               (s.rang ? ' <span style="color:var(--grau)">(Rang ' + s.rang + ')</span>' : '') +
               ' &middot; ';
    }
    stats += '<b>' + zahl(s.follower) + '</b> Follower';
    if (s.fanteam) stats += ' &middot; ' + zahl(s.fanteam) + ' Fan-Team-Pkt.';
    if (s.likes != null) stats += ' &middot; ' + zahl(s.likes) + ' Likes';
    if (s.sprache) stats += ' &middot; ' + s.sprache;
    if (s.verifiziert) stats += ' &middot; ✔️';
    const info = s.bio || (s.kontext || []).join(" · ");
    const boards = (s.boards && s.boards.length)
      ? '<span class="badge" title="Rangliste, in der er auftaucht. Achtung: das ist die Abfrage-Region des Boards, nicht der Wohnort des Creators.">📊 ' +
        s.boards.slice(0,3).join(", ") + (s.boards.length > 3 ? " +" + (s.boards.length-3) : "") + '</span>'
      : '';
    const gesehen = s.laender.length
      ? '<span class="badge" title="Im Live-Feed dieser Länder gesehen">👁 ' + s.laender.join(" ") + '</span>' : '';
    const quelle = s.quelle === 'beide'
      ? '<span class="badge mehrfach">💎 + live gesehen</span>' : '';
    const el = document.createElement("div");
    el.className = "streamer";
    if (auswahl.has(s.username)) el.style.outline = "2px solid var(--pink)";
    el.innerHTML =
      '<div class="kopf"><span class="name">' +
      '<input type="checkbox" class="wahl" data-n="' + s.username + '"' +
      (auswahl.has(s.username) ? " checked" : "") +
      ' style="accent-color:var(--pink);width:16px;height:16px;margin-right:6px;vertical-align:-2px;cursor:pointer"> @' + s.username +
      (s.nickname && s.nickname.toLowerCase() !== s.username.toLowerCase()
        ? ' <small style="color:var(--grau);font-weight:400">' + s.nickname.replace(/</g,"&lt;") + '</small>' : '') +
      '</span><span class="flaggen" title="' + laenderNamen + '">' + flaggen + '</span></div>' +
      '<div class="info" style="color:var(--text)">' + stats + '</div>' +
      '<div class="info">' + (info ? info.replace(/</g,"&lt;") : "&nbsp;") + '</div>' +
      '<div style="display:flex;flex-wrap:wrap;gap:5px;align-items:center">' +
      '<span class="badge">' + s.zuletzt + '</span>' + quelle + boards + gesehen + '</div>' +
      '<div class="aktionen">' +
      '<a class="live" target="_blank" href="https://www.tiktok.com/@' + s.username + '/live">🔴 LIVE ansehen</a>' +
      '<a class="profil" target="_blank" href="https://www.tiktok.com/@' + s.username + '">Profil</a>' +
      '<a class="profil kopieren" href="#" data-n="' + s.username + '" title="Username für Backstage kopieren">📋 Kopieren</a></div>';
    ziel.appendChild(el);
  }
  if (!n) ziel.innerHTML = '<div class="leer">Keine Treffer.</div>';
}
document.getElementById("liste").addEventListener("click", ev => {
  const w = ev.target.closest(".wahl");
  if (w) {
    if (w.checked) auswahl.add(w.dataset.n); else auswahl.delete(w.dataset.n);
    speichereAuswahl();
    w.closest(".streamer").style.outline = w.checked ? "2px solid var(--pink)" : "";
    return;
  }
  const k = ev.target.closest(".kopieren");
  if (!k) return;
  ev.preventDefault();
  navigator.clipboard.writeText(k.dataset.n).then(() => {
    k.textContent = "✅ Kopiert!";
    setTimeout(() => { k.textContent = "📋 Kopieren"; }, 1500);
  });
});

document.getElementById("export").addEventListener("click", () => {
  const btn = document.getElementById("export");
  let namen;
  if (auswahl.size > 0) {
    namen = [...auswahl];
    if (namen.length > 30) {
      alert("Backstage nimmt max. 30 auf einmal – es werden die ersten 30 kopiert. Rest bleibt in der Auswahl gespeichert.");
      namen = namen.slice(0, 30);
    }
  } else {
    // keine Haekchen gesetzt -> Top 30 der aktuellen Ansicht
    namen = [];
    for (const s of DATEN) {
      if (filter === "bk" && s.region !== "bk") continue;
      if (filter === "westen" && s.region !== "westen") continue;
      if (filter === "mehrfach" && s.laender.length < 2) continue;
      if (filter === "1k" && (s.follower || 0) < 1000) continue;
      if (filter === "bks" && !s.bks) continue;
      if (filter === "diamanten" && !s.diamanten) continue;
      namen.push(s.username);
      if (namen.length >= 30) break;
    }
  }
  navigator.clipboard.writeText(namen.join(String.fromCharCode(10))).then(() => {
    const alt = btn.textContent;
    btn.textContent = "✅ " + namen.length + " Namen kopiert!";
    setTimeout(() => { speichereAuswahl(); }, 2500);
  });
});
speichereAuswahl();
document.getElementById("suche").addEventListener("input", zeichne);
document.querySelectorAll(".chip").forEach(c => c.addEventListener("click", () => {
  document.querySelectorAll(".chip").forEach(x => x.classList.remove("aktiv"));
  c.classList.add("aktiv");
  filter = c.dataset.f;
  zeichne();
}));
zeichne();
</script>
</body>
</html>"""

feeds = sorted({l for e in liste for l in e["laender"]})
seite = (seite
         .replace("__STAND__", html.escape(stand))
         .replace("__GESAMT__", str(len(liste)))
         .replace("__DIA__", str(anz_dia))
         .replace("__BK__", str(anz_bk))
         .replace("__FEEDS__", str(len(feeds)))
         .replace("__DATEN__", daten_json)
         .replace("__NAMEN__", laender_json)
         .replace("__FLAGGEN__", flaggen_json))

os.makedirs(os.path.dirname(ZIEL), exist_ok=True)
with open(ZIEL, "w", encoding="utf-8") as f:
    f.write(seite)
print(f"EMU Radar geschrieben: {ZIEL} ({len(liste)} Streamer, Stand {stand})")
