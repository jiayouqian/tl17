# -*- coding: utf-8 -*-
import zlib, base64, re

b64 = ''
for n in ['index_d1.js', 'index_d2.js', 'index_d3.js']:
    t = open(r'F:\天龙传奇推广链接\\' + n, encoding='utf-8').read()
    m = re.search(r'="([A-Za-z0-9+/=]*)"', t)
    b64 += m.group(1) if m else ''

html = zlib.decompress(base64.b64decode(b64), -15).decode('utf-8', 'replace')

# 校验攻略区图片编号
m = re.search(r'(<details data-section="welfare">.*?<details data-section="huanhua">.*?</details>)', html, re.DOTALL)
b = m.group(1)
imgs = re.findall(r'assets/guide/(img\d+)\.jpg', b)
nums = sorted(int(x[3:]) for x in imgs)
print('图片数:', len(imgs))
print('编号连续1-31:', nums == list(range(1, 32)))
print('编号序列:', imgs)

# 校验CSS已修复
print('CSS含max-width:100%:', 'max-width: 100%' in html)
print('CSS无calc(50%:', 'calc(50%' not in html)

# 校验容器
cs = list(re.finditer(r'<div class="guide-imgs[^"]*">.*?</div>', b, re.DOTALL))
print('容器数:', len(cs))
for i, c in enumerate(cs):
    ii = re.findall(r'img(\d+)\.jpg', c.group())
    cls = re.search(r'class="([^"]*)"', c.group()).group(1)
    print(f'  [{i}] {cls}: {ii}')
