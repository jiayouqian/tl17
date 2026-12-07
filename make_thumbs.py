# -*- coding: utf-8 -*-
"""把31张攻略图缩略拼接，加编号标签，便于查看内容做章节匹配"""
from PIL import Image, ImageDraw, ImageFont
import os, glob

files = sorted(glob.glob(r'F:\天龙传奇推广链接\assets\guide\*.jpg'),
               key=lambda p: int(os.path.basename(p)[3:4]))

THUMB_H = 160   # 每张缩略图高度
PAD = 4
LABEL_H = 20
COLS = 6

thumbs = []
for f in files:
    im = Image.open(f).convert('RGB')
    w, h = im.size
    # 等比缩放到 THUMB_H
    nw = int(w * THUMB_H / h)
    im = im.resize((nw, THUMB_H), Image.LANCZOS)
    # 加编号
    label = os.path.basename(f).replace('.jpg', '')
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 14)
    except Exception:
        font = ImageFont.load_default()
    d.rectangle([0, 0, nw, LABEL_H], fill=(0, 0, 0))
    d.text((4, 2), label, fill=(255, 255, 0), font=font)
    thumbs.append((label, im))

# 拼图
rows = (len(thumbs) + COLS - 1) // COLS
max_w = max(im.size[0] for _, im in thumbs)
canvas = Image.new('RGB', (COLS * (max_w + PAD) + PAD, rows * (THUMB_H + LABEL_H + PAD) + PAD), (40, 40, 40))
dr = ImageDraw.Draw(canvas)
for i, (label, im) in enumerate(thumbs):
    r, c = i // COLS, i % COLS
    x = PAD + c * (max_w + PAD)
    y = PAD + r * (THUMB_H + LABEL_H + PAD)
    canvas.paste(im, (x, y))

out = r'C:\Users\123\AppData\Local\Temp\guide_thumbs.png'
canvas.save(out)
print('saved', out, canvas.size)
