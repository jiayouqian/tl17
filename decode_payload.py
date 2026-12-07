import zlib, base64, re

b64 = ''
for n in ['index_d1.js', 'index_d2.js', 'index_d3.js']:
    p = 'F:\\天龙传奇推广链接\\' + n
    t = open(p, encoding='utf-8').read()
    m = re.search(r'="([A-Za-z0-9+/=]*)"', t)
    b64 += m.group(1) if m else ''

raw = base64.b64decode(b64)
html = zlib.decompress(raw, -15).decode('utf-8', 'replace')
out = 'C:\\Users\\123\\AppData\\Local\\Temp\\payload_decoded.html'
open(out, 'w', encoding='utf-8').write(html)

print('html len:', len(html))
print('img tag count:', html.count('<img'))
print('guide-imgs:', html.count('guide-imgs'))
print('guide-grid2:', html.count('guide-grid2'))
print('highlight-box:', html.count('highlight-box'))
