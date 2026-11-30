# wf_alt_probe.py - Route "Alternative Zugangspunkte" (Read-only Diagnose)
# Aufruf: python wf_alt_probe.py <LAND> <desktop|mobile> [scrolls] [tag]
# Bricht bei Captcha/Verifizierung SOFORT ab (keine Umgehung).

import asyncio, json, re, sys, os, datetime
from playwright.async_api import async_playwright

LAND = sys.argv[1].upper()
MODUS = (sys.argv[2] if len(sys.argv) > 2 else "desktop").lower()
SCROLLS = int(sys.argv[3]) if len(sys.argv) > 3 else 2
TAG = sys.argv[4] if len(sys.argv) > 4 else "x"

BASIS = os.path.dirname(os.path.abspath(__file__))
PW = open(os.path.join(BASIS, "proxy_pw.txt")).read().strip()

SPRACHEN = {"BA": "hr-HR", "RS": "sr-RS", "HR": "hr-HR", "ME": "sr-ME",
            "MK": "mk-MK", "AL": "sq-AL", "SI": "sl-SI", "BG": "bg-BG",
            "DE": "de-DE", "AT": "de-AT", "GB": "en-GB"}

UA_DESK = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
           "(KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36")
UA_MOB = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) "
          "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1")

ALT_PFADE = ["/live/discover", "/discover/live", "/explore", "/live?enter_from=discover"]
if os.environ.get("NOALT"): ALT_PFADE = []


async def main():
    ergebnis = {"land": LAND, "modus": MODUS, "tag": TAG,
                "zeit": datetime.datetime.now().isoformat(timespec="seconds"),
                "feed_calls": [], "alt_pfade": {}, "captcha": False,
                "dom_user": [], "api_user": [], "seiten_status": None,
                "seiten_text_probe": ""}
    verbrauch = {"bytes": 0, "anfragen": 0}

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, proxy={
            "server": "http://proxy.apify.com:8000",
            "username": f"groups-RESIDENTIAL,country-{LAND},session-wf_alt_{LAND.lower()}_{TAG}",
            "password": PW})

        kwargs = dict(locale=SPRACHEN.get(LAND, "en-US"))
        if MODUS == "mobile":
            kwargs.update(user_agent=UA_MOB, viewport={"width": 390, "height": 844},
                          is_mobile=True, has_touch=True, device_scale_factor=3)
        else:
            kwargs.update(user_agent=UA_DESK, viewport={"width": 1280, "height": 900})
        kontext = await browser.new_context(**kwargs)

        async def filter_route(route):
            if route.request.resource_type in ("image", "media", "font"):
                await route.abort()
            else:
                await route.continue_()
        await kontext.route("**/*", filter_route)

        seite = await kontext.new_page()

        async def on_resp(r):
            verbrauch["anfragen"] += 1
            try:
                n = int(r.headers.get("content-length", 0) or 0)
            except Exception:
                n = 0
            verbrauch["bytes"] += n
            if n > 60000:
                verbrauch.setdefault("gross", []).append([n, r.url[:110]])
            if "webcast" in r.url:
                ergebnis.setdefault("webcast_all", []).append([r.status, r.url[:150]])
            if "/webcast/feed" in r.url:
                eintrag = {"status": r.status, "raeume": None, "msg": None}
                try:
                    js = await r.json()
                    daten = js.get("data") or []
                    eintrag["raeume"] = len(daten) if isinstance(daten, list) else "n/a"
                    eintrag["msg"] = js.get("status_message") or js.get("message")
                    eintrag["extra_code"] = (js.get("extra") or {}).get("error_code") \
                        if isinstance(js.get("extra"), dict) else None
                    if isinstance(daten, list):
                        for d in daten:
                            o = (d.get("owner") or (d.get("data") or {}).get("owner") or {})
                            d = d.get("data") if isinstance(d.get("data"), dict) else d
                            if o.get("display_id"):
                                ergebnis["api_user"].append({
                                    "u": o.get("display_id"),
                                    "nick": o.get("nickname"),
                                    "bio": (o.get("bio_description") or "")[:120],
                                    "foll": ((o.get("follow_info") or {}).get("follower_count")),
                                    "viewer": d.get("user_count")})
                except Exception as e:
                    eintrag["msg"] = f"kein-json:{type(e).__name__}"
                ergebnis["feed_calls"].append(eintrag)
        seite.on("response", lambda r: asyncio.create_task(on_resp(r)))
        seite.on("requestfailed", lambda rq: ergebnis.setdefault("fehlgeschlagen", []).append(
            [rq.failure, rq.url[:150]]) if "webcast" in rq.url or "tiktok.com/api" in rq.url else None)

        try:
            resp = await seite.goto("https://www.tiktok.com/live",
                                    wait_until="domcontentloaded", timeout=90000)
            ergebnis["seiten_status"] = resp.status if resp else None
        except Exception as e:
            ergebnis["seiten_status"] = f"fehler:{type(e).__name__}"

        await seite.wait_for_timeout(12000)

        inhalt = await seite.content()
        if re.search(r'captcha-verify-container|securityCheck|verify_bar|tiktok-verify', inhalt, re.I):
            ergebnis["captcha"] = True
            print(json.dumps(ergebnis))
            await browser.close()
            return

        for _ in range(SCROLLS):
            await seite.mouse.wheel(0, 2500)
            await seite.wait_for_timeout(2500)

        try:
            ergebnis["dom_user"] = await seite.evaluate("""() => {
                const s = new Set();
                document.querySelectorAll('a[href*="/live"]').forEach(a => {
                    const m = a.href.match(/@([\\w\\.\\-]+)\\/live/);
                    if (m) s.add(m[1]);
                });
                return Array.from(s);
            }""")
            txt = await seite.evaluate("() => (document.body.innerText||'').slice(0,400)")
            ergebnis["seiten_text_probe"] = txt.replace("\n", " | ")
        except Exception as e:
            ergebnis["dom_user"] = [f"fehler:{type(e).__name__}"]

        # m.tiktok.com pruefen (nur Status/Redirect, billig)
        for u in ["https://m.tiktok.com/live", "https://m.tiktok.com/"]:
            try:
                r = await seite.request.get(u, max_redirects=0, timeout=45000)
                b = await r.text()
                ergebnis["alt_pfade"][u] = {"status": r.status,
                    "location": r.headers.get("location"), "laenge": len(b),
                    "hat_live_links": len(re.findall(r'@[\w\.\-]+/live', b)),
                    "captcha_hinweis": bool(re.search(r'captcha-verify|securityCheck', b, re.I))}
            except Exception as e:
                ergebnis["alt_pfade"][u] = {"fehler": type(e).__name__}

        # Alternative Einstiegs-URLs: nur HTTP-Status + Laenge (billig)
        for pfad in ALT_PFADE:
            try:
                r = await seite.request.get("https://www.tiktok.com" + pfad,
                                            max_redirects=0, timeout=45000)
                body = await r.text()
                ergebnis["alt_pfade"][pfad] = {
                    "status": r.status,
                    "location": r.headers.get("location"),
                    "laenge": len(body),
                    "hat_live_links": len(re.findall(r'@[\w\.\-]+/live', body)),
                    "captcha_hinweis": bool(re.search(r'captcha-verify|securityCheck', body, re.I))}
            except Exception as e:
                ergebnis["alt_pfade"][pfad] = {"fehler": f"{type(e).__name__}"}

        await browser.close()

    ergebnis["proxy_mb_geschaetzt"] = round(verbrauch["bytes"] / 1e6, 2)
    ergebnis["proxy_anfragen"] = verbrauch["anfragen"]
    ergebnis["gross"] = sorted(verbrauch.get("gross", []), reverse=True)[:8]
    ziel = os.path.join(BASIS, f"wf_probe_{LAND}_{MODUS}_{TAG}.json")
    with open(ziel, "w", encoding="utf-8") as f:
        json.dump(ergebnis, f, ensure_ascii=False, indent=1)
    kurz = {k: ergebnis[k] for k in ("land", "modus", "seiten_status", "captcha",
                                     "feed_calls", "proxy_mb_geschaetzt")}
    kurz["dom_anzahl"] = len(ergebnis["dom_user"])
    kurz["api_anzahl"] = len(ergebnis["api_user"])
    kurz["alt_pfade"] = ergebnis["alt_pfade"]
    kurz["text"] = ergebnis["seiten_text_probe"][:200]
    kurz["webcast_all"] = ergebnis.get("webcast_all", [])[:12]
    kurz["fehlgeschlagen"] = ergebnis.get("fehlgeschlagen", [])[:8]
    print(json.dumps(kurz))


asyncio.run(main())
