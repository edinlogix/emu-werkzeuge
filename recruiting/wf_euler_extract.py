import asyncio, json, sys, re
from playwright.async_api import async_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PW = open(r"C:\Apps\YR2T2\emu-recruiting\proxy_pw.txt").read().strip()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")

TARGETS = [("euler_BA", "https://www.eulerstream.com/leaderboards/country/ba"),
           ("euler_RS", "https://www.eulerstream.com/leaderboards/country/rs"),
           ("euler_ME", "https://www.eulerstream.com/leaderboards/country/me")]
BLOCK = ("image", "media", "font", "imageset")


async def main():
    out = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, proxy={
            "server": "http://proxy.apify.com:8000",
            "username": "groups-RESIDENTIAL,country-DE,session-wf_ranksites2",
            "password": PW})
        ctx = await browser.new_context(locale="de-DE", user_agent=UA,
                                        viewport={"width": 1366, "height": 1400})

        async def route(r):
            if r.request.resource_type in BLOCK:
                await r.abort()
            else:
                await r.continue_()
        await ctx.route("**/*", route)
        page = await ctx.new_page()
        reqs = []
        page.on("request", lambda r: reqs.append(r.url))

        for name, url in TARGETS:
            reqs.clear()
            rec = {"url": url}
            resp = await page.goto(url, wait_until="domcontentloaded", timeout=60000)
            rec["status"] = resp.status if resp else None
            await page.wait_for_timeout(6000)
            # scroll to bottom to trigger any lazy loading
            for _ in range(4):
                await page.evaluate("window.scrollBy(0, document.body.scrollHeight)")
                await page.wait_for_timeout(1500)
            body = await page.evaluate("document.body.innerText")
            # structured parse: lines "rank | name | @handle | diamonds | $earn"
            rows = re.findall(
                r"(\d{1,3})\s*\n+\s*([^\n]{0,60})\n+\s*@([A-Za-z0-9_.]{2,24})\s*\n+\s*([\d.,]+K?M?)\s*\n*\$?([\d.,]+K?M?)?",
                body)
            rec["rows"] = [{"rank": r[0], "name": r[1].strip(), "handle": r[2],
                            "diamonds": r[3], "usd": r[4]} for r in rows]
            hs = []
            for h in re.findall(r"@([A-Za-z0-9_.]{2,24})", body):
                if h not in hs:
                    hs.append(h)
            rec["all_handles"] = hs
            rec["n_handles"] = len(hs)
            rec["requests_api"] = sorted({u for u in reqs if "/api/" in u})[:15]
            rec["requests_all_hosts"] = sorted({u.split("/")[2] for u in reqs})
            low = body.lower()
            rec["botwall"] = [k for k in ["verify you are human", "just a moment",
                                          "checking your browser", "unusual traffic"] if k in low]
            rec["body_tail"] = body[-700:]
            out[name] = rec
            print("###", name, rec["status"], "handles:", rec["n_handles"],
                  "rows:", len(rec["rows"]), "botwall:", rec["botwall"])
            print("   api reqs:", rec["requests_api"])
        await browser.close()
    with open(r"C:\Apps\YR2T2\emu-recruiting\wf_euler_out.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


asyncio.run(main())
