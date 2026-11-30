# wf_feedapi_probe.py
# Phase B1: Struktur-Probe. Leichte Landeseite (robots.txt) auf tiktok.com,
# dann eigene fetch()-Aufrufe an webcast/feed ohne Signatur-Parameter.
# Ziel: Antwortstruktur verstehen + pruefen ob eine billige Landeseite genuegt.

import asyncio, json, os, datetime
from playwright.async_api import async_playwright

BASIS = os.path.dirname(os.path.abspath(__file__))
PW = open(os.path.join(BASIS, "proxy_pw.txt")).read().strip()
LAND = os.environ.get("WF_LAND", "HR")
SESSION = os.environ.get("WF_SESSION", "wf_feedapi_b1")
LANDING = os.environ.get("WF_LANDING", "https://www.tiktok.com/robots.txt")

BASE = {
    "aid": "1988", "app_language": "hr", "app_name": "tiktok_web",
    "browser_language": "hr-HR", "browser_name": "Mozilla", "browser_online": "true",
    "browser_platform": "Win32",
    "browser_version": "5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
    "channel": "tiktok_web", "cookie_enabled": "true", "cpu_number": "6",
    "data_collection_enabled": "false", "device_id": "7675638793178187286",
    "device_platform": "web_pc", "device_type": "web_h264", "focus_state": "true",
    "from_page": "", "history_len": "2", "is_fullscreen": "false",
    "is_non_personalized": "0", "is_page_visible": "true", "os": "windows",
    "priority_region": "", "referer": "", "region": LAND,
    "screen_height": "720", "screen_width": "1280", "tz_name": "Europe/Berlin",
    "user_is_login": "false", "webcast_language": "hr",
}

JS = """
async (jobs) => {
  const out = [];
  for (const job of jobs) {
    const qs = new URLSearchParams(job.params);
    const url = 'https://webcast.tiktok.com' + job.path + '?' + qs.toString();
    const t0 = performance.now();
    try {
      const r = await fetch(url, {credentials:'include'});
      const txt = await r.text();
      let j=null; try { j = JSON.parse(txt); } catch(e) {}
      const rec = {name: job.name, http: r.status, bytes: txt.length,
                   ms: Math.round(performance.now()-t0)};
      if (j) {
        rec.top_keys = Object.keys(j);
        rec.status_code = j.status_code;
        rec.message = j.message || (j.data && j.data.message) || null;
        rec.data_typ = Array.isArray(j.data) ? 'array' : typeof j.data;
        if (Array.isArray(j.data)) {
          rec.rooms = j.data.length;
          rec.item_keys = j.data.length ? Object.keys(j.data[0]) : [];
          rec.owner_keys = (j.data.length && j.data[0].owner) ? Object.keys(j.data[0].owner) : [];
          rec.namen = j.data.map(d => d.owner && d.owner.display_id).filter(Boolean);
        } else if (j.data && typeof j.data === 'object') {
          rec.data_keys = Object.keys(j.data);
          rec.data_probe = JSON.stringify(j.data).slice(0, 900);
        }
        if (j.extra) rec.extra = j.extra;
      } else {
        rec.roh = txt.slice(0, 400);
      }
      out.push(rec);
    } catch(e) { out.push({name: job.name, fehler: String(e)}); }
  }
  return out;
}
"""


async def main():
    jobs = [
        {"name": "drawer_tabs", "path": "/webcast/feed/drawer_tabs/",
         "params": dict(BASE, scene="0")},
        {"name": "feed_ch8_livefeed", "path": "/webcast/feed/",
         "params": dict(BASE, channel_id="8", req_from="pc_web_live_feed_refresh")},
        {"name": "feed_ch86_suggested", "path": "/webcast/feed/",
         "params": dict(BASE, channel_id="86", req_from="pc_web_suggested_host",
                        max_time="0", content_type="0")},
    ]

    res = {"land": LAND, "landing": LANDING,
           "zeit": datetime.datetime.now().isoformat(timespec="seconds")}
    bytes_total = {"n": 0}

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            proxy={"server": "http://proxy.apify.com:8000",
                   "username": f"groups-RESIDENTIAL,country-{LAND},session-{SESSION}",
                   "password": PW})
        ctx = await browser.new_context(
            locale="hr-HR", viewport={"width": 1280, "height": 720},
            user_agent=BASE["browser_version"].replace("5.0 (", "Mozilla/5.0 ("))
        async def rt(route):
            if route.request.resource_type in ("image", "media", "font"):
                await route.abort()
            else:
                await route.continue_()
        await ctx.route("**/*", rt)
        page = await ctx.new_page()

        def on_resp(r):
            try:
                bytes_total["n"] += int(r.headers.get("content-length", 0) or 0)
            except Exception:
                pass
        page.on("response", on_resp)

        await page.goto(LANDING, wait_until="domcontentloaded", timeout=90000)
        await page.wait_for_timeout(1500)
        res["landing_bytes_headers"] = bytes_total["n"]
        cookies = await ctx.cookies()
        res["cookies_gesetzt"] = [c["name"] for c in cookies]

        res["ergebnisse"] = await page.evaluate(JS, jobs)
        res["proxy_bytes_gesamt_headers"] = bytes_total["n"]
        await browser.close()

    with open(os.path.join(BASIS, "wf_probe.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1)[:7000])


asyncio.run(main())
