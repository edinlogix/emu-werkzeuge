import re, os, sys

d = os.path.dirname(os.path.abspath(__file__))
fn = sys.argv[1]
t = open(os.path.join(d, fn), encoding='utf-8', errors='replace').read()

pat = re.compile(r'"description":"(.{10,700}?)","', re.S)
seen = []
for m in pat.finditer(t):
    s = m.group(1)
    if s in seen:
        continue
    seen.append(s)
print('unique descriptions:', len(seen))
for s in seen:
    print('*', s.replace('\\n', ' '))
