# wf_feedapi_matrix.py
# Phase B2: Feed-API ausschoepfen. Eine leichte Landeseite auf tiktok.com,
# danach eigene fetch()-Aufrufe (ohne Signaturparameter) im Seitenkontext.
# Testet: Paginierung (max_time/offset/count), channel_id, req_from,
# Sprache/Zeitzone, Rotation. Misst Bytes + einzigartige Creator.
#
# Ausgabe: wf_matrix.json

import asyncio, json, os, datetime
from playwright.async_api import async_playwright

BASIS = os.path.dirname(os.path.abspath(__file__))
PW = open(os.path.join(BASIS, "proxy_pw.txt")).read().strip()
LAND = os.environ.get("WF_LAND", "HR")
SESSION = os.environ.get("WF_SESSION", "wf_feedapi_m1")
ROTATE = os.environ.get("WF_ROTATE", "1") == "1"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36")

BASE = {
    "aid": "1988", "app_language": "hr", "app_name": "tiktok_web",
    "browser_language": "hr-HR", "browser_name": "Mozilla", "browser_online": "true",
    "browser_platform": "Win32", "browser_version": UA.replace("Mozilla/", ""),
    "channel": "tiktok_web", "cookie_enabled": "true", "cpu_number": "6",
    "data_collection_enabled": "false", "device_id": "7675638793178187286",
    "device_platform": "web_pc", "device_type": "web_h264", "focus_state": "true",
    "from_page": "", "history_len": "2", "is_fullscreen": "false",
    "is_non_personalized": "0", "is_page_visible": "true", "os": "windows",
    "priority_region": "", "referer": "", "region": LAND,
    "screen_height": "720", "screen_width": "1280", "tz_name": "Europe/Berlin",
    "user_is_login": "false", "webcast_language": "hr",
    "max_time": "0", "content_type": "0",
}

JS = r"""
async (jobs) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const out = [];
  for (const job of jobs) {
    if (job.warte) { await sleep(job.warte); }
    let maxTime = job.params.max_time || "0";
    const seiten = [];
    const runden = job.seiten || 1;
    for (let i = 0; i < runden; i++) {
      const pr = Object.assign({}, job.params);
      if (job.paginiere && i > 0) pr.max_time = String(maxTime);
      if (job.paginiere && i > 0 && job.offset_step) pr.offset = String(i * job.offset_step);
      const qs = new URLSearchParams(pr);
      const url = 'https://webcast.tiktok.com/webcast/feed/?' + qs.toString();
      const t0 = performance.now();
      let rec = {seite: i, gesendet_max_time: pr.max_time, offset: pr.offset || null};
      try {
        const r = await fetch(url, {credentials: 'include'});
        const txt = await r.text();
        rec.http = r.status; rec.bytes = txt.length;
        rec.ms = Math.round(performance.now() - t0);
        let j = null; try { j = JSON.parse(txt); } catch(e) {}
        if (!j) { rec.roh = txt.slice(0, 200); seiten.push(rec); break; }
        rec.status_code = j.status_code;
        if (j.extra) { rec.has_more = j.extra.has_more; rec.max_time = j.extra.max_time;
                       rec.total = j.extra.total; rec.is_backup = j.extra.is_backup; }
        if (!Array.isArray(j.data)) {
          rec.fehlermeldung = (j.data && j.data.message) || j.message || null;
          rec.rooms = 0; seiten.push(rec); break;
        }
        rec.rooms = j.data.length;
        const cr = [];
        for (const it of j.data) {
          const room = it.data || {};
          const o = room.owner || {};
          if (i === 0 && job.dump_keys && cr.length === 0) {
            rec.room_keys = Object.keys(room);
            rec.owner_keys = Object.keys(o);
          }
          cr.push({
            u: o.display_id || null,
            n: o.nickname || null,
            b: (o.bio_description || '').slice(0, 160),
            f: (o.follow_info && o.follow_info.follower_count) || null,
            v: room.user_count || null,
            t: (room.title || '').slice(0, 90),
            lang: room.owner_user_language || room.language || o.language || null,
            reg: room.region || o.region || null,
          });
        }
        rec.creators = cr;
        if (j.extra && j.extra.max_time) maxTime = j.extra.max_time;
      } catch(e) { rec.fehler = String(e); }
      seiten.push(rec);
      await sleep(700);
    }
    out.push({name: job.name, params_abweichung: job.abw || {}, seiten: seiten});
  }
  return out;
}
"""


def job(name, seiten=1, paginiere=False, offset_step=None, warte=0, **abw):
    p = dict(BASE)
    p.update({k: str(v) for k, v in abw.items()})
    return {"name": name, "params": p, "seiten": seiten, "paginiere": paginiere,
            "offset_step": offset_step, "warte": warte, "abw": abw,
            "dump_keys": name == "A_pag_ch86"}


async def main():
    jobs = []
    # A) Paginierung ueber max_time, Kanal 86 (suggested host)
    jobs.append(job("A_pag_ch86", seiten=6, paginiere=True,
                    channel_id=86, req_from="pc_web_suggested_host"))
    # A2) Paginierung mit zusaetzlichem offset
    jobs.append(job("A_pag_offset", seiten=4, paginiere=True, offset_step=20,
                    channel_id=86, req_from="pc_web_suggested_host"))
    # A3) count/limit erhoehen
    jobs.append(job("A_count50", channel_id=86, req_from="pc_web_suggested_host", count=50))
    jobs.append(job("A_limit50", channel_id=86, req_from="pc_web_suggested_host", limit=50))

    # B) Kanaele
    for cid in [0, 1, 8, 9, 10, 87, 88, 89, 100, 1111006]:
        jobs.append(job(f"B_ch{cid}", channel_id=cid, req_from="pc_web_suggested_host"))

    # C) req_from-Varianten auf Kanal 86 / 87
    for rf in ["pc_web_live_feed_refresh", "pc_web_game_feed_refresh",
               "live_mt_pc_web_rec_tab_refresh", "pc_web_feed_load_more"]:
        jobs.append(job(f"C_{rf}", channel_id=86, req_from=rf))
    jobs.append(job("C_ch87_rectab", channel_id=87, req_from="live_mt_pc_web_rec_tab_refresh"))

    # D) Sprache / Zeitzone / region
    jobs.append(job("D_bs_sarajevo", channel_id=86, req_from="pc_web_suggested_host",
                    app_language="bs", webcast_language="bs", browser_language="bs-BA",
                    tz_name="Europe/Sarajevo", region="BA", priority_region="BA"))
    jobs.append(job("D_sr_belgrade", channel_id=86, req_from="pc_web_suggested_host",
                    app_language="sr", webcast_language="sr", browser_language="sr-RS",
                    tz_name="Europe/Belgrade", region="RS", priority_region="RS"))
    jobs.append(job("D_en_us", channel_id=86, req_from="pc_web_suggested_host",
                    app_language="en", webcast_language="en", browser_language="en-US",
                    tz_name="America/New_York", region="US", priority_region="US"))
    jobs.append(job("D_hr_zagreb", channel_id=86, req_from="pc_web_suggested_host",
                    tz_name="Europe/Zagreb", priority_region="HR"))

    # E) Rotation: identischer Aufruf sofort + nach 120 s
    jobs.append(job("E_rot_t0", channel_id=86, req_from="pc_web_suggested_host"))
    if ROTATE:
        jobs.append(job("E_rot_t120", warte=120000, channel_id=86,
                        req_from="pc_web_suggested_host"))

    res = {"land": LAND, "session": SESSION,
           "zeit": datetime.datetime.now().isoformat(timespec="seconds")}
    hdr_bytes = {"n": 0}

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            proxy={"server": "http://proxy.apify.com:8000",
                   "username": f"groups-RESIDENTIAL,country-{LAND},session-{SESSION}",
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
        page.on("response", lambda r: hdr_bytes.__setitem__(
            "n", hdr_bytes["n"] + int(r.headers.get("content-length", 0) or 0)))

        await page.goto("https://www.tiktok.com/robots.txt",
                        wait_until="domcontentloaded", timeout=90000)
        await page.wait_for_timeout(1200)

        page.set_default_timeout(0)
        res["ergebnisse"] = await page.evaluate(JS, jobs)
        await browser.close()

    with open(os.path.join(BASIS, "wf_matrix.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)

    # Kurzauswertung
    gesamt_bytes = 0
    alle = {}
    print(f"{'job':32} {'seiten':>6} {'rooms':>6} {'neu':>5} {'KB':>7} status")
    for e in res["ergebnisse"]:
        rooms = sum(s.get("rooms", 0) for s in e["seiten"])
        b = sum(s.get("bytes", 0) for s in e["seiten"])
        gesamt_bytes += b
        neu = 0
        for s in e["seiten"]:
            for c in s.get("creators", []):
                if c["u"] and c["u"] not in alle:
                    alle[c["u"]] = c
                    neu += 1
        st = ",".join(str(s.get("status_code")) for s in e["seiten"])
        fm = next((s.get("fehlermeldung") for s in e["seiten"] if s.get("fehlermeldung")), "")
        print(f"{e['name']:32} {len(e['seiten']):>6} {rooms:>6} {neu:>5} {b/1024:>7.0f} {st} {fm}")
    print(f"\nGESAMT bytes fetch: {gesamt_bytes/1e6:.2f} MB, einzigartige Creator: {len(alle)}")
    with open(os.path.join(BASIS, "wf_creators.json"), "w", encoding="utf-8") as f:
        json.dump(alle, f, ensure_ascii=False, indent=1)


asyncio.run(main())
