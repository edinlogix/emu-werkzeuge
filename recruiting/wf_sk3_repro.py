# wf_sk3_repro.py  -- SKEPTIKER-Reproduktion Route "feed-api-tiefe"
# Eigene Proxy-Sessions (Praefix wf_sk3_), rein urllib, kein Browser, kein Login.
# Aufruf: python wf_sk3_repro.py <phase>
import json, os, sys, time, urllib.request, urllib.parse, urllib.error, re

BASIS = os.path.dirname(os.path.abspath(__file__))
PW = open(os.path.join(BASIS, "proxy_pw.txt")).read().strip()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36")
TRAFFIC = {"b": 0}

def mach_opener(land, sess):
    ben = f"groups-RESIDENTIAL,country-{land},session-wf_sk3_{sess}"
    prox = (f"http://{urllib.parse.quote(ben, safe='')}:"
            f"{urllib.parse.quote(PW, safe='')}@proxy.apify.com:8000")
    op = urllib.request.build_opener(
        urllib.request.ProxyHandler({"http": prox, "https": prox}),
        urllib.request.HTTPCookieProcessor())
    op.addheaders = [("accept", "*/*"), ("accept-language", "hr-HR,hr;q=0.9"),
                     ("origin", "https://www.tiktok.com"),
                     ("referer", "https://www.tiktok.com/"), ("user-agent", UA)]
    return op

def hol(op, url, timeout=60, maxbytes=None):
    try:
        with op.open(url, timeout=timeout) as r:
            roh = r.read(maxbytes) if maxbytes else r.read()
            code = r.status
    except urllib.error.HTTPError as e:
        roh = e.read(); code = e.code
    except Exception as e:
        return None, f"EXC {type(e).__name__}: {e}"
    TRAFFIC["b"] += len(roh)
    return code, roh

def params(land, ch, mt="0", req_from="pc_web_suggested_host", lang="hr"):
    return {
        "aid": "1988", "app_language": lang, "app_name": "tiktok_web",
        "browser_language": "hr-HR", "browser_name": "Mozilla",
        "browser_online": "true", "browser_platform": "Win32",
        "browser_version": UA.replace("Mozilla/", ""), "channel": "tiktok_web",
        "channel_id": str(ch), "content_type": "0", "cookie_enabled": "true",
        "cpu_number": "6", "data_collection_enabled": "false",
        "device_id": "7675638793178187999", "device_platform": "web_pc",
        "device_type": "web_h264", "focus_state": "true", "from_page": "",
        "history_len": "2", "is_fullscreen": "false", "is_non_personalized": "0",
        "is_page_visible": "true", "max_time": str(mt), "os": "windows",
        "priority_region": "", "referer": "", "region": land,
        "req_from": req_from, "screen_height": "720", "screen_width": "1280",
        "tz_name": "Europe/Berlin", "user_is_login": "false",
        "webcast_language": lang,
    }

def feed(op, land, ch, seiten, label, lang="hr", req_from="pc_web_suggested_host"):
    gesehen, mt, zeilen = {}, "0", []
    for i in range(seiten):
        url = ("https://webcast.tiktok.com/webcast/feed/?"
               + urllib.parse.urlencode(params(land, ch, mt, req_from, lang)))
        code, roh = hol(op, url)
        if code is None:
            zeilen.append(f"{label} s{i}: FEHLER {roh}"); break
        if not roh:
            zeilen.append(f"{label} s{i}: HTTP {code} LEERER BODY (0 Bytes)"); break
        try:
            j = json.loads(roh.decode("utf-8", "replace"))
        except Exception:
            zeilen.append(f"{label} s{i}: HTTP {code} kein JSON: {roh[:150]!r}"); break
        data = j.get("data")
        if not isinstance(data, list):
            msg = j.get("message") or (data or {}).get("message") if isinstance(data, dict) else j.get("message")
            zeilen.append(f"{label} s{i}: HTTP {code} sc={j.get('status_code')} msg={msg} "
                          f"body={roh[:120]!r}")
            break
        ex = j.get("extra") or {}
        neu = 0
        for it in data:
            room = it.get("data") or {}
            o = room.get("owner") or {}
            u = o.get("display_id")
            if not u: continue
            if u not in gesehen:
                neu += 1
                gesehen[u] = {"nick": o.get("nickname"),
                              "bio": (o.get("bio_description") or "")[:200],
                              "fol": (o.get("follow_info") or {}).get("follower_count"),
                              "view": room.get("user_count"),
                              "titel": (room.get("title") or "")[:120]}
        zeilen.append(f"{label} s{i}: HTTP {code} sc={j.get('status_code')} rooms={len(data)} "
                      f"neu={neu} kb={len(roh)/1024:.0f} has_more={ex.get('has_more')} "
                      f"total={ex.get('total')} is_backup={ex.get('is_backup')}")
        mt = str(ex.get("max_time") or "0")
    for z in zeilen: print(z)
    return gesehen

# ---------- Phasen ----------
ph = sys.argv[1] if len(sys.argv) > 1 else "1"

if ph == "1":  # robots.txt beider Hosts + IP-Feststellung
    op = mach_opener("HR", "a1")
    c, r = hol(op, "https://api.apify.com/v2/browser-info")
    print("browser-info:", c, (r or b"")[:300].decode("utf-8", "replace"))
    for host in ("https://webcast.tiktok.com/robots.txt",
                 "https://www.tiktok.com/robots.txt"):
        c, r = hol(op, host)
        t = (r or b"").decode("utf-8", "replace")
        print(f"\n=== {host} -> HTTP {c}, {len(r or b'')} Bytes ===")
        print(t[:1500])
    print(f"\nTraffic bisher: {TRAFFIC['b']/1e6:.3f} MB")

elif ph == "2":  # Kernreproduktion HR ch86 + ch89, Disjunktheit
    op = mach_opener("HR", "a1")
    c, r = hol(op, "https://api.apify.com/v2/browser-info")
    ip = json.loads(r).get("clientIp") if c == 200 else "?"
    print("meine HR-IP:", ip)
    g86 = feed(op, "HR", 86, 4, "HR/86")
    print(f"-> ch86: {len(g86)} einzigartig")
    g89 = feed(op, "HR", 89, 4, "HR/89")
    print(f"-> ch89: {len(g89)} einzigartig")
    ueberlapp = set(g86) & set(g89)
    print(f"-> Overlap 86/89: {len(ueberlapp)} ({sorted(ueberlapp)[:10]})")
    alle = dict(g86); alle.update(g89)
    json.dump({"ip": ip, "ch86": g86, "ch89": g89, "alle": alle},
              open(os.path.join(BASIS, "wf_sk3_repro.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"gesamt einzigartig: {len(alle)} | Traffic {TRAFFIC['b']/1e6:.3f} MB")

elif ph == "3":  # Feldsuche: gibt es region/land/sprache irgendwo im Room-Objekt?
    op = mach_opener("HR", "a1")
    url = ("https://webcast.tiktok.com/webcast/feed/?"
           + urllib.parse.urlencode(params("HR", 86)))
    c, roh = hol(op, url)
    j = json.loads(roh.decode("utf-8", "replace"))
    room = j["data"][0]
    treffer = []
    def geh(o, pfad=""):
        if isinstance(o, dict):
            for k, v in o.items():
                p = f"{pfad}.{k}"
                if re.search(r"region|country|lang|locale|geo|city|nation|market|tz|zone",
                             k, re.I):
                    treffer.append((p, repr(v)[:160]))
                geh(v, p)
        elif isinstance(o, list):
            for i, v in enumerate(o[:3]):
                geh(v, f"{pfad}[{i}]")
    geh(room, "data[0]")
    print(f"Felder mit region/country/lang/geo im ERSTEN Room ({len(treffer)}):")
    for p, v in treffer: print(" ", p, "=", v)
    print("\nowner-Schluessel:", sorted((room.get("data") or {}).get("owner", {}).keys()))
    print("room-Schluessel:", sorted((room.get("data") or {}).keys()))
    # auch top-level extra
    print("extra:", json.dumps(j.get("extra"), ensure_ascii=False)[:400])
    print(f"Traffic {TRAFFIC['b']/1e6:.3f} MB")

elif ph == "4":  # Rate-Limit / Dauerlauf: 12 Aufrufe hintereinander, ohne Pause
    op = mach_opener("HR", "a2")
    c, r = hol(op, "https://api.apify.com/v2/browser-info")
    print("IP:", json.loads(r).get("clientIp") if c == 200 else "?")
    mt = "0"; ok = 0; gesehen = set()
    for i in range(12):
        url = ("https://webcast.tiktok.com/webcast/feed/?"
               + urllib.parse.urlencode(params("HR", 86, mt)))
        t0 = time.time()
        code, roh = hol(op, url)
        dt = time.time() - t0
        if code is None:
            print(f"{i:2d}: FEHLER {roh} ({dt:.1f}s)"); continue
        if not roh:
            print(f"{i:2d}: HTTP {code} LEER ({dt:.1f}s)"); continue
        txt = roh.decode("utf-8", "replace")
        cap = bool(re.search(r"captcha|verify|slide|secsdk", txt, re.I))
        try:
            j = json.loads(txt)
        except Exception:
            print(f"{i:2d}: HTTP {code} kein JSON captcha_wort={cap} {txt[:120]!r}"); continue
        d = j.get("data")
        n = len(d) if isinstance(d, list) else -1
        neu = 0
        if isinstance(d, list):
            for it in d:
                u = ((it.get("data") or {}).get("owner") or {}).get("display_id")
                if u and u not in gesehen: gesehen.add(u); neu += 1
        mt = str((j.get("extra") or {}).get("max_time") or "0")
        ok += 1
        print(f"{i:2d}: HTTP {code} sc={j.get('status_code')} rooms={n} neu={neu} "
              f"kb={len(roh)/1024:.0f} {dt:.1f}s captcha_wort={cap}")
    print(f"-> {ok}/12 erfolgreich, {len(gesehen)} einzigartig, "
          f"Traffic {TRAFFIC['b']/1e6:.3f} MB")

elif ph == "5":  # BA / RS / ME Gegenprobe
    for land in ("BA", "RS", "ME"):
        op = mach_opener(land, f"c_{land.lower()}")
        c, r = hol(op, "https://api.apify.com/v2/browser-info")
        ip = json.loads(r).get("clientIp") if c == 200 else "?"
        cc = json.loads(r).get("clientIpCountry") if c == 200 else "?"
        print(f"\n--- {land} IP={ip} ({cc}) ---")
        feed(op, land, 86, 1, f"{land}/86")
    print(f"Traffic {TRAFFIC['b']/1e6:.3f} MB")
