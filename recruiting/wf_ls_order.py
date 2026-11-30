import asyncio, json, os, sys
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PW = open(os.path.join(HERE, "proxy_pw.txt")).read().strip()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/127.0.0.6533.100 Safari/537.36")
COUNTRY = sys.argv[1] if len(sys.argv) > 1 else "HR"
# deliberately reordered: previously-empty terms go FIRST
ORDER = ["beograd", "srbija", "narodna", "live", "uzivo", "sarajevo", "bosna", "muzika"]

log = []


def count_rooms(txt):
    ids = []
    try:
        j = json.loads(txt)
    except Exception:
        return None, ids
    d = j.get("data")
    if d is None:
        return None, ids
    for it in d:
        raw = (it.get("live_info") or {}).get("raw_data")
        if not raw:
            continue
        try:
            rd = json.loads(raw) if isinstance(raw, str) else raw
        except Exception:
            continue
        o = rd.get("owner") or {}
        if o.get("display_id"):
            ids.append((o["display_id"], rd.get("status"), rd.get("user_count"),
                        (o.get("follow_info") or {}).get("follower_count")))
    return len(d), ids


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True,
            proxy={"server": "http://proxy.apify.com:8000",
                   "username": f"groups-RESIDENTIAL,country-{COUNTRY},session-wf_lso_{COUNTRY}",
                   "password": PW},
            args=["--disable-blink-features=AutomationControlled"])
        ctx = await b.new_context(locale="hr-HR", user_agent=UA,
                                 viewport={"width": 1280, "height": 900},
                                 timezone_id="Europe/Zagreb")

        async def route(r):
            if r.request.resource_type in ("image", "media", "font", "stylesheet"):
                await r.abort()
            else:
                await r.continue_()
        await ctx.route("**/*", route)
        pg = await ctx.new_page()
        await pg.goto("https://www.tiktok.com/live", wait_until="domcontentloaded", timeout=60000)
        await pg.wait_for_timeout(6000)

        for i, term in enumerate(ORDER):
            out = await pg.evaluate("""async (kw) => {
              const qs = new URLSearchParams({
                aid:'1988', app_language:'hr', app_name:'tiktok_web',
                browser_language:'hr-HR', browser_name:'Mozilla', browser_platform:'Win32',
                channel:'tiktok_web', device_platform:'web_pc', from_page:'search',
                keyword: kw, offset:'0', count:'20',
                root_referer:'https://www.tiktok.com/'
              });
              const r = await fetch('/api/search/live/full/?' + qs.toString(), {credentials:'include'});
              const t = await r.text();
              return {status:r.status, len:t.length, body:t};
            }""", term)
            n, ids = count_rooms(out["body"])
            print(f"\n[{i+1}] {term!r} http={out['status']} len={out['len']} data_items={n} parsed={len(ids)}")
            if out["len"] < 1200:
                print("   FULL BODY:", out["body"])
            for x in ids[:12]:
                print("    ->", x)
            log.append({"i": i, "term": term, "status": out["status"], "len": out["len"],
                        "data_items": n, "ids": ids,
                        "body_if_short": out["body"] if out["len"] < 1200 else None})
            await pg.wait_for_timeout(6000)

        with open(os.path.join(HERE, f"wf_ls_order_{COUNTRY}.json"), "w", encoding="utf-8") as f:
            json.dump(log, f, ensure_ascii=False, indent=1)
        await b.close()

    print("\n===== ORDER TEST SUMMARY =====")
    for e in log:
        print(f"{e['i']+1}. {e['term']:<10} len={e['len']:<7} items={e['data_items']} creators={len(e['ids'])}")

asyncio.run(main())
