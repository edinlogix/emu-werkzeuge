import re, os, html

fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wf_raw_pricing.html')
h = open(fn, encoding='utf-8', errors='replace').read()

i = h.find('Available Webcast Routes')
seg = h[i:i + 400000]
j = seg.find('</table>')
tbl = seg[:j]

rows = re.findall(r'<tr class="group">(.*?)</tr>', tbl, re.S)
print('rows:', len(rows))


def cellinfo(td):
    txt = re.sub(r'<[^>]+>', ' ', td)
    txt = html.unescape(txt)
    txt = re.sub(r'\s+', ' ', txt).strip()
    # check-mark vs cross svg path signatures
    has_check = 'M17.4571 9.45711' in td or 'M10 15.1716' in td or 'M9.9997 15.1709' in td
    has_cross = 'M12 22C6.47715' in td and 'M11 11V7' not in td
    return txt, has_check, has_cross


for r in rows:
    tds = re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)
    cells = [cellinfo(t) for t in tds]
    label = cells[0][0] if cells else ''
    path = cells[1][0] if len(cells) > 1 else ''
    flags = []
    for t, c, x in cells[2:]:
        if t:
            flags.append(t)
        elif c:
            flags.append('YES')
        elif x:
            flags.append('no')
        else:
            flags.append('?')
    print('%-42s | %-62s | %s' % (label[:42], path[:62], ' | '.join(flags)))
