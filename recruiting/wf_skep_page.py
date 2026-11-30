import asyncio, json, os, sys
from playwright.async_api import async_playwright
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
PW = open(os.path.join(HERE, "proxy_pw.txt")).read().strip()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/127.0.0.6533.100 Safari/537.36")
COUNTRY = sys.argv[1] if len(sys.argv) > 1 else "HR"
TERM = sys.argv[2] if len(sys.argv) > 2 else "live"
OFFSETS = [int(x) for x in (sys.argv[3].split(",") if len(sys.argv) > 3 else ["0", "20", "40"])]

log = []


def parse(txt):
    ids = []
    try:
        j = json.loads(txt)
    except Exception:
        return None, ids, None, None, None
    nil = (j.get("search_nil_info") or {}).get("search_nil_item")
    for it in (j.get("data") or []):
        raw = (it.get("live_info") or {}).get("raw_data")
        if not raw:
            continue
        try:
            rd = json.loads(raw) if isinstance(raw, str) else raw
        except Exception:
            continue
        o = rd.get("owner") or {}
        if o.get("display_id"):
            ids.append(o["display_id"])
    return j.get("status_code"), ids, nil, j.get("has_more"), j.get("cursor")


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True,
            proxy={"server": "http://proxy.apify.com:8000",
                   "username": f"groups-RESIDENTIAL,country-{COUNTRY},session-wf_skep_pg_{COUNTRY}",
                   "password": PW},
            args=["--disable-blink-features=AutomationControlled"])
        ctx = await b.new_context(locale="en-US", user_agent=UA,
                                 viewport={"width": 1280, "height": 900})

        async def route(r):
            if r.request.resource_type in ("image", "media", "font", "stylesheet", "script",
                                           "xhr", "fetch", "websocket", "other"):
                await r.abort()
            else:
                await r.continue_()
        await ctx.route("**/*", route)
        pg = await ctx.new_page()
        resp = await pg.goto("https://www.tiktok.com/live", wait_until="domcontentloaded", timeout=60000)
        print(f"[{COUNTRY}] DOC {resp.status if resp else None}")
        await pg.wait_for_timeout(2000)
        await ctx.unroute("**/*")

        async def route2(r):
            if r.request.resource_type in ("image", "media", "font", "stylesheet", "script"):
                await r.abort()
            else:
                await r.continue_()
        await ctx.route("**/*", route2)

        allids = []
        for off in OFFSETS:
            out = await pg.evaluate("""async (a) => {
              const qs = new URLSearchParams({
                aid:'1988', app_language:'en', app_name:'tiktok_web',
                browser_language:'en-US', browser_name:'Mozilla', browser_platform:'Win32',
                channel:'tiktok_web', device_platform:'web_pc', from_page:'search',
                keyword: a.kw, offset:String(a.off), count:'20',
                root_referer:'https://www.tiktok.com/'
              });
              const r = await fetch('/api/search/live/full/?' + qs.toString(), {credentials:'include'});
              const t = await r.text();
              return {status:r.status, len:t.length, body:t};
            }""", {"kw": TERM, "off": off})
            sc, ids, nil, hm, cur = parse(out["body"])
            new = [i for i in ids if i not in allids]
            print(f"[{COUNTRY}] {TERM!r} offset={off} http={out['status']} len={out['len']} "
                  f"sc={sc} nil={nil} has_more={hm} cursor={cur} n={len(ids)} NEW={len(new)}")
            print(f"      ids={ids}")
            allids += new
            log.append({"offset": off, "http": out["status"], "len": out["len"], "nil": nil,
                        "has_more": hm, "cursor": cur, "ids": ids, "new": new})
            await pg.wait_for_timeout(2500)
        print(f"[{COUNTRY}] TOTAL_UNIQUE={len(allids)}")
        with open(os.path.join(HERE, f"wf_skep_page_{COUNTRY}_{TERM}.json"), "w", encoding="utf-8") as f:
            json.dump({"country": COUNTRY, "term": TERM, "log": log, "unique": allids},
                      f, ensure_ascii=False, indent=1)
        await b.close()

asyncio.run(main())
