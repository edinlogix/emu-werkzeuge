# wf_feedapi_nobrowser.py
# Phase E: Geht der Feed-Aufruf OHNE Browser? (reine Standardbibliothek urllib
# ueber den Apify-Residential-Proxy). Wenn ja: kein Playwright, kein
# Seitenaufbau -> minimaler Traffic, trivial automatisierbar.
#
# Aufruf: python wf_feedapi_nobrowser.py [LAND] [channel_id] [seiten]
import json, os, sys, urllib.request, urllib.parse

BASIS = os.path.dirname(os.path.abspath(__file__))
PW = open(os.path.join(BASIS, "proxy_pw.txt")).read().strip()
LAND = sys.argv[1] if len(sys.argv) > 1 else "HR"
CH = sys.argv[2] if len(sys.argv) > 2 else "86"
SEITEN = int(sys.argv[3]) if len(sys.argv) > 3 else 2

benutzer = f"groups-RESIDENTIAL,country-{LAND},session-wf_nb_{LAND.lower()}"
prox = f"http://{urllib.parse.quote(benutzer, safe='')}:{urllib.parse.quote(PW, safe='')}@proxy.apify.com:8000"
opener = urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": prox, "https": prox}),
    urllib.request.HTTPCookieProcessor())

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36")
HEADERS = [("accept", "*/*"), ("accept-language", "hr-HR,hr;q=0.9"),
           ("origin", "https://www.tiktok.com"),
           ("referer", "https://www.tiktok.com/"), ("user-agent", UA)]
opener.addheaders = HEADERS

P = {
    "aid": "1988", "app_language": "hr", "app_name": "tiktok_web",
    "browser_language": "hr-HR", "browser_name": "Mozilla", "browser_online": "true",
    "browser_platform": "Win32", "browser_version": UA.replace("Mozilla/", ""),
    "channel": "tiktok_web", "channel_id": CH, "content_type": "0",
    "cookie_enabled": "true", "cpu_number": "6", "data_collection_enabled": "false",
    "device_id": "7675638793178187286", "device_platform": "web_pc",
    "device_type": "web_h264", "focus_state": "true", "from_page": "",
    "history_len": "2", "is_fullscreen": "false", "is_non_personalized": "0",
    "is_page_visible": "true", "max_time": "0", "os": "windows",
    "priority_region": "", "referer": "", "region": LAND,
    "req_from": "pc_web_suggested_host", "screen_height": "720",
    "screen_width": "1280", "tz_name": "Europe/Berlin", "user_is_login": "false",
    "webcast_language": "hr",
}

gesehen, bytes_ges, mt = {}, 0, "0"
for i in range(SEITEN):
    url = ("https://webcast.tiktok.com/webcast/feed/?"
           + urllib.parse.urlencode(dict(P, max_time=mt)))
    try:
        with opener.open(url, timeout=60) as r:
            roh = r.read()
            code = r.status
    except urllib.error.HTTPError as e:
        roh = e.read()
        code = e.code
    bytes_ges += len(roh)
    try:
        j = json.loads(roh.decode("utf-8", "replace"))
    except Exception:
        print(f"seite {i}: HTTP {code}, kein JSON: {roh[:200]!r}")
        break
    data = j.get("data")
    if not isinstance(data, list):
        msg = data.get("message") if isinstance(data, dict) else j.get("message")
        print(f"seite {i}: HTTP {code} status_code={j.get('status_code')} msg={msg}")
        break
    ex = j.get("extra") or {}
    neu = 0
    namen = []
    for it in data:
        room = it.get("data") or {}
        o = room.get("owner") or {}
        u = o.get("display_id")
        if not u:
            continue
        namen.append(u)
        if u not in gesehen:
            neu += 1
            gesehen[u] = {"n": o.get("nickname"),
                          "b": (o.get("bio_description") or "")[:120],
                          "f": (o.get("follow_info") or {}).get("follower_count"),
                          "v": room.get("user_count")}
    print(f"seite {i}: HTTP {code} sc={j.get('status_code')} rooms={len(data)} neu={neu} "
          f"kb={len(roh)/1024:.0f} has_more={ex.get('has_more')} is_backup={ex.get('is_backup')}")
    if i == 0:
        print("  Beispiele:", ", ".join(namen[:6]))
    mt = str(ex.get("max_time") or "0")

print(f"\nLAND={LAND} CH={CH}: {len(gesehen)} einzigartige Creator, {bytes_ges/1e6:.2f} MB "
      f"- ohne Browser, ohne Login, ohne Signatur-Parameter")
json.dump(gesehen, open(os.path.join(BASIS, f"wf_nb_{LAND}_{CH}.json"), "w",
          encoding="utf-8"), ensure_ascii=False, indent=1)
