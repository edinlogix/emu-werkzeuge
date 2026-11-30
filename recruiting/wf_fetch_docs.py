import urllib.request, re, codecs, time, os, sys

UA = 'EMU-Live-Agentur-Research/1.0 (+recruiting data evaluation; contact edin.salkic_emu@outlook.com)'
OUT = os.path.dirname(os.path.abspath(__file__))

PAGES = [
    '/docs/api/tiktok-live-rankings',
    '/docs/api/tiktok-live-rankings/leaderboards',
    '/docs/api/tiktok-users',
    '/docs/api/tiktok-live-anchors',
    '/docs/api/rate-limits',
    '/docs/api/accounts',
    '/docs/api/quickstart',
    '/docs/intro',
    '/pricing',
    '/docs/api/authentication/api-keys',
    '/docs/api/tiktok-live-events',
    '/docs/api/analytics',
]

def slug(p):
    return 'wf_doc_' + p.strip('/').replace('/', '_') + ''

for p in PAGES:
    url = 'https://www.eulerstream.com' + p
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    try:
        r = urllib.request.urlopen(req, timeout=90)
        d = r.read()
        code = r.status
    except Exception as e:
        print(p, 'ERR', e)
        time.sleep(1.2)
        continue
    h = d.decode('utf-8', 'replace')
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', h, re.S)
    s = ''.join(chunks)
    try:
        s2 = codecs.decode(s.encode('utf-8', 'surrogatepass'), 'unicode_escape')
    except Exception:
        s2 = s
    fn = os.path.join(OUT, slug(p) + '.txt')
    with open(fn, 'w', encoding='utf-8', errors='replace') as f:
        f.write(s2)
    print(p, code, len(d), 'chunks=%d' % len(chunks), 'txt=%d' % len(s2))
    time.sleep(1.2)
