import urllib.request, re, sys, time, json, hashlib
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read(), dict(e.headers)
    except Exception as e:
        return -1, str(e).encode(), {}

def handles(txt):
    seen=[];
    for m in re.finditer(r'href="/leaderboards/users/([A-Za-z0-9._\-]+)"', txt):
        h=m.group(1)
        if h not in seen: seen.append(h)
    return seen

country = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv)>2 else 6
print(f"=== {n}x GET /leaderboards/country/{country} hintereinander ===")
sigs={}
total=0
for i in range(n):
    st, body, hd = get(f"https://www.eulerstream.com/leaderboards/country/{country}")
    total += len(body)
    txt = body.decode("utf-8","ignore")
    hs = handles(txt)
    sig = hashlib.md5(("|".join(hs)).encode()).hexdigest()[:10]
    sigs.setdefault(sig, []).append(i+1)
    cf = hd.get("cf-cache-status","-"); age = hd.get("age","-"); srv=hd.get("server","-")
    print(f" #{i+1} HTTP {st} {len(body):>7}B listen-sig={sig} n={len(hs):>2} cf-cache={cf} age={age} | top3={hs[:3]}")
    time.sleep(2)
print(f"\n-> {len(sigs)} VERSCHIEDENE Listen bei {n} identischen Aufrufen: {[(k,v) for k,v in sigs.items()]}")
print(f"-> Traffic dieses Tests: {total} Bytes")
