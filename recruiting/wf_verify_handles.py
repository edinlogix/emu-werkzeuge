import asyncio, json, re, sys
from playwright.async_api import async_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PW = open(r"C:\Apps\YR2T2\emu-recruiting\proxy_pw.txt").read().strip()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")
HANDLES = ["mirnel.live.new", "zovimesanaaa", "leatokalic_"]
BLOCK = ("image", "media", "font", "imageset")


async def main():
    out = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, proxy={
            "server": "http://proxy.apify.com:8000",
            "username": "groups-RESIDENTIAL,country-HR,session-wf_ranksites_v1",
            "password": PW})
        ctx = await browser.new_context(locale="hr-HR", user_agent=UA,
                                        viewport={"width": 1366, "height": 900})

        async def route(r):
            if r.request.resource_type in BLOCK:
                await r.abort()
            else:
                await r.continue_()
        await ctx.route("**/*", route)
        page = await ctx.new_page()

        for h in HANDLES:
            rec = {}
            try:
                resp = await page.goto(f"https://www.tiktok.com/@{h}",
                                       wait_until="domcontentloaded", timeout=60000)
                rec["status"] = resp.status if resp else None
                await page.wait_for_timeout(5000)
                body = await page.evaluate("document.body.innerText")
                low = body.lower()
                rec["captcha_or_verify"] = [k for k in
                    ["verify to continue", "captcha", "security check",
                     "drag the slider", "log in to tiktok"] if k in low]
                rec["not_found"] = ("couldn't find this account" in low
                                    or "couldn't find that account" in low)
                html = await page.content()
                m = re.search(r'"followerCount":(\d+)', html)
                mf = re.search(r'"followingCount":(\d+)', html)
                mh = re.search(r'"heartCount":(\d+)', html)
                mn = re.search(r'"nickname":"([^"]{0,60})"', html)
                rec["followerCount"] = int(m.group(1)) if m else None
                rec["followingCount"] = int(mf.group(1)) if mf else None
                rec["heartCount"] = int(mh.group(1)) if mh else None
                rec["nickname"] = mn.group(1) if mn else None
                rec["body_head"] = body[:220].replace("\n", " | ")
            except Exception as e:
                rec["error"] = repr(e)[:200]
            out[h] = rec
            print("###", h, rec.get("status"), "followers:", rec.get("followerCount"),
                  "nick:", rec.get("nickname"), "notfound:", rec.get("not_found"),
                  "captcha:", rec.get("captcha_or_verify"))
        await browser.close()
    with open(r"C:\Apps\YR2T2\emu-recruiting\wf_verify_out.json", "w",
              encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


asyncio.run(main())
