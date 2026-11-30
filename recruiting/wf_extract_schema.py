import re, os, sys

d = os.path.dirname(os.path.abspath(__file__))
fn = sys.argv[1]
anchor = sys.argv[2]
t = open(os.path.join(d, fn), encoding='utf-8', errors='replace').read()

i = t.find(anchor)
print('anchor at', i)
seg = t[i:i + 30000]
# print the first 200 OK schema block
m = re.search(r'"statusCode":"200"(.*?)"statusCode":"4', seg, re.S)
if not m:
    m = re.search(r'"statusCode":"200"(.{0,20000})', seg, re.S)
body = m.group(1)
out = body[:18000]
sys.stdout.buffer.write(out.encode('utf-8', 'replace'))
