# wf_pub_probe.py -- Wie viel Tiefe liefern die OEFFENTLICHEN eulerstream.com-Seiten?
# Nur erlaubte Pfade (robots.txt: Disallow /dashboard/ /admin/ /api/). Kein Konto, kein API-Key.
# Hoechstens ~1 Anfrage/Sekunde.
import urllib.request, urllib.error, re, json, os, sys, time, hashlib, datetime, gzip, io

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
UA = ("EMU-Live-Agentur-Radar/1.0 (+https://emu-live-agentur.at; "
      "Kontakt: es@emu-live-agentur.at) Python-urllib")
PAUSE = 1.3
_letzte = [0.0]

# robots.txt-Disallow ist ein PFAD-PRAEFIX ab Wurzel: /api/ , /dashboard/ , /admin/ .
# /docs/api/... beginnt NICHT mit /api/ und ist erlaubt (steht sogar im Sitemap).
VERBOTEN = ("/api/", "/dashboard/", "/admin/")


def hole(url, speichern=None):
    pfad = re.sub(r"^https?://[^/]*", "", url) or "/"
    for v in VERBOTEN:
        if pfad.startswith(v):
            raise SystemExit(f"ABBRUCH: robots.txt verbietet Praefix {v} -> {url}")
    warte = PAUSE - (time.time() - _letzte[0])
    if warte > 0:
        time.sleep(warte)
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept-Language": "de,en;q=0.8",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            code, hdr, final = r.status, dict(r.headers), r.geturl()
    except urllib.error.HTTPError as e:
        raw = e.read() if hasattr(e, "read") else b""
        code, hdr, final = e.code, dict(e.headers or {}), url
    except Exception as e:
        _letzte[0] = time.time()
        return {"url": url, "code": None, "fehler": type(e).__name__ + ": " + str(e)[:120],
                "bytes": 0, "text": ""}
    _letzte[0] = time.time()
    txt = raw.decode("utf-8", errors="replace")
    if speichern:
        with open(os.path.join(BASIS, speichern), "w", encoding="utf-8") as f:
            f.write(txt)
    return {"url": url, "final": final, "code": code, "bytes": len(raw),
            "ms": int((time.time() - t0) * 1000), "text": txt,
            "ctype": hdr.get("Content-Type", ""), "cache": hdr.get("X-Nextjs-Cache", ""),
            "age": hdr.get("Age", ""), "date": hdr.get("Date", "")}


RSC_RE = re.compile(r'self\.__next_f\.push\(\[1,\s*"(.*?)"\]\)', re.S)
ROW_RE = re.compile(
    r'\{"rank":(\d+),"numericId":"(\d+)","uniqueId":"([\w\.\-]+)","nickname":"(.*?)"'
    r'.*?"score":(\d+).*?"region":"(\w+)","followerCount":(\d+)\}')


def rsc(html):
    chunks = RSC_RE.findall(html)
    return "".join(chunks).encode("utf-8", "replace").decode("unicode_escape", errors="replace")


def parse(html):
    roh = rsc(html)
    out = []
    for m in ROW_RE.finditer(roh):
        rang, nid, handle, nick, score, region, follower = m.groups()
        out.append({"rang": int(rang), "username": handle, "nickname": nick,
                    "diamanten": int(score), "follower": int(follower),
                    "region": region, "tiktok_id": nid})
    out.sort(key=lambda x: x["rang"])
    return out, roh


def fp(rows):
    s = "|".join(f"{r['rang']}:{r['username']}:{r['diamanten']}" for r in rows)
    return hashlib.sha1(s.encode()).hexdigest()[:12]
