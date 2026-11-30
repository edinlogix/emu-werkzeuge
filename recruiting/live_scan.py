# EMU Recruiting – TikTok-LIVE-Scanner
# Laedt den regionalen TikTok-LIVE-Feed ueber Apify-Residential-Proxy
# (Land per Parameter) und sammelt die sichtbaren Live-Streamer ein.
#
# Aufruf: python live_scan.py <LAND> [max_scrolls]
# Ausgabe: scan_<LAND>_<zeit>.json im Ordner ./scans

import asyncio, json, re, sys, os, datetime
from playwright.async_api import async_playwright

LAND = sys.argv[1].upper()
MAX_SCROLLS = int(sys.argv[2]) if len(sys.argv) > 2 else 6
BASIS = os.path.dirname(os.path.abspath(__file__))
PASSWORT = open(os.path.join(BASIS, "proxy_pw.txt")).read().strip()

SPRACHEN = {
    "BA": "hr-HR", "RS": "sr-RS", "HR": "hr-HR", "ME": "sr-ME", "MK": "mk-MK",
    "AL": "sq-AL", "SI": "sl-SI", "BG": "bg-BG", "GR": "el-GR",
    "DE": "de-DE", "AT": "de-AT", "GB": "en-GB",
}


async def main():
    ergebnisse = {}
    verbrauch = {"anfragen": 0, "bytes": 0}

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            proxy={
                "server": "http://proxy.apify.com:8000",
                "username": f"groups-RESIDENTIAL,country-{LAND},session-emu_{LAND.lower()}",
                "password": PASSWORT,
            },
        )
        kontext = await browser.new_context(
            locale=SPRACHEN.get(LAND, "en-US"),
            viewport={"width": 1280, "height": 900},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
        )

        # Bilder/Videos/Fonts blockieren -> spart teuren Residential-Traffic
        async def filter_route(route):
            if route.request.resource_type in ("image", "media", "font"):
                await route.abort()
            else:
                await route.continue_()
        await kontext.route("**/*", filter_route)

        seite = await kontext.new_page()

        def zaehle(antwort):
            verbrauch["anfragen"] += 1
            try:
                laenge = int(antwort.headers.get("content-length", 0))
            except (ValueError, TypeError):
                laenge = 0
            verbrauch["bytes"] += laenge
        seite.on("response", zaehle)

        await seite.goto("https://www.tiktok.com/live", wait_until="domcontentloaded", timeout=90000)

        # Auf erste Live-Kacheln warten
        try:
            await seite.wait_for_selector('a[href*="/live"]', timeout=45000)
        except Exception:
            pass

        # Captcha-Check: wenn TikTok eine Verifizierung zeigt, brechen wir ab
        inhalt = await seite.content()
        if re.search(r'captcha-verify-container|securityCheck', inhalt):
            print(json.dumps({"fehler": "captcha", "land": LAND}))
            await browser.close()
            return

        # Scrollen, um mehr Streamer zu laden
        for _ in range(MAX_SCROLLS):
            await seite.mouse.wheel(0, 2500)
            await seite.wait_for_timeout(2500)

        # Streamer aus dem DOM ziehen: Links auf /@nutzer/live + Umfeld-Text
        daten = await seite.evaluate("""() => {
            const karten = {};
            document.querySelectorAll('a[href*="/live"]').forEach(a => {
                const m = a.href.match(/@([\\w\\.\\-]+)\\/live/);
                if (!m) return;
                const name = m[1];
                if (!karten[name]) karten[name] = { texte: new Set() };
                let el = a;
                for (let i = 0; i < 3 && el; i++) el = el.parentElement;
                if (el) {
                    el.innerText.split('\\n').slice(0, 6).forEach(t => {
                        t = t.trim();
                        if (t && t.length < 120) karten[name].texte.add(t);
                    });
                }
            });
            return Object.entries(karten).map(([name, k]) => ({
                username: name, kontext: Array.from(k.texte)
            }));
        }""")

        ergebnisse = {
            "land": LAND,
            "zeitpunkt": datetime.datetime.now().isoformat(timespec="seconds"),
            "anzahl": len(daten),
            "streamer": daten,
            "proxy_anfragen": verbrauch["anfragen"],
            "proxy_mb_geschaetzt": round(verbrauch["bytes"] / 1e6, 2),
        }
        await browser.close()

    os.makedirs(os.path.join(BASIS, "scans"), exist_ok=True)
    stempel = datetime.datetime.now().strftime("%Y%m%d_%H%M")
    ziel = os.path.join(BASIS, "scans", f"scan_{LAND}_{stempel}.json")
    with open(ziel, "w", encoding="utf-8") as f:
        json.dump(ergebnisse, f, ensure_ascii=False, indent=1)
    print(json.dumps({"land": LAND, "anzahl": ergebnisse["anzahl"],
                      "mb": ergebnisse["proxy_mb_geschaetzt"], "datei": ziel}, ensure_ascii=False))


asyncio.run(main())
