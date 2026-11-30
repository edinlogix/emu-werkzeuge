import asyncio, json, sys, re, io
from playwright.async_api import async_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PW = open(r"C:\Apps\YR2T2\emu-recruiting\proxy_pw.txt").read().strip()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")

TARGETS = [
    ("tik.tools_RS", "https://tik.tools/ranking/serbia"),
    ("tik.tools_BA", "https://tik.tools/ranking/bosnia-and-herzegovina"),
    ("tik.tools_ME", "https://tik.tools/ranking/montenegro"),
    ("euler_RS", "https://www.eulerstream.com/leaderboards/country/rs"),
    ("euler_BA", "https://www.eulerstream.com/leaderboards/country/ba"),
]

BLOCK = ("image", "media", "font", "imageset")
bytes_seen = [0]


async def main():
    out = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, proxy={
            "server": "http://proxy.apify.com:8000",
            "username": "groups-RESIDENTIAL,country-DE,session-wf_ranksites1",
            "password": PW})
        ctx = await browser.new_context(locale="de-DE", user_agent=UA,
                                        viewport={"width": 1366, "height": 900})

        async def route(r):
            if r.request.resource_type in BLOCK:
                await r.abort()
            else:
                await r.continue_()
        await ctx.route("**/*", route)

        page = await ctx.new_page()

        async def on_resp(resp):
            try:
                bytes_seen[0] += int(resp.headers.get("content-length", 0) or 0)
            except Exception:
                pass
        page.on("response", on_resp)

        for name, url in TARGETS:
            rec = {"url": url}
            try:
                resp = await page.goto(url, wait_until="domcontentloaded", timeout=60000)
                rec["status"] = resp.status if resp else None
                await page.wait_for_timeout(7000)
                title = await page.title()
                rec["title"] = title
                body = await page.evaluate("document.body.innerText")
                rec["body_len"] = len(body)
                low = body.lower()
                rec["botwall_markers"] = [k for k in
                    ["verify you are human", "just a moment", "checking your browser",
                     "enable javascript and cookies", "unusual traffic", "press and hold",
                     "cf-challenge", "are you a robot"] if k in low]
                # collect handles from links to tiktok or internal creator links
                handles = await page.evaluate("""() => {
                    const s = new Set();
                    document.querySelectorAll('a[href]').forEach(a=>{
                      const m = a.href.match(/tiktok\\.com\\/@([A-Za-z0-9_.]{2,24})/);
                      if(m) s.add(m[1]);
                      const m2 = a.href.match(/\\/(?:creator|user|profile|u)\\/@?([A-Za-z0-9_.]{2,24})/);
                      if(m2) s.add(m2[1]);
                    });
                    return [...s];
                }""")
                rec["handles_from_links"] = handles[:40]
                text_handles = re.findall(r"@([A-Za-z0-9_.]{2,24})", body)
                seen = []
                for h in text_handles:
                    if h not in seen:
                        seen.append(h)
                rec["handles_from_text"] = seen[:40]
                rec["body_head"] = body[:900]
            except Exception as e:
                rec["error"] = repr(e)[:300]
            out[name] = rec
            print("###", name, rec.get("status"), "botwall:", rec.get("botwall_markers"),
                  "handles_links:", len(rec.get("handles_from_links", [])),
                  "handles_text:", len(rec.get("handles_from_text", [])))

        await browser.close()
    out["_approx_bytes"] = bytes_seen[0]
    with open(r"C:\Apps\YR2T2\emu-recruiting\wf_rank_sites_out.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("approx content-length bytes:", bytes_seen[0])


asyncio.run(main())
