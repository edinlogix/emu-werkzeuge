import asyncio, json, sys, os, re
from playwright.async_api import async_playwright

PW = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "proxy_pw.txt")).read().strip()
OUT = os.path.dirname(os.path.abspath(__file__))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/127.0.0.6533.100 Safari/537.36")

COUNTRY = sys.argv[1] if len(sys.argv) > 1 else "HR"
TERMS = sys.argv[2].split(",") if len(sys.argv) > 2 else ["uzivo"]
SESS = "wf_lsapi_" + COUNTRY

results = {}


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            proxy={"server": "http://proxy.apify.com:8000",
                   "username": f"groups-RESIDENTIAL,country-{COUNTRY},session-{SESS}",
                   "password": PW},
            args=["--disable-blink-features=AutomationControlled"])
        ctx = await browser.new_context(locale="hr-HR", user_agent=UA,
                                       viewport={"width": 1280, "height": 900},
                                       timezone_id="Europe/Zagreb")

        async def route(r):
            if r.request.resource_type in ("image", "media", "font", "stylesheet"):
                await r.abort()
            else:
                await r.continue_()
        await ctx.route("**/*", route)
        page = await ctx.new_page()

        # land on the guest LIVE feed (known to work) to obtain msToken/webid cookies
        try:
            await page.goto("https://www.tiktok.com/live", wait_until="domcontentloaded", timeout=60000)
        except Exception as e:
            print("GOTO ERR:", e)
        await page.wait_for_timeout(7000)
        cookies = {c["name"]: 1 for c in await ctx.cookies()}
        print("COOKIES:", sorted(cookies.keys()))

        # try the documented-ish guest search endpoints from within the tiktok.com origin
        ENDPOINTS = [
            "/api/search/live/full/",
            "/api/search/general/full/",
            "/api/search/item/full/",
            "/api/search/user/full/",
        ]
        for term in TERMS:
            results[term] = {}
            for ep in ENDPOINTS:
                out = await page.evaluate("""async ([ep, kw]) => {
                  const qs = new URLSearchParams({
                    aid:'1988', app_language:'hr', app_name:'tiktok_web',
                    browser_language:'hr-HR', browser_name:'Mozilla', browser_platform:'Win32',
                    channel:'tiktok_web', device_platform:'web_pc',
                    from_page:'search', keyword: kw, offset:'0', count:'20',
                    region:'RS', priority_region:'', root_referer:'https://www.tiktok.com/',
                    web_search_code:'{"tiktok":{"client_params_x":{"search_engine":{"ies_mt_user_live_video_card_use_libra":1}},"search_server":{}}}'
                  });
                  try {
                    const r = await fetch(ep + '?' + qs.toString(), {credentials:'include'});
                    const t = await r.text();
                    return {status:r.status, len:t.length, head:t.slice(0,3000)};
                  } catch(e) { return {err:String(e)}; }
                }""", [ep, term])
                results[term][ep] = out
                print(f"[{term}] {ep} -> status={out.get('status')} len={out.get('len')} err={out.get('err')}")
                if out.get("head"):
                    print("   HEAD:", out["head"][:300].replace("\n", " "))
                await page.wait_for_timeout(1500)

        with open(os.path.join(OUT, f"wf_lsapi_{COUNTRY}.json"), "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False)
        await browser.close()

asyncio.run(main())
