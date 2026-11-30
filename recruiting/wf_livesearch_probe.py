import asyncio, json, sys, os, re
from playwright.async_api import async_playwright

PW = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "proxy_pw.txt")).read().strip()
OUT = os.path.dirname(os.path.abspath(__file__))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/127.0.0.6533.100 Safari/537.36")

COUNTRY = sys.argv[1] if len(sys.argv) > 1 else "HR"
TERM = sys.argv[2] if len(sys.argv) > 2 else "uzivo"
SESS = "wf_ls_" + re.sub(r"\W", "", COUNTRY + TERM)[:20]

traffic = {"bytes": 0}
api_hits = []


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            proxy={"server": "http://proxy.apify.com:8000",
                   "username": f"groups-RESIDENTIAL,country-{COUNTRY},session-{SESS}",
                   "password": PW},
            args=["--disable-blink-features=AutomationControlled"],
        )
        ctx = await browser.new_context(
            locale="hr-HR", user_agent=UA, viewport={"width": 1280, "height": 900},
            timezone_id="Europe/Zagreb",
        )

        async def route(r):
            if r.request.resource_type in ("image", "media", "font", "stylesheet"):
                await r.abort()
            else:
                await r.continue_()
        await ctx.route("**/*", route)

        page = await ctx.new_page()

        async def on_resp(resp):
            u = resp.url
            try:
                hdrs = await resp.all_headers()
                traffic["bytes"] += int(hdrs.get("content-length", 0) or 0)
            except Exception:
                pass
            if "/api/search/" in u or "search/item_list" in u or "search/general" in u:
                entry = {"url": u, "status": resp.status, "body": None}
                try:
                    txt = await resp.text()
                    traffic["bytes"] += len(txt)
                    entry["len"] = len(txt)
                    entry["body"] = txt[:400000]
                except Exception as e:
                    entry["err"] = str(e)
                api_hits.append(entry)
                print(f"[API] {resp.status} len={entry.get('len')} {u[:160]}")

        page.on("response", on_resp)

        url = f"https://www.tiktok.com/search/live?q={TERM}"
        print(f"### {COUNTRY} / '{TERM}' -> {url}")
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=60000)
        except Exception as e:
            print("GOTO ERR:", e)
        await page.wait_for_timeout(9000)
        # gentle scroll to trigger one more page of results
        try:
            await page.mouse.wheel(0, 4000)
            await page.wait_for_timeout(4000)
            await page.mouse.wheel(0, 4000)
            await page.wait_for_timeout(4000)
        except Exception:
            pass

        html = await page.content()
        traffic["bytes"] += len(html)
        title = await page.title()
        low = html.lower()
        captcha = any(k in low for k in ["captcha", "verify to continue", "secsdk-captcha",
                                         "slide to verify", "tiktok-verify"])
        login_wall = any(k in low for k in ["log in to tiktok", "prijavite se", "log in to see",
                                            "sign up for tiktok"])
        # collect @handles from links
        handles = sorted(set(re.findall(r'href="/@([A-Za-z0-9._]{2,24})"', html)))
        # LIVE markers
        live_markers = low.count("live-room") + low.count("/live?") + low.count('"islive"')

        print("TITLE:", title)
        print("CAPTCHA_DETECTED:", captcha)
        print("LOGIN_WALL_TEXT:", login_wall)
        print("HANDLES_IN_DOM:", len(handles), handles[:40])
        print("LIVE_MARKERS:", live_markers)
        print("HTML_LEN:", len(html))
        print("API_CALLS_SEEN:", len(api_hits))
        print("APPROX_BYTES:", traffic["bytes"])

        with open(os.path.join(OUT, f"wf_ls_{COUNTRY}_{re.sub(r'\\W','_',TERM)}.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"country": COUNTRY, "term": TERM, "title": title, "captcha": captcha,
                       "login_wall": login_wall, "handles": handles,
                       "live_markers": live_markers, "html_len": len(html),
                       "bytes": traffic["bytes"], "api": api_hits}, f, ensure_ascii=False)
        await browser.close()

asyncio.run(main())
