# wf_feedapi_laender.py
# Phase D: Ist der Feed-Pool laenderspezifisch? Gleiche Parameter, andere
# Proxy-Laender (SI, DE). Wie viele Creator sind NEU gegenueber dem HR-Pool?
import asyncio, json, os, datetime
from playwright.async_api import async_playwright

BASIS = os.path.dirname(os.path.abspath(__file__))
PW = open(os.path.join(BASIS, "proxy_pw.txt")).read().strip()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36")

BASE = {
    "aid": "1988", "app_name": "tiktok_web", "browser_name": "Mozilla",
    "browser_online": "true", "browser_platform": "Win32",
    "browser_version": UA.replace("Mozilla/", ""), "channel": "tiktok_web",
    "cookie_enabled": "true", "cpu_number": "6", "data_collection_enabled": "false",
    "device_id": "7675638793178187286", "device_platform": "web_pc",
    "device_type": "web_h264", "focus_state": "true", "from_page": "",
    "history_len": "2", "is_fullscreen": "false", "is_non_personalized": "0",
    "is_page_visible": "true", "os": "windows", "priority_region": "", "referer": "",
    "screen_height": "720", "screen_width": "1280", "user_is_login": "false",
    "max_time": "0", "content_type": "0",
}
JS = open(os.path.join(BASIS, "wf_js_feed.txt"), encoding="utf-8").read()


async def lauf(land, locale, lang, tz, jobs_spec):
    p_base = dict(BASE, app_language=lang, webcast_language=lang,
                  browser_language=locale, tz_name=tz, region=land)
    jobs = [{"name": n, "seiten": s, "params": dict(p_base, **{k: str(v) for k, v in a.items()})}
            for n, s, a in jobs_spec]
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            proxy={"server": "http://proxy.apify.com:8000",
                   "username": f"groups-RESIDENTIAL,country-{land},session-wf_land_{land.lower()}",
                   "password": PW})
        ctx = await browser.new_context(locale=locale, viewport={"width": 1280, "height": 720},
                                        user_agent=UA)
        async def rt(route):
            if route.request.resource_type in ("image", "media", "font"):
                await route.abort()
            else:
                await route.continue_()
        await ctx.route("**/*", rt)
        page = await ctx.new_page()
        await page.goto("https://www.tiktok.com/robots.txt",
                        wait_until="domcontentloaded", timeout=90000)
        ip = None
        try:
            ip = await page.evaluate("async()=>{const r=await fetch("
                "'https://api.apify.com/v2/browser-info');const j=await r.json();"
                "return j.clientIp||null;}")
        except Exception:
            pass
        page.set_default_timeout(0)
        res = await page.evaluate(JS, jobs)
        await browser.close()
    return {"land": land, "ip": ip, "ergebnisse": res}


async def main():
    hr_pool = set()
    for d in ("wf_creators.json", "wf_deep_creators.json"):
        pfad = os.path.join(BASIS, d)
        if os.path.exists(pfad):
            hr_pool |= set(json.load(open(pfad, encoding="utf-8")).keys())
    print("HR-Pool bekannt:", len(hr_pool))

    spec = [("ch86", 3, {"channel_id": 86, "req_from": "pc_web_suggested_host"}),
            ("ch89", 3, {"channel_id": 89, "req_from": "pc_web_suggested_host"})]
    laeufe = []
    for land, loc, lang, tz in [("SI", "sl-SI", "sl", "Europe/Ljubljana"),
                                ("DE", "de-DE", "de", "Europe/Berlin")]:
        r = await lauf(land, loc, lang, tz, spec)
        laeufe.append(r)
        neu = {}
        gb = 0
        print(f"\n### {land} ip={r['ip']}")
        for e in r["ergebnisse"]:
            for s in e["seiten"]:
                gb += s.get("bytes", 0)
                ns = [c for c in s.get("creators", []) if c["u"]]
                nn = [c for c in ns if c["u"] not in hr_pool and c["u"] not in neu]
                for c in nn:
                    neu[c["u"]] = c
                print(f"  {e['name']} seite {s['seite']} rooms={s.get('rooms')} "
                      f"neu_vs_HR={len(nn)} kb={s.get('bytes',0)/1024:.0f} sc={s.get('status_code')}")
        print(f"  -> {land}: {len(neu)} Creator NEU gegenueber HR-Pool, {gb/1e6:.2f} MB")
        r["neu_vs_hr"] = neu
    json.dump({"zeit": datetime.datetime.now().isoformat(timespec="seconds"), "laeufe": laeufe},
              open(os.path.join(BASIS, "wf_laender.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


asyncio.run(main())
