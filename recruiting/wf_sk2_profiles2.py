import asyncio, json, re, sys
from playwright.async_api import async_playwright

PW = open(r"C:\Apps\YR2T2\emu-recruiting\proxy_pw.txt").read().strip()
SESSION = "wf_sk2_prof2"
CC = "HR"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/127.0.0.6533.100 Safari/537.36")

HANDLES = sys.argv[1:]

BOT = ["verify to continue","captcha","unusual traffic","just a moment","press and hold",
       "security check","are you a robot","tiktok-verify"]

JS = r"""
() => {
  const out = {url: location.href, title: document.title};
  const el = document.getElementById('__UNIVERSAL_DATA_FOR_REHYDRATION__');
  if (el) {
    try {
      const d = JSON.parse(el.textContent);
      const ds = d['__DEFAULT_SCOPE__'] || {};
      out.scopes = Object.keys(ds);
      const ud = ds['webapp.user-detail'];
      if (ud && ud.userInfo) {
        const u = ud.userInfo.user || {};
        const s = ud.userInfo.stats || ud.userInfo.statsV2 || {};
        out.userKeys = Object.keys(u);
        out.user = {
          uniqueId: u.uniqueId, nickname: u.nickname, signature: u.signature,
          region: u.region, language: u.language, ttSeller: u.ttSeller,
          privateAccount: u.privateAccount, verified: u.verified,
          openFavorite: u.openFavorite, commerceUser: u.commerceUserInfo &&
             u.commerceUserInfo.commerceUser
        };
        out.stats = {followerCount: s.followerCount, followingCount: s.followingCount,
                     videoCount: s.videoCount, heartCount: s.heartCount};
        out.statusCode = ud.statusCode;
        out.shareMeta = ds['seo.abtest'] ? undefined : undefined;
      }
      const st = ds['webapp.app-context'];
      if (st) out.appctx = {region: st.region, appId: st.appId, language: st.language,
                            userIsLogin: st.userIsLogin};
    } catch(e) { out.parseErr = String(e); }
  }
  // raw regex fallback for any region-ish keys
  const h = document.documentElement.innerHTML;
  out.rawRegionHits = [...new Set((h.match(/"region":"[A-Za-z\-]{2,8}"/g)||[]).slice(0,12))];
  out.bodyLen = h.length;
  return out;
}
"""

async def main():
    total = {"bytes": 0}
    res = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, proxy={
            "server": "http://proxy.apify.com:8000",
            "username": f"groups-RESIDENTIAL,country-{CC},session-{SESSION}",
            "password": PW})
        ctx = await browser.new_context(locale="hr-HR", user_agent=UA,
                                        viewport={"width": 1280, "height": 800},
                                        timezone_id="Europe/Zagreb")
        async def route(r):
            if r.request.resource_type in ("image","media","font","stylesheet"):
                await r.abort()
            else:
                await r.continue_()
        await ctx.route("**/*", route)

        page = await ctx.new_page()
        page.on("response", lambda r: total.__setitem__("bytes", total["bytes"]+1))

        for hd in HANDLES:
            entry = {}
            try:
                resp = await page.goto(f"https://www.tiktok.com/@{hd}",
                                       wait_until="domcontentloaded", timeout=60000)
                entry["http"] = resp.status if resp else None
                await page.wait_for_timeout(2500)
                data = await page.evaluate(JS)
                entry.update(data)
                low = (await page.content()).lower()
                entry["botmarkers"] = [b for b in BOT if b in low]
            except Exception as e:
                entry["error"] = str(e)[:200]
            res[hd] = entry
            u = entry.get("user") or {}
            st = entry.get("stats") or {}
            print(f"@{hd}: HTTP {entry.get('http')} statusCode={entry.get('statusCode')} "
                  f"region={u.get('region')!r} lang={u.get('language')!r} "
                  f"follower={st.get('followerCount')} nick={u.get('nickname')!r}")
            print(f"    bio={ (u.get('signature') or '').replace(chr(10),' / ')[:160]!r}")
            print(f"    rawRegionHits={entry.get('rawRegionHits')} bot={entry.get('botmarkers')}")
            print()
        await browser.close()
    open(r"C:\Apps\YR2T2\emu-recruiting\wf_sk2_profiles_out2.json","w",encoding="utf-8").write(
        json.dumps(res, ensure_ascii=False, indent=1))
    print("responses:", total["bytes"])

asyncio.run(main())
