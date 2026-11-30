import re, os, html

fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wf_raw_pricing.html')
h = open(fn, encoding='utf-8', errors='replace').read()
i = h.find('Options for every TikTok creator')
j = h.find('Available Webcast Routes')
seg = h[i:j]

CHECK = 'M17.4571 9.45711'
PLUS = 'M11 11V7H13V11H17V13H13V17H11V13H7V11H11Z'

names = ['Community', 'Business', 'Enterprise']
pos = sorted((seg.find('<span>%s</span>' % n), n) for n in names)
pos.append((len(seg), 'END'))

for k in range(len(pos) - 1):
    a, name = pos[k]
    card = seg[a:pos[k + 1][0]]
    print('=' * 58)
    print('PLAN:', name)
    # rows: svg ... <span>label</span>
    for m in re.finditer(r'<svg\b(.*?)</svg>\s*<span>([^<]{3,60})</span>', card, re.S):
        svg, label = m.groups()
        if CHECK in svg:
            st = 'included (check)'
        elif PLUS in svg:
            st = 'purchasable add-on (plus)'
        else:
            st = 'NOT available (empty circle)'
        print('   %-40s %s' % (html.unescape(label), st))
