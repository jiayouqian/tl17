# -*- coding: utf-8 -*-
import re
h = open(r'C:\Users\123\AppData\Local\Temp\payload_decoded.html', encoding='utf-8').read()
m = re.search(r'(<details data-section="welfare">.*?<details data-section="huanhua">.*?</details>)', h, re.DOTALL)
b = m.group(1)
cs = list(re.finditer(r'<div class="guide-imgs[^"]*">.*?</div>', b, re.DOTALL))
print('containers:', len(cs))
for i, c in enumerate(cs):
    imgs = re.findall(r'img(\d+)\.jpg', c.group())
    cls = re.search(r'class="([^"]*)"', c.group()).group(1)
    print(f'  [{i}] cls={cls} imgs={imgs}')
