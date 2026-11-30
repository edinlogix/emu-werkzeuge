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
COUNTRY = "HR"
HANDLES = sys.argv[1].split(",")

out_all = []


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True,
            proxy={"server": "http://proxy.apify.com:8000",
                   "username": f"groups-RESIDENTIAL,country-{COUNTRY},session-wf_skep_reg1",
                   "password": PW},
            args=["--disable-blink-features=AutomationControlled"])
        ctx = await b.new_context(locale="hr-HR", user_agent=UA,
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
        print("DOC", resp.status if resp else None)
        await pg.wait_for_timeout(2000)
        await ctx.unroute("**/*")

        async def route2(r):
            if r.request.resource_type in ("image", "media", "font", "stylesheet", "script"):
                await r.abort()
            else:
                await r.continue_()
        await ctx.route("**/*", route2)

        for h in HANDLES:
            res = await pg.evaluate("""async (h) => {
              const qs = new URLSearchParams({
                aid:'1988', app_language:'hr', app_name:'tiktok_web',
                browser_language:'hr-HR', browser_name:'Mozilla', browser_platform:'Win32',
                channel:'tiktok_web', device_platform:'web_pc', from_page:'user',
                uniqueId:h
              });
              try{
                const r = await fetch('/api/user/detail/?' + qs.toString(), {credentials:'include'});
                const t = await r.text();
                return {status:r.status, len:t.length, body:t.slice(0,4000)};
              }catch(e){ return {err:String(e)}; }
            }""", h)
            rec = {"handle": h, "http": res.get("status"), "len": res.get("len")}
            try:
                j = json.loads(res["body"])
                u = ((j.get("userInfo") or {}).get("user") or {})
                st = ((j.get("userInfo") or {}).get("stats") or {})
                rec.update({"statusCode": j.get("statusCode"),
                            "region": u.get("region"), "language": u.get("language"),
                            "nickname": u.get("nickname"),
                            "signature": (u.get("signature") or "")[:150],
                            "followers": st.get("followerCount"),
                            "videos": st.get("videoCount"),
                            "keys": sorted(u.keys())[:40] if u else None})
            except Exception as e:
                rec["parse_err"] = str(e)
                rec["raw"] = res.get("body", "")[:300]
            out_all.append(rec)
            print(f"{h:<26} http={rec.get('http')} sc={rec.get('statusCode')} "
                  f"REGION={rec.get('region')} lang={rec.get('language')} "
                  f"folw={rec.get('followers')} vids={rec.get('videos')} "
                  f"| {(rec.get('nickname') or '')[:22]:<22} | {(rec.get('signature') or '')[:60]}")
            await pg.wait_for_timeout(1800)

        with open(os.path.join(HERE, "wf_skep_region.json"), "w", encoding="utf-8") as f:
            json.dump(out_all, f, ensure_ascii=False, indent=1)
        await b.close()

asyncio.run(main())
