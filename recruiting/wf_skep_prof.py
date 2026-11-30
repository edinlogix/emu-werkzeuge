import asyncio, json, os, re, sys
from playwright.async_api import async_playwright
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
PW = open(os.path.join(HERE, "proxy_pw.txt")).read().strip()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/127.0.0.6533.100 Safari/537.36")
HANDLES = sys.argv[1].split(",")
res_all = []
total = {"b": 0}


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True,
            proxy={"server": "http://proxy.apify.com:8000",
                   "username": "groups-RESIDENTIAL,country-HR,session-wf_skep_prof1",
                   "password": PW},
            args=["--disable-blink-features=AutomationControlled"])
        ctx = await b.new_context(locale="hr-HR", user_agent=UA,
                                 viewport={"width": 1280, "height": 900})

        # allow the document only; block every subresource to stay cheap
        async def route(r):
            if r.request.resource_type == "document":
                await r.continue_()
            else:
                await r.abort()
        await ctx.route("**/*", route)
        pg = await ctx.new_page()

        for h in HANDLES:
            try:
                resp = await pg.goto(f"https://www.tiktok.com/@{h}", wait_until="domcontentloaded",
                                     timeout=60000)
                st = resp.status if resp else None
            except Exception as e:
                print(f"{h}: GOTO ERR {e}")
                continue
            await pg.wait_for_timeout(1500)
            html = await pg.content()
            total["b"] += len(html)
            rec = {"handle": h, "http": st, "html_len": len(html)}
            # pull the rehydration blob and look for geo-ish fields
            m = re.search(r'id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', html, re.S)
            if m:
                try:
                    j = json.loads(m.group(1))
                    scope = (j.get("__DEFAULT_SCOPE__") or {})
                    ud = (scope.get("webapp.user-detail") or {})
                    u = ((ud.get("userInfo") or {}).get("user") or {})
                    stt = ((ud.get("userInfo") or {}).get("stats") or {})
                    rec.update({"region": u.get("region"), "language": u.get("language"),
                                "nickname": u.get("nickname"),
                                "signature": (u.get("signature") or "")[:200],
                                "followers": stt.get("followerCount"),
                                "videos": stt.get("videoCount"),
                                "user_keys": sorted(u.keys()),
                                "scope_keys": sorted(scope.keys())})
                except Exception as e:
                    rec["blob_err"] = str(e)
            else:
                rec["no_blob"] = True
                cap = await pg.evaluate("""() => document.title + ' || ' + document.body.innerText.slice(0,200)""")
                rec["page_hint"] = cap
            res_all.append(rec)
            print(f"{h:<24} http={st} html={len(html)} REGION={rec.get('region')} "
                  f"lang={rec.get('language')} folw={rec.get('followers')} vids={rec.get('videos')}")
            print(f"     nick={(rec.get('nickname') or '')[:30]} | bio={(rec.get('signature') or '')[:110]}")
            if rec.get("no_blob"):
                print(f"     NO_BLOB hint={rec.get('page_hint')}")
            await pg.wait_for_timeout(2000)

        print("TOTAL_HTML_BYTES:", total["b"])
        with open(os.path.join(HERE, "wf_skep_prof.json"), "w", encoding="utf-8") as f:
            json.dump(res_all, f, ensure_ascii=False, indent=1)
        await b.close()

asyncio.run(main())
