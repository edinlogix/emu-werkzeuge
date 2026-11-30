import re, os, html

fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wf_raw_pricing.html')
h = open(fn, encoding='utf-8', errors='replace').read()
i = h.find('Options for every TikTok creator')
j = h.find('Available Webcast Routes')
seg = h[i:j]

# split on plan names
names = ['Community', 'Business', 'Enterprise']
pos = []
for n in names:
    m = re.search(r'<span>' + n + r'</span>', seg)
    if m:
        pos.append((m.start(), n))
pos.sort()
pos.append((len(seg), 'END'))

for k in range(len(pos) - 1):
    a, name = pos[k]
    b = pos[k + 1][0]
    card = seg[a:b]
    print('=' * 60)
    print('PLAN:', name)
    # every feature/addon row: look for <span>TEXT</span> preceded by aria-disabled or aria-pressed
    for m in re.finditer(r'<(div|button)([^>]*)>((?:(?!<(?:div|button)[ >]).)*?)<span>([^<]{3,60})</span>', card, re.S):
        tag, attrs, inner, label = m.groups()
        state = 'ENABLED'
        if 'aria-disabled="true"' in attrs:
            state = 'DISABLED/not-available'
        elif 'aria-pressed="false"' in attrs:
            state = 'ADDON-toggleable(off)'
        elif 'aria-pressed="true"' in attrs:
            state = 'ADDON-toggleable(on)'
        print('   %-42s %s' % (html.unescape(label), state))
