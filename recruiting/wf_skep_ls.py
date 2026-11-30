import asyncio, json, os, sys, time
from playwright.async_api import async_playwright
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
PW = open(os.path.join(HERE, "proxy_pw.txt")).read().strip()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/127.0.0.6533.100 Safari/537.36")

COUNTRY = sys.argv[1] if len(sys.argv) > 1 else "BA"
TERMS = sys.argv[2].split(",") if len(sys.argv) > 2 else ["live"]
REPEAT = int(sys.argv[3]) if len(sys.argv) > 3 else 0   # extra repeats of TERMS[0] for ratelimit test
LOC = {"BA": ("bs-BA", "Europe/Sarajevo", "bs"), "HR": ("hr-HR", "Europe/Zagreb", "hr"),
       "RS": ("sr-RS", "Europe/Belgrade", "sr"), "DE": ("de-DE", "Europe/Berlin", "de"),
       "SI": ("sl-SI", "Europe/Ljubljana", "sl")}.get(COUNTRY, ("en-US", "Europe/Vienna", "en"))

bytes_used = {"n": 0}
log = []
FIRST_RAW = {"dump": None}


def parse(txt):
    ids = []
    try:
        j = json.loads(txt)
    except Exception:
        return None, ids, None, None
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
        if FIRST_RAW["dump"] is None:
            # full structural dump to hunt for ANY geo/region field
            FIRST_RAW["dump"] = {"rd_keys": sorted(rd.keys()),
                                 "owner_keys": sorted(o.keys()),
                                 "item_keys": sorted(it.keys()),
                                 "rd_sample": {k: v for k, v in rd.items()
                                               if not isinstance(v, (dict, list))}}
        if o.get("display_id"):
            ids.append({"id": o["display_id"], "nick": o.get("nickname"),
                        "bio": (o.get("bio_description") or "")[:160],
                        "st": rd.get("status"), "view": rd.get("user_count"),
                        "folw": (o.get("follow_info") or {}).get("follower_count"),
                        "title": (rd.get("title") or "")[:100],
                        "lang": rd.get("language") or o.get("language"),
                        "region": rd.get("region") or o.get("region")})
    return j.get("status_code"), ids, nil, j.get("has_more")


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True,
            proxy={"server": "http://proxy.apify.com:8000",
                   "username": f"groups-RESIDENTIAL,country-{COUNTRY},session-wf_skep_{COUNTRY}_9",
                   "password": PW},
            args=["--disable-blink-features=AutomationControlled"])
        ctx = await b.new_context(locale=LOC[0], user_agent=UA,
                                 viewport={"width": 1280, "height": 900},
                                 timezone_id=LOC[1])

        async def route(r):
            if r.request.resource_type in ("image", "media", "font", "stylesheet", "script",
                                           "xhr", "fetch", "websocket", "other"):
                await r.abort()
            else:
                await r.continue_()
        await ctx.route("**/*", route)
        pg = await ctx.new_page()
        doc_status = None
        try:
            resp = await pg.goto("https://www.tiktok.com/live", wait_until="domcontentloaded", timeout=60000)
            doc_status = resp.status if resp else None
        except Exception as e:
            print("GOTO ERR:", e)
        print(f"[{COUNTRY}] DOC STATUS: {doc_status}")
        await pg.wait_for_timeout(2500)
        ck = [c["name"] for c in await ctx.cookies()]
        print(f"[{COUNTRY}] COOKIES: {sorted(ck)}")
        await ctx.unroute("**/*")

        async def route2(r):
            if r.request.resource_type in ("image", "media", "font", "stylesheet", "script"):
                await r.abort()
            else:
                await r.continue_()
        await ctx.route("**/*", route2)

        seq = list(TERMS) + [TERMS[0]] * REPEAT
        for i, term in enumerate(seq):
            out = await pg.evaluate("""async (a) => {
              const qs = new URLSearchParams({
                aid:'1988', app_language:a.lang, app_name:'tiktok_web',
                browser_language:a.loc, browser_name:'Mozilla', browser_platform:'Win32',
                channel:'tiktok_web', device_platform:'web_pc', from_page:'search',
                keyword: a.kw, offset:String(a.off), count:'20',
                root_referer:'https://www.tiktok.com/'
              });
              try{
                const r = await fetch('/api/search/live/full/?' + qs.toString(), {credentials:'include'});
                const t = await r.text();
                return {status:r.status, len:t.length, body:t};
              }catch(e){ return {err:String(e)}; }
            }""", {"kw": term, "off": 0, "lang": LOC[2], "loc": LOC[0]})
            if out.get("err"):
                print(f"[{COUNTRY}] #{i+1} {term!r} FETCH ERR {out['err']}")
                log.append({"i": i + 1, "term": term, "err": out["err"]})
                continue
            bytes_used["n"] += out["len"]
            sc, ids, nil, hm = parse(out["body"])
            print(f"[{COUNTRY}] #{i+1} {term!r} http={out['status']} len={out['len']} "
                  f"sc={sc} nil={nil} has_more={hm} creators={len(ids)}")
            for x in ids:
                print(f"    {x['id']:<26} st={x['st']} v={str(x['view']):<5} f={str(x['folw']):<9} "
                      f"reg={x['region']} lang={x['lang']} | {(x['nick'] or '')[:20]:<20} | {x['title'][:40]}")
            log.append({"i": i + 1, "term": term, "http": out["status"], "status_code": sc,
                        "nil": nil, "has_more": hm, "n": len(ids), "ids": ids,
                        "body_if_short": out["body"] if out["len"] < 1200 else None,
                        "ts": int(time.time())})
            await pg.wait_for_timeout(2500)

        cap = await pg.evaluate("""() => {
          const n=[...document.querySelectorAll('[id*="captcha"],[class*="captcha"],[class*="verify"],[id*="verify"]')]
            .filter(el=>{const r=el.getBoundingClientRect();
              const s=getComputedStyle(el);
              return r.width>40&&r.height>40&&s.display!=='none'&&s.visibility!=='hidden';});
          return {count:n.length, tags:n.map(e=>e.tagName+'.'+e.className).slice(0,5)};
        }""")
        print(f"[{COUNTRY}] VISIBLE_CAPTCHA: {cap}")
        print(f"[{COUNTRY}] API_BYTES: {bytes_used['n']}")
        print(f"[{COUNTRY}] RAW_FIELD_DUMP: {json.dumps(FIRST_RAW['dump'], ensure_ascii=False)[:1500]}")
        with open(os.path.join(HERE, f"wf_skep_ls_{COUNTRY}.json"), "w", encoding="utf-8") as f:
            json.dump({"country": COUNTRY, "doc_status": doc_status, "cookies": sorted(ck),
                       "log": log, "api_bytes": bytes_used["n"], "captcha": cap,
                       "raw_fields": FIRST_RAW["dump"]}, f, ensure_ascii=False, indent=1)
        await b.close()

asyncio.run(main())
