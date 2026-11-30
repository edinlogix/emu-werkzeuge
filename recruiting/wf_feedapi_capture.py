# wf_feedapi_capture.py
# Phase A: Echten Feed-Aufruf auf HR-IP abfangen, Parameter lesen,
# und pruefen ob derselbe Aufruf OHNE Signatur-Parameter (X-Bogus/X-Gnarly/
# X-Dynosaur) ebenfalls 200 liefert. Kein Login, kein Captcha-Loesen.
#
# Ausgabe: wf_capture.json  (URL, Params, Zaehlungen, Bytes)

import asyncio, json, os, re, urllib.parse, datetime

BASIS = os.path.dirname(os.path.abspath(__file__))
PW = open(os.path.join(BASIS, "proxy_pw.txt")).read().strip()
LAND = "HR"
SESSION = "wf_feedapi_a"

from playwright.async_api import async_playwright

BYTES = {"total": 0}


async def main():
    out = {"land": LAND, "zeit": datetime.datetime.now().isoformat(timespec="seconds")}
    feed_calls = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            proxy={"server": "http://proxy.apify.com:8000",
                   "username": f"groups-RESIDENTIAL,country-{LAND},session-{SESSION}",
                   "password": PW},
        )
        ctx = await browser.new_context(
            locale="hr-HR",
            viewport={"width": 1280, "height": 720},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
        )

        async def filter_route(route):
            if route.request.resource_type in ("image", "media", "font"):
                await route.abort()
            else:
                await route.continue_()
        await ctx.route("**/*", filter_route)

        page = await ctx.new_page()

        async def on_resp(resp):
            try:
                cl = int(resp.headers.get("content-length", 0) or 0)
            except Exception:
                cl = 0
            BYTES["total"] += cl
            if "webcast/feed" in resp.url:
                feed_calls.append({"url": resp.url, "status": resp.status})
        page.on("response", lambda r: asyncio.ensure_future(on_resp(r)))

        await page.goto("https://www.tiktok.com/live",
                        wait_until="domcontentloaded", timeout=90000)
        await page.wait_for_timeout(9000)

        html = await page.content()
        if re.search(r"captcha-verify-container|securityCheck|verify-bar", html):
            out["abbruch"] = "captcha/verification erkannt -> Abbruch"
            print(json.dumps(out, ensure_ascii=False))
            await browser.close()
            return

        out["feed_calls_der_seite"] = feed_calls

        if feed_calls:
            u = urllib.parse.urlparse(feed_calls[0]["url"])
            params = dict(urllib.parse.parse_qsl(u.query, keep_blank_values=True))
            out["params_original"] = {k: (v[:40] + "..." if len(v) > 40 else v)
                                      for k, v in params.items()}
            # Vollstaendige Params fuer Phase B speichern
            with open(os.path.join(BASIS, "wf_params.json"), "w", encoding="utf-8") as f:
                json.dump(params, f, ensure_ascii=False, indent=1)

        # --- Test: eigener fetch OHNE Signatur-Parameter ---
        js = """
        async (params) => {
          const drop = ['X-Bogus','X-Gnarly','X-Dynosaur','_signature','X-Argus','X-Ladon'];
          const res = {};
          // A) ohne Signaturen, msToken behalten
          const p1 = new URLSearchParams();
          for (const [k,v] of Object.entries(params)) if (!drop.includes(k)) p1.set(k,v);
          // B) minimal: nur Kernparameter
          const keep = ['aid','app_language','app_name','browser_language','browser_name',
            'browser_online','browser_platform','browser_version','channel','channel_id',
            'cookie_enabled','device_id','device_platform','device_type','os','region',
            'req_from','screen_height','screen_width','tz_name','webcast_language',
            'user_is_login','is_non_personalized'];
          const p2 = new URLSearchParams();
          for (const k of keep) if (params[k] !== undefined) p2.set(k, params[k]);

          for (const [name, qs] of [['ohne_signatur', p1], ['minimal', p2]]) {
            try {
              const r = await fetch('https://webcast.tiktok.com/webcast/feed/?' + qs.toString(),
                                    {credentials:'include'});
              const t = await r.text();
              let j = null; try { j = JSON.parse(t); } catch(e) {}
              const rooms = (j && j.data) ? j.data.length : 0;
              const names = [];
              if (j && j.data) for (const d of j.data)
                 if (d.owner && d.owner.display_id) names.push(d.owner.display_id);
              res[name] = {http: r.status, bytes: t.length, status_code: j? j.status_code : null,
                           rooms: rooms, beispiel: names.slice(0,5),
                           extra: j && j.extra ? {has_more: j.extra.has_more,
                                 max_time: j.extra.max_time, total: j.extra.total} : null,
                           roh: (rooms===0 ? t.slice(0,300) : null)};
            } catch(e) { res[name] = {fehler: String(e)}; }
          }
          return res;
        }
        """
        params = {}
        if feed_calls:
            u = urllib.parse.urlparse(feed_calls[0]["url"])
            params = dict(urllib.parse.parse_qsl(u.query, keep_blank_values=True))
        out["eigene_fetches"] = await page.evaluate(js, params)

        out["proxy_bytes_content_length"] = BYTES["total"]
        await browser.close()

    with open(os.path.join(BASIS, "wf_capture.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1)[:6000])


asyncio.run(main())
