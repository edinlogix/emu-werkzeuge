# wf_sk3_verify.py -- SKEPTIKER: (a) existieren die behaupteten Creator?
# (b) laesst sich Wohnsitz/Land oeffentlich irgendwo belegen?
# Aufruf: python wf_sk3_verify.py oembed | profil | bks
import json, os, re, sys, urllib.request, urllib.parse, urllib.error

BASIS = os.path.dirname(os.path.abspath(__file__))
PW = open(os.path.join(BASIS, "proxy_pw.txt")).read().strip()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36")
T = {"b": 0}

def op_fuer(land, sess):
    ben = f"groups-RESIDENTIAL,country-{land},session-wf_sk3_{sess}"
    prox = (f"http://{urllib.parse.quote(ben, safe='')}:"
            f"{urllib.parse.quote(PW, safe='')}@proxy.apify.com:8000")
    o = urllib.request.build_opener(
        urllib.request.ProxyHandler({"http": prox, "https": prox}),
        urllib.request.HTTPCookieProcessor())
    o.addheaders = [("accept", "text/html,application/json,*/*"),
                    ("accept-language", "hr-HR,hr;q=0.9"),
                    ("user-agent", UA)]
    return o

def hol(o, url, tmo=60):
    try:
        with o.open(url, timeout=tmo) as r:
            b = r.read(); c = r.status
    except urllib.error.HTTPError as e:
        b = e.read(); c = e.code
    except Exception as e:
        return None, str(e).encode()
    T["b"] += len(b)
    return c, b

modus = sys.argv[1] if len(sys.argv) > 1 else "oembed"

BEHAUPTET = ["svjetlanaceki", "mamazakon", "catecroatia", "mrki_wien",
             "donbosna3", "odjebi.uskokovima", "jelenaa0212"]

if modus == "oembed":
    o = op_fuer("HR", "v1")
    for h in BEHAUPTET:
        url = ("https://www.tiktok.com/oembed?url="
               + urllib.parse.quote(f"https://www.tiktok.com/@{h}", safe=""))
        c, b = hol(o, url)
        t = b.decode("utf-8", "replace")
        try:
            j = json.loads(t)
            print(f"@{h}: HTTP {c} author={j.get('author_name')!r} "
                  f"url={j.get('author_url')} titel={(j.get('title') or '')[:70]!r}")
        except Exception:
            print(f"@{h}: HTTP {c} kein JSON: {t[:150]!r}")
    print(f"Traffic {T['b']/1e6:.3f} MB")

elif modus == "profil":
    # Kann man aus der oeffentlichen Profilseite ein LAND ableiten?
    o = op_fuer("HR", "v2")
    for h in (sys.argv[2:] or ["mamazakon"]):
        c, b = hol(o, f"https://www.tiktok.com/@{h}", tmo=90)
        t = b.decode("utf-8", "replace")
        print(f"\n=== @{h}: HTTP {c}, {len(b)/1024:.0f} kB ===")
        if re.search(r"captcha|secsdk-captcha|verify_page|slide", t, re.I):
            print("  ACHTUNG: Captcha/Verify-Hinweis im HTML gefunden -> Abbruch")
            continue
        for feld in ("locationCreated", "\"region\"", "\"language\"", "\"ttSeller\"",
                     "followerCount", "\"signature\"", "\"nickname\"", "poiCountry",
                     "\"country\"", "createTime"):
            tr = re.findall(re.escape(feld) + r"\"?\s*:\s*(\"[^\"]{0,40}\"|-?\d+|\w+)", t)
            print(f"  {feld}: {len(tr)} Treffer, Beispiele {tr[:5]}")
    print(f"\nTraffic {T['b']/1e6:.3f} MB")

elif modus == "bks":
    d = json.load(open(os.path.join(BASIS, "wf_sk3_repro.json"), encoding="utf-8"))
    alle = d["alle"]
    # harte BKS-Woerter (bosnisch/kroatisch/serbisch), bewusst eng
    HART = ["dobro vece", "dobro veče", "dobar dan", "hvala", "volim", "ljubav", "srce",
            "zivot", "život", "pjesma", "pesma", "druzenje", "druženje", "bosna",
            "hercegovina", "srbija", "beograd", "sarajevo", "novi sad", "banja luka",
            "crna gora", "podgorica", "tuzla", "zenica", "mostar", "nis", "niš",
            "kragujevac", "jaran", "raja", "brate", "sestra", "majka", "moje",
            "narodna", "kafana", "sevdah", "bosanac", "srbin", "balkan", "ekipa",
            "podrska", "podrška", "hvala vam", "dobrodosli", "dobrodošli", "uzivo",
            "uživo", "poklon", "cao", "ćao", "ljudi", "dusa", "duša", "srecno",
            "srećno", "prijatelj", "porodica", "familija", "komsija", "komšija"]
    KYR = re.compile(r"[Ѐ-ӿ]")
    FLAG = {"BA": "\U0001F1E7\U0001F1E6", "RS": "\U0001F1F7\U0001F1F8",
            "ME": "\U0001F1F2\U0001F1EA", "HR": "\U0001F1ED\U0001F1F7",
            "SI": "\U0001F1F8\U0001F1EE", "AT": "\U0001F1E6\U0001F1F9",
            "DE": "\U0001F1E9\U0001F1EA", "CH": "\U0001F1E8\U0001F1ED"}
    mit_bio = 0; hart = []; kyr = []; flaggen = {}
    for u, v in alle.items():
        txt = " ".join([v.get("nick") or "", v.get("bio") or "", v.get("titel") or ""]).lower()
        if (v.get("bio") or "").strip(): mit_bio += 1
        if any(w in txt for w in HART): hart.append(u)
        if KYR.search(txt): kyr.append(u)
        for k, f in FLAG.items():
            if f in txt: flaggen.setdefault(k, []).append(u)
    print(f"Creator gesamt: {len(alle)}")
    print(f"mit nicht-leerer Bio: {mit_bio} ({mit_bio*100//len(alle)} %)")
    print(f"hartes BKS-Textsignal: {len(hart)} ({len(hart)*100//len(alle)} %) -> {hart}")
    print(f"kyrillisch: {len(kyr)} -> {kyr}")
    for k in sorted(flaggen):
        print(f"Flagge {k}: {len(flaggen[k])} -> {flaggen[k]}")
    print("\n-- Top nach Followern (mit Bio/Titel) --")
    for u, v in sorted(alle.items(), key=lambda x: -(x[1].get("fol") or 0))[:20]:
        print(f"  {u:24s} fol={v.get('fol'):>8} view={v.get('view'):>5} "
              f"nick={(v.get('nick') or '')[:22]!r} titel={(v.get('titel') or '')[:45]!r} "
              f"bio={(v.get('bio') or '')[:45]!r}")
