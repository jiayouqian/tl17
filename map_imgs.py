# -*- coding: utf-8 -*-
import re
html = open(r"F:\天龙传奇推广链接\_manual_section.html", encoding="utf-8").read()

# 找到所有 step-title 和 guide-imgs 容器，按出现顺序排列
events = []
for m in re.finditer(r'class="step-title"[^>]*>([^<]+)<', html):
    events.append((m.start(), 'TITLE', m.group(1).strip()))
for m in re.finditer(r'<div class="guide-imgs[^"]*">(.*?)</div>', html, re.DOTALL):
    imgs = re.findall(r'assets/guide/(img\d+)\.jpg', m.group(1))
    events.append((m.start(), 'IMG', imgs))

events.sort(key=lambda x: x[0])
last_title = ''
for pos, typ, val in events:
    if typ == 'TITLE':
        last_title = val
    else:
        print(f"图片容器 {val} ← 最近标题: [{last_title}]")
