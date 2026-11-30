import urllib.request, re, json, sys, codecs
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36"

def page(c):
    r = urllib.request.Request(f"https://www.eulerstream.com/leaderboards/country/{c}",
                               headers={"User-Agent": UA})
    return urllib.request.urlopen(r, timeout=45).read().decode("utf-8","ignore")

def blob(t):
    """The RSC payload embeds the leaderboard as double-escaped JSON. Unescape and pull entries."""
    # collapse \\" -> " and \\u -> \u
    s = t.replace('\\\\"', '"').replace('\\"', '"')
    s = codecs.decode(s, 'unicode_escape', 'ignore') if False else s
    ents = []
    # each entry: ...,"uniqueId":"x",..."region":"BA","followerCount":N
    for m in re.finditer(r'\{"rank":(\d+),(.{0,600}?)"followerCount":(\d+)\}', s, re.S):
        chunk = m.group(0)
        def g(k, num=False):
            mm = re.search(r'"%s":%s' % (k, r'(\d+)' if num else r'"([^"]*)"'), chunk)
            return mm.group(1) if mm else None
        ents.append({
            "rank": int(m.group(1)),
            "uniqueId": g("uniqueId"), "nickname": g("nickname"),
            "region": g("region"),
            "score": g("score", True), "scoreDescription": g("scoreDescription"),
            "followerCount": int(m.group(3)),
        })
    meta = {}
    mm = re.search(r'"total":(\d+),"region":"([A-Z]{2})","rankName":"([A-Z_]+)".{0,120}?"truncated":(\w+)', s)
    if mm:
        meta = {"total": int(mm.group(1)), "region": mm.group(2),
                "rankName": mm.group(3), "truncated": mm.group(4)}
    return ents, meta

for c in sys.argv[1:]:
    t = page(c)
    ents, meta = blob(t)
    print(f"### /country/{c}  meta={meta}  entries_parsed={len(ents)}")
    from collections import Counter
    print("    region-Feld je Eintrag:", Counter(e["region"] for e in ents))
    for e in ents:
        print(f"   {e['rank']:>2}. @{(e['uniqueId'] or '?'):<26} region={e['region']} "
              f"score={e['scoreDescription']:<7} follower={e['followerCount']:<9} {e['nickname']}")
    print()
