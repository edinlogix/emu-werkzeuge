# wf_feedapi_deep.py
# Phase C: Wie tief geht max_time-Paginierung (Saettigung)? Welche Kanaele
# liefern eigene Pools? Und bringt ein NEUER Proxy-Session (neue IP) mehr
# neue Creator als weiterblaettern?
#
# Ausgabe: wf_deep.json + wf_deep_creators.json

import asyncio, json, os, datetime
from playwright.async_api import async_playwright

BASIS = os.path.dirname(os.path.abspath(__file__))
PW = open(os.path.join(BASIS, "proxy_pw.txt")).read().strip()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36")

BASE = {
    "aid": "1988", "app_language": "hr", "app_name": "tiktok_web",
    "browser_language": "hr-HR", "browser_name": "Mozilla", "browser_online": "true",
    "browser_platform": "Win32", "browser_version": UA.replace("Mozilla/", ""),
    "channel": "tiktok_web", "cookie_enabled": "true", "cpu_number": "6",
    "data_collection_enabled": "false", "device_platform": "web_pc",
    "device_type": "web_h264", "focus_state": "true", "from_page": "",
    "history_len": "2", "is_fullscreen": "false", "is_non_personalized": "0",
    "is_page_visible": "true", "os": "windows", "priority_region": "", "referer": "",
    "region": "HR", "screen_height": "720", "screen_width": "1280",
    "tz_name": "Europe/Berlin", "user_is_login": "false", "webcast_language": "hr",
    "max_time": "0", "content_type": "0",
}

JS = r"""
async (jobs) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const out = [];
  for (const job of jobs) {
    let maxTime = "0";
    const seiten = [];
    for (let i = 0; i < job.seiten; i++) {
      const pr = Object.assign({}, job.params);
      if (i > 0) pr.max_time = String(maxTime);
      const qs = new URLSearchParams(pr);
      let rec = {seite: i};
      try {
        const r = await fetch('https://webcast.tiktok.com/webcast/feed/?' + qs.toString(),
                              {credentials: 'include'});
        const txt = await r.text();
        rec.http = r.status; rec.bytes = txt.length;
        let j = null; try { j = JSON.parse(txt); } catch(e) {}
        if (!j) { rec.roh = txt.slice(0,150); seiten.push(rec); break; }
        rec.status_code = j.status_code;
        if (j.extra) { rec.has_more = j.extra.has_more; rec.max_time = j.extra.max_time;
                       rec.is_backup = j.extra.is_backup; }
        if (!Array.isArray(j.data)) { rec.rooms = 0;
          rec.fehlermeldung = (j.data && j.data.message) || null; seiten.push(rec); break; }
        rec.rooms = j.data.length;
        rec.creators = j.data.map(it => {
          const room = it.data || {}, o = room.owner || {};
          return {u: o.display_id || null, n: o.nickname || null,
                  b: (o.bio_description || '').slice(0,160),
                  f: (o.follow_info && o.follow_info.follower_count) || null,
                  v: room.user_count || null, t: (room.title || '').slice(0,90),
                  tax: room.taxonomy_tag_info || null,
                  lbl: room.feed_room_label ? JSON.stringify(room.feed_room_label).slice(0,120) : null};
        });
        if (j.extra && j.extra.max_time) maxTime = j.extra.max_time;
      } catch(e) { rec.fehler = String(e); }
      seiten.push(rec);
      await sleep(600);
    }
    out.push({name: job.name, seiten: seiten});
  }
  return out;
}
"""


async def lauf(session, jobs, dev_id):
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            proxy={"server": "http://proxy.apify.com:8000",
                   "username": f"groups-RESIDENTIAL,country-HR,session-{session}",
                   "password": PW})
        ctx = await browser.new_context(locale="hr-HR",
                                        viewport={"width": 1280, "height": 720},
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
            ip = await page.evaluate(
                "async()=>{const r=await fetch('https://api.apify.com/v2/browser-info');"
                "const j=await r.json(); return j.clientIp || null;}")
        except Exception:
            pass
        page.set_default_timeout(0)
        for j in jobs:
            j["params"]["device_id"] = dev_id
        res = await page.evaluate(JS, jobs)
        await browser.close()
    return {"session": session, "ip": ip, "ergebnisse": res}


def mk(name, seiten, **abw):
    p = dict(BASE)
    p.update({k: str(v) for k, v in abw.items()})
    return {"name": name, "seiten": seiten, "params": p}


async def main():
    alles = []
    # Lauf 1: Tiefe auf ch86 + ch89 + Game-Feed
    alles.append(await lauf("wf_deep_s1", [
        mk("tief_ch86", 12, channel_id=86, req_from="pc_web_suggested_host"),
        mk("tief_ch89", 10, channel_id=89, req_from="pc_web_suggested_host"),
        mk("tief_game", 5, channel_id=86, req_from="pc_web_game_feed_refresh"),
    ], "7675638793178187286"))
    # Lauf 2 + 3: neue Proxy-Session = neue IP, gleiche Parameter, nur 4 Seiten
    for s, dev in [("wf_deep_s2", "7675638793178187111"),
                   ("wf_deep_s3", "7675638793178187222")]:
        alles.append(await lauf(s, [
            mk("neueip_ch86", 4, channel_id=86, req_from="pc_web_suggested_host"),
        ], dev))

    out = {"zeit": datetime.datetime.now().isoformat(timespec="seconds"), "laeufe": alles}
    with open(os.path.join(BASIS, "wf_deep.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    alle = {}
    gb = 0
    for lz in alles:
        print(f"\n### session={lz['session']} ip={lz['ip']}")
        for e in lz["ergebnisse"]:
            print(f" -- {e['name']}")
            for s in e["seiten"]:
                ns = [c["u"] for c in s.get("creators", []) if c["u"]]
                neu = [x for x in ns if x not in alle]
                for c in s.get("creators", []):
                    if c["u"]:
                        alle.setdefault(c["u"], c)
                gb += s.get("bytes", 0)
                print(f"    seite {s['seite']:>2} rooms={s.get('rooms')} neu={len(neu):>2} "
                      f"kb={s.get('bytes',0)/1024:.0f} has_more={s.get('has_more')} "
                      f"sc={s.get('status_code')} {s.get('fehlermeldung') or ''}")
    print(f"\nGESAMT fetch {gb/1e6:.2f} MB, einzigartige Creator gesamt {len(alle)}")
    with open(os.path.join(BASIS, "wf_deep_creators.json"), "w", encoding="utf-8") as f:
        json.dump(alle, f, ensure_ascii=False, indent=1)


asyncio.run(main())
