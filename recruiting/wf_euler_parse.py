"""Parse Euler Stream country leaderboards from the SSR HTML (no /api/, no browser).
robots.txt of www.eulerstream.com allows /leaderboards/*, disallows /api/ only.
"""
import re, sys, json, urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")
COUNTRIES = {"ba": "Bosnia & Herzegovina", "rs": "Serbia", "me": "Montenegro",
             "hr": "Croatia", "si": "Slovenia", "mk": "North Macedonia"}


def strip_tags(s):
    return re.sub(r"<[^>]+>", " ", s)


def fetch(cc):
    url = f"https://www.eulerstream.com/leaderboards/country/{cc}"
    req = urllib.request.Request(url, headers={"User-Agent": UA,
                                              "Accept-Language": "en-US,en;q=0.9"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.status, r.read().decode("utf-8", "replace"), len(r.headers)


def parse(html):
    out = []
    # every leaderboard entry is an <a href="/leaderboards/users/<handle>"> block
    blocks = re.split(r'href="/leaderboards/users/', html)[1:]
    for b in blocks:
        handle = b.split('"')[0]
        txt = strip_tags(b[:2500])
        txt = re.sub(r"\s+", " ", txt).strip()
        # rank is the first standalone number, then nickname, then diamonds then $earnings
        dia = re.search(r"([\d.,]+\s*[KM]?)\s*(?:Diamonds)?\s*\$\s*([\d.,]+\s*[KM]?)", txt)
        rank = re.match(r"(\d{1,3})\b", txt)
        out.append({"handle": handle,
                    "rank": rank.group(1) if rank else None,
                    "diamonds": dia.group(1).strip() if dia else None,
                    "usd": dia.group(2).strip() if dia else None,
                    "raw": txt[:120]})
    # dedupe by handle, keep first
    seen, res = set(), []
    for r in out:
        if r["handle"] not in seen:
            seen.add(r["handle"])
            res.append(r)
    return res


if __name__ == "__main__":
    result = {}
    for cc, label in COUNTRIES.items():
        st, html, _ = fetch(cc)
        rows = parse(html)
        result[cc] = {"label": label, "http": st, "html_bytes": len(html),
                      "n_rows": len(rows), "rows": rows}
        print(f"=== {label} ({cc}) HTTP {st}  html={len(html)}B  entries={len(rows)}")
        for r in rows:
            print(f"  {str(r['rank']):>3}  @{r['handle']:<24} {str(r['diamonds']):>8} "
                  f"${r['usd']}")
    with open(r"C:\Apps\YR2T2\emu-recruiting\wf_euler_parsed.json", "w",
              encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
