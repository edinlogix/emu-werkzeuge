import asyncio, json, sys, os, re
from playwright.async_api import async_playwright

PW = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "proxy_pw.txt")).read().strip()
OUT = os.path.dirname(os.path.abspath(__file__))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/127.0.0.6533.100 Safari/537.36")

COUNTRY = sys.argv[1] if len(sys.argv) > 1 else "HR"
TERM = sys.argv[2] if len(sys.argv) > 2 else "uzivo"
MODE = sys.argv[3] if len(sys.argv) > 3 else "live"   # live | general
SESS = "wf_lsd_" + re.sub(r"\W", "", COUNTRY + TERM + MODE)[:22]

bytes_seen = {"n": 0}
api_hits = []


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

        async def on_resp(resp):
            u = resp.url
            if "/api/search/" in u or "/api/recommend/" in u or "verify" in u.lower():
                e = {"url": u, "status": resp.status}
                try:
                    t = await resp.text()
                    bytes_seen["n"] += len(t)
                    e["len"] = len(t)
                    e["head"] = t[:1200]
                except Exception as ex:
                    e["err"] = str(ex)
                api_hits.append(e)
                print(f"[NET] {resp.status} len={e.get('len')} {u.split('?')[0]}")
        page.on("response", on_resp)

        path = "search/live" if MODE == "live" else "search"
        url = f"https://www.tiktok.com/{path}?q={TERM}"
        print(f"### {COUNTRY} | '{TERM}' | mode={MODE}")
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=60000)
        except Exception as e:
            print("GOTO ERR:", e)
        await page.wait_for_timeout(10000)

        # ---- visible captcha / verification detection (detect only, never solve) ----
        probe = await page.evaluate("""() => {
          const vis = el => { if(!el) return false; const r=el.getBoundingClientRect();
            const s=getComputedStyle(el);
            return r.width>40 && r.height>40 && s.visibility!=='hidden' && s.display!=='none' && s.opacity!=='0'; };
          const sels = ['#captcha_container','.captcha_verify_container','[id*="captcha"]',
                        '[class*="captcha"]','[class*="verify-bar"]','.secsdk-captcha-drag-wrapper',
                        '[data-e2e="verify-dialog"]'];
          let visCaptcha = [];
          for (const s of sels) for (const el of document.querySelectorAll(s))
            if (vis(el)) visCaptcha.push(s + ' :: ' + (el.innerText||'').slice(0,120));
          const bodyText = (document.body.innerText||'');
          return {
            visCaptcha,
            bodyTextLen: bodyText.length,
            bodyTextHead: bodyText.slice(0, 1200),
            userLinks: [...new Set([...document.querySelectorAll('a[href^="/@"]')]
                          .map(a=>a.getAttribute('href').slice(2).split('?')[0]))],
            liveHrefs: [...new Set([...document.querySelectorAll('a[href*="/live"]')]
                          .map(a=>a.getAttribute('href')))].slice(0,60),
            e2e: [...new Set([...document.querySelectorAll('[data-e2e]')]
                          .map(e=>e.getAttribute('data-e2e')))].slice(0,80)
          };
        }""")

        print("VISIBLE_CAPTCHA_ELEMENTS:", probe["visCaptcha"])
        print("BODY_TEXT_LEN:", probe["bodyTextLen"])
        print("BODY_TEXT_HEAD:\n", probe["bodyTextHead"][:900])
        print("USER_LINKS(", len(probe["userLinks"]), "):", probe["userLinks"][:40])
        print("LIVE_HREFS:", probe["liveHrefs"][:20])
        print("DATA_E2E:", probe["e2e"])
        print("API_BYTES:", bytes_seen["n"])

        with open(os.path.join(OUT, f"wf_lsd_{COUNTRY}_{MODE}_{re.sub(r'[^A-Za-z0-9]','_',TERM)}.json"),
                  "w", encoding="utf-8") as f:
            json.dump({"country": COUNTRY, "term": TERM, "mode": MODE,
                       "probe": probe, "api": api_hits}, f, ensure_ascii=False)
        await browser.close()

asyncio.run(main())
