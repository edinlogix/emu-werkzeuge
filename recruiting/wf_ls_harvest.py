import asyncio, json, os, sys, re
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PW = open(os.path.join(HERE, "proxy_pw.txt")).read().strip()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/127.0.0.6533.100 Safari/537.36")

COUNTRY = sys.argv[1] if len(sys.argv) > 1 else "HR"
TERMS = ["uzivo", "uživo", "bosna", "sarajevo", "banja luka", "tuzla",
         "beograd", "srbija", "narodna", "kafana", "crna gora", "podgorica"]

DIASPORA = set("""ervinaze98 ahmetovi0 goga1tiktok crogeek rasimb74 civicsenad anelganko
opasnavucica1997 karla_saso03 manuelastanic miia_v_ sabin0331 crnamala42 ledena.skorpija
nevagrzin""".split())

BAL_HINT = re.compile(
    r"(bosn|sarajev|tuzla|zenica|mostar|biha|banja\s?luka|prijedor|doboj|brčko|brcko|"
    r"srbij|serbia|beograd|belgrade|novi\s?sad|ni[sš]|kragujevac|subotica|"
    r"crna\s?gora|montenegro|podgorica|niksic|nik[sš]i[cć]|budva|bar\b|"
    r"\bbih\b|\brs\b|\bba\b|\bme\b|balkan|ex\s?yu|exyu)", re.I)

stats = {"api_bytes": 0, "calls": 0}
rooms = {}   # display_id -> record
per_term = {}


def parse(term, txt):
    got, new = 0, 0
    try:
        j = json.loads(txt)
    except Exception:
        return 0, 0
    for item in (j.get("data") or []):
        li = item.get("live_info") or {}
        raw = li.get("raw_data")
        if not raw:
            continue
        try:
            rd = json.loads(raw) if isinstance(raw, str) else raw
        except Exception:
            continue
        owner = rd.get("owner") or {}
        did = owner.get("display_id")
        if not did:
            continue
        got += 1
        status = rd.get("status")
        rec = {
            "display_id": did,
            "nickname": owner.get("nickname"),
            "bio": (owner.get("bio_description") or "")[:300],
            "followers": ((owner.get("follow_info") or {}).get("follower_count")),
            "viewers": rd.get("user_count"),
            "title": (rd.get("title") or "")[:160],
            "status": status,             # 2 == live
            "room_id": rd.get("id_str"),
            "terms": [term],
        }
        if did in rooms:
            if term not in rooms[did]["terms"]:
                rooms[did]["terms"].append(term)
        else:
            rooms[did] = rec
            new += 1
    return got, new


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            proxy={"server": "http://proxy.apify.com:8000",
                   "username": f"groups-RESIDENTIAL,country-{COUNTRY},session-wf_lsh_{COUNTRY}",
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
        await page.goto("https://www.tiktok.com/live", wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(6000)

        for term in TERMS:
            per_term[term] = {"got": 0, "new": 0, "bytes": 0, "http": []}
            for offset in (0, 20, 40):
                out = await page.evaluate("""async ([kw, off]) => {
                  const qs = new URLSearchParams({
                    aid:'1988', app_language:'hr', app_name:'tiktok_web',
                    browser_language:'hr-HR', browser_name:'Mozilla', browser_platform:'Win32',
                    channel:'tiktok_web', device_platform:'web_pc', from_page:'search',
                    keyword: kw, offset: String(off), count:'20',
                    root_referer:'https://www.tiktok.com/'
                  });
                  try {
                    const r = await fetch('/api/search/live/full/?' + qs.toString(), {credentials:'include'});
                    const t = await r.text();
                    return {status:r.status, len:t.length, body:t};
                  } catch(e){ return {err:String(e)}; }
                }""", [term, offset])
                stats["calls"] += 1
                if out.get("err"):
                    print(f"  ! {term} off={offset} ERR {out['err']}")
                    break
                stats["api_bytes"] += out.get("len", 0)
                per_term[term]["bytes"] += out.get("len", 0)
                per_term[term]["http"].append(out.get("status"))
                g, n = parse(term, out.get("body") or "")
                per_term[term]["got"] += g
                per_term[term]["new"] += n
                print(f"  {term!r} off={offset}: http={out.get('status')} len={out.get('len')} rooms={g} new={n}")
                if g == 0:
                    break
                await page.wait_for_timeout(1200)

        # captcha sanity check at the end
        cap = await page.evaluate("""() => {
          const vis = el => { const r=el.getBoundingClientRect(); const s=getComputedStyle(el);
            return r.width>40&&r.height>40&&s.visibility!=='hidden'&&s.display!=='none'; };
          return [...document.querySelectorAll('[id*="captcha"],[class*="captcha"]')]
                   .filter(vis).length; }""")
        print("VISIBLE_CAPTCHA_NODES_AT_END:", cap)

        with open(os.path.join(HERE, f"wf_ls_harvest_{COUNTRY}.json"), "w", encoding="utf-8") as f:
            json.dump({"country": COUNTRY, "per_term": per_term, "stats": stats,
                       "rooms": rooms, "visible_captcha_nodes": cap}, f, ensure_ascii=False, indent=1)
        await browser.close()

    # ---------- report ----------
    print("\n===== SUMMARY (" + COUNTRY + ") =====")
    for t, v in per_term.items():
        print(f"{t:<12} rooms={v['got']:<4} neu={v['new']:<4} kB={v['bytes']//1024:<5} http={v['http']}")
    print(f"\nTOTAL unique creators: {len(rooms)}")
    print(f"API calls: {stats['calls']}   API bytes: {stats['api_bytes']} (~{stats['api_bytes']/1024/1024:.2f} MB)")
    live = [r for r in rooms.values() if r["status"] == 2]
    print(f"status==2 (echt live): {len(live)} / {len(rooms)}")
    overlap = set(rooms) & DIASPORA
    print(f"Overlap mit bekannter Diaspora-Liste: {len(overlap)} {sorted(overlap)}")
    hint = [r for r in rooms.values() if BAL_HINT.search((r['bio'] or '') + ' ' + (r['nickname'] or '') + ' ' + (r['title'] or ''))]
    print(f"Mit Balkan-Ortshinweis in bio/nickname/title: {len(hint)}")
    print("\n--- Top 30 nach Zuschauern ---")
    for r in sorted(rooms.values(), key=lambda x: -(x["viewers"] or 0))[:30]:
        print(f"{r['display_id']:<24} view={str(r['viewers']):<6} folw={str(r['followers']):<8} "
              f"st={r['status']} | {(r['nickname'] or '')[:22]:<22} | {(r['title'] or '')[:40]} | {','.join(r['terms'][:3])}")

asyncio.run(main())
