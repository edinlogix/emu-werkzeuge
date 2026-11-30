import urllib.request, re, json, sys, time, html

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36"

BOTMARK = ["verify you are human","just a moment","checking your browser","unusual traffic","press and hold","cf-challenge","captcha"]

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language":"en-US,en;q=0.9"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            b = r.read()
            return r.status, b, round(time.time()-t0,2)
    except urllib.error.HTTPError as e:
        return e.code, e.read(), round(time.time()-t0,2)
    except Exception as e:
        return -1, str(e).encode(), round(time.time()-t0,2)

def parse(txt):
    """Extract leaderboard rows: handle + surrounding text block."""
    out = []
    # find each user link and capture a window after it
    for m in re.finditer(r'href="/leaderboards/users/([A-Za-z0-9._\-]+)"', txt):
        h = m.group(1)
        win = txt[m.start(): m.start()+2500]
        # nickname: first visible text chunk in the window
        nick = ""
        nm = re.findall(r'>([^<>{}]{2,60})<', win)
        cands = [html.unescape(x).strip() for x in nm]
        cands = [c for c in cands if c and not c.startswith("@") and c.lower() not in ("view","profile")]
        if cands: nick = cands[0]
        # diamonds like 90.3K / 1.2M
        dm = re.search(r'>\s*([\d.,]+[KM]?)\s*(?:</|\s*<)', win)
        dia = ""
        dall = re.findall(r'([\d]+(?:\.[\d]+)?[KM])', win)
        if dall: dia = dall[0]
        usd = ""
        um = re.search(r'\$\s*([\d.,]+[KM]?)', win)
        if um: usd = um.group(1)
        out.append({"handle": h, "nick": nick, "dia": dia, "usd": usd})
    # dedupe keep order
    seen=set(); res=[]
    for o in out:
        if o["handle"] in seen: continue
        seen.add(o["handle"]); res.append(o)
    return res

codes = sys.argv[1:] or ["ba","rs","me","hr","gr","bg"]
result = {}
for c in codes:
    url = f"https://www.eulerstream.com/leaderboards/country/{c}"
    st, body, dur = get(url)
    txt = body.decode("utf-8","ignore")
    low = txt.lower()
    bm = [m for m in BOTMARK if m in low]
    rows = parse(txt)
    title = ""
    tm = re.search(r"<title>(.*?)</title>", txt, re.S|re.I)
    if tm: title = html.unescape(tm.group(1)).strip()[:120]
    result[c] = {"http": st, "bytes": len(body), "sec": dur, "title": title,
                 "botmarkers": bm, "n_rows": len(rows), "rows": rows}
    print(f"{c}: HTTP {st} {len(body)}B {dur}s rows={len(rows)} bot={bm} title={title!r}")
    for r in rows[:25]:
        print(f"   @{r['handle']:<28} {r['dia']:>8}  ${r['usd']:<8} {r['nick'][:40]}")
    print()

open(r"C:\Apps\YR2T2\emu-recruiting\wf_sk2_euler_out.json","w",encoding="utf-8").write(json.dumps(result,ensure_ascii=False,indent=1))
print("TOTAL BYTES", sum(v["bytes"] for v in result.values()))
