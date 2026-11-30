import asyncio, json, os, sys
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PW = open(os.path.join(HERE, "proxy_pw.txt")).read().strip()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/127.0.0.6533.100 Safari/537.36")
COUNTRY = sys.argv[1] if len(sys.argv) > 1 else "BA"
TERMS = sys.argv[2].split(",") if len(sys.argv) > 2 else ["live", "uzivo", "bosna", "muzika", "narodno"]

bytes_used = {"n": 0}
log = []


def parse(txt):
    ids = []
    try:
        j = json.loads(txt)
    except Exception:
        return None, ids, None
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
            ids.append({"id": o["display_id"], "nick": o.get("nickname"),
                        "bio": (o.get("bio_description") or "")[:120],
                        "st": rd.get("status"), "view": rd.get("user_count"),
                        "folw": (o.get("follow_info") or {}).get("follower_count"),
                        "title": (rd.get("title") or "")[:90]})
    return j.get("status_code"), ids, nil


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True,
            proxy={"server": "http://proxy.apify.com:8000",
                   "username": f"groups-RESIDENTIAL,country-{COUNTRY},session-wf_lsba_{COUNTRY}",
                   "password": PW},
            args=["--disable-blink-features=AutomationControlled"])
        ctx = await b.new_context(locale="bs-BA", user_agent=UA,
                                 viewport={"width": 1280, "height": 900},
                                 timezone_id="Europe/Sarajevo")

        # aggressive blocking: we only need the HTML document + our own fetch calls
        async def route(r):
            if r.request.resource_type in ("image", "media", "font", "stylesheet", "script",
                                           "xhr", "fetch", "websocket", "other"):
                await r.abort()
            else:
                await r.continue_()
        await ctx.route("**/*", route)
        pg = await ctx.new_page()
        try:
            resp = await pg.goto("https://www.tiktok.com/live", wait_until="domcontentloaded", timeout=60000)
            print("DOC STATUS:", resp.status if resp else None)
        except Exception as e:
            print("GOTO ERR:", e)
        await pg.wait_for_timeout(2500)
        ck = [c["name"] for c in await ctx.cookies()]
        print("COOKIES:", sorted(ck))
        # unblock so our fetch() can leave the page
        await ctx.unroute("**/*")

        async def route2(r):
            if r.request.resource_type in ("image", "media", "font", "stylesheet", "script"):
                await r.abort()
            else:
                await r.continue_()
        await ctx.route("**/*", route2)

        for term in TERMS:
            out = await pg.evaluate("""async (kw) => {
              const qs = new URLSearchParams({
                aid:'1988', app_language:'bs', app_name:'tiktok_web',
                browser_language:'bs-BA', browser_name:'Mozilla', browser_platform:'Win32',
                channel:'tiktok_web', device_platform:'web_pc', from_page:'search',
                keyword: kw, offset:'0', count:'20',
                root_referer:'https://www.tiktok.com/'
              });
              try{
                const r = await fetch('/api/search/live/full/?' + qs.toString(), {credentials:'include'});
                const t = await r.text();
                return {status:r.status, len:t.length, body:t};
              }catch(e){ return {err:String(e)}; }
            }""", term)
            if out.get("err"):
                print(f"{term!r} FETCH ERR {out['err']}")
                continue
            bytes_used["n"] += out["len"]
            sc, ids, nil = parse(out["body"])
            print(f"\n{term!r} http={out['status']} len={out['len']} status_code={sc} nil={nil} creators={len(ids)}")
            for x in ids[:15]:
                print(f"   {x['id']:<24} st={x['st']} view={str(x['view']):<5} folw={str(x['folw']):<8} "
                      f"{(x['nick'] or '')[:18]:<18} | {x['title'][:45]}")
            log.append({"term": term, "http": out["status"], "status_code": sc,
                        "nil": nil, "ids": ids,
                        "body_if_short": out["body"] if out["len"] < 1200 else None})
            await pg.wait_for_timeout(4000)

        cap = await pg.evaluate("""() => [...document.querySelectorAll('[id*="captcha"],[class*="captcha"]')]
             .filter(el=>{const r=el.getBoundingClientRect();return r.width>40&&r.height>40;}).length""")
        print("\nVISIBLE_CAPTCHA_NODES:", cap)
        print("API_BYTES:", bytes_used["n"])
        with open(os.path.join(HERE, f"wf_ls_ba_{COUNTRY}.json"), "w", encoding="utf-8") as f:
            json.dump({"country": COUNTRY, "log": log, "api_bytes": bytes_used["n"],
                       "captcha": cap}, f, ensure_ascii=False, indent=1)
        await b.close()

asyncio.run(main())
