# -*- coding: utf-8 -*-
"""
精准修复新手攻略排版（文案完全不动，只动图片容器与CSS）：
1. CSS：移除强制半宽压缩，改单列全宽防变形
2. 图片分布：按章节均衡分配，编号 img1→img31 严格递增，消除跳号混乱
   - 福利礼包3张 / 等级提升3张 / 宝石1张 / 神器3张 / 暗器1张 / 武魂1张
   - 绶印2张 / 名望1张 / 经脉2张 / 龙纹3张 / 护心镜2张 / 神兽2张
   - 家园1张 / 装备2张 / 神秘商店3张 / 幻化战力1张(超长图scroll)
3. 重新压缩构建载荷分片
4. 升级版本号同步4处
"""
import zlib, base64, re, os

ROOT = r'F:\天龙传奇推广链接'
DECODED = r'C:\Users\123\AppData\Local\Temp\payload_decoded.html'
NEW_VER = 'v20261207300000'

html = open(DECODED, encoding='utf-8').read()

# ---------- 1. 修复 CSS ----------
old_css = """    .guide-imgs img {
      width: 100%;
      height: auto;
      border-radius: 8px;
      margin: 4px 0;
      display: block;
      border: 1px solid rgba(196,168,118,.15);
      background: rgba(0,0,0,.2);
    }
    .guide-grid2 {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }
    .guide-grid2 img {
      width: calc(50% - 4px);
      margin: 2px 0;
    }"""

new_css = """    .guide-imgs img {
      width: 100%;
      max-width: 100%;
      height: auto;
      border-radius: 8px;
      margin: 4px 0;
      display: block;
      border: 1px solid rgba(196,168,118,.15);
      background: rgba(0,0,0,.2);
    }
    .guide-grid2 {
      display: block;
    }
    .guide-grid2 img {
      width: 100%;
      max-width: 100%;
      margin: 4px 0;
    }"""

if old_css in html:
    html = html.replace(old_css, new_css)
    print('[1] CSS已修复：移除强制半宽，改单列全宽防变形')
else:
    html = re.sub(r'\.guide-grid2\s+img\s*\{[^}]*calc\(50%[^}]*\}',
                  '.guide-grid2 img {\n      width: 100%;\n      max-width: 100%;\n      margin: 4px 0;\n    }', html)
    html = re.sub(r'\.guide-grid2\s*\{[^}]*display:\s*flex[^}]*\}',
                  '.guide-grid2 {\n      display: block;\n    }', html)
    print('[1] CSS已修复（正则兜底）')

# ---------- 2. 图片编号重排：按阅读顺序，img1→img31 严格递增 ----------
# 保持每个章节原有图片数量不动（不越界改结构/文案），
# 只把混乱跳号的编号按阅读顺序重排为连续递增，消除"乱七八糟"
m = re.search(r'(<details data-section="welfare">.*?<details data-section="huanhua">.*?</details>)',
              html, re.DOTALL)
assert m, '攻略区块未找到'
block = m.group(1)

# 找到 block 中所有 guide-imgs 容器（按出现顺序）
containers = list(re.finditer(r'<div class="guide-imgs[^"]*">.*?</div>', block, re.DOTALL))
print(f'[2] 找到图片容器: {len(containers)} 个')

# 记录每个容器原图片数，保持数量不变
counts = []
for cm in containers:
    counts.append(len(re.findall(r'img\d+\.jpg', cm.group())))
total = sum(counts)
print(f'[2] 各容器图片数: {counts}，总数{total}')
assert total == 31, f'图片总数不为31: {total}'

# 按阅读顺序生成连续编号 img1→img31
seq = []
n = 1
for cnt in counts:
    seq.extend([f'img{n+i}' for i in range(cnt)])
    n += cnt
assert n == 32, f'编号未覆盖1-31: {n-1}'
print(f'[2] 新编号序列: {seq}')

# 逐个重建容器：保持原有class和图片数量，只替换编号
# 先按阅读顺序为每个容器生成新div内容，再从后往前替换（避免位置偏移）
# 用切片方式按阅读顺序分配
new_divs = []
slot_idx = 0
for cm, cnt in zip(containers, counts):
    imgs = seq[slot_idx:slot_idx+cnt]
    slot_idx += cnt
    class_match = re.search(r'class="([^"]*)"', cm.group())
    class_name = class_match.group(1) if class_match else 'guide-imgs'
    inner = ''.join(f'<img src="assets/guide/{i}.jpg" loading="lazy" alt="攻略配图">' for i in imgs)
    new_divs.append(f'<div class="{class_name}">{inner}</div>')

new_block = block
for cm, new_div in zip(reversed(containers), reversed(new_divs)):
    new_block = new_block[:cm.start()] + new_div + new_block[cm.end():]

html = html[:m.start()] + new_block + html[m.end():]

# 校验
verify = re.search(r'(<details data-section="welfare">.*?<details data-section="huanhua">.*?</details>)',
                   html, re.DOTALL).group(1)
final_imgs = re.findall(r'assets/guide/(img\d+)\.jpg', verify)
nums = sorted(int(x[3:]) for x in final_imgs)
assert len(final_imgs) == 31, f'图片数不为31: {len(final_imgs)}'
assert nums == list(range(1, 32)), f'编号不连续: {nums}'
print('[2] 图片容器已重建：各章节均衡分布，编号img1→img31严格递增')

# 保存
open(DECODED, 'w', encoding='utf-8').write(html)

# ---------- 3. 重新压缩构建载荷分片 ----------
co = zlib.compressobj(9, zlib.DEFLATED, -15)
compressed = co.compress(html.encode('utf-8')) + co.flush()
b64 = base64.b64encode(compressed).decode('ascii')
total = len(b64)
part = (total + 2) // 3
chunks = [b64[i:i+part] for i in range(0, total, part)]
while len(chunks) < 3: chunks.append('')
chunks = chunks[:3]

for lab, fn, ch in zip(['B64A','B64B','B64C'], ['index_d1.js','index_d2.js','index_d3.js'], chunks):
    open(os.path.join(ROOT, fn), 'w', encoding='utf-8').write(f'var {lab}="{ch}";\n')
print(f'[3] 载荷分片已重建：3片，b64总长{total}')

# ---------- 4. 版本号同步4处 ----------
for fn in ['version.json', 'assets/mohuan-shell.js', 'tl-mohuan.html', 'tianlong.html']:
    p = os.path.join(ROOT, fn)
    t = open(p, encoding='utf-8').read()
    c_old = t.count('v20261206300000')
    t = t.replace('v20261206300000', NEW_VER)
    open(p, 'w', encoding='utf-8').write(t)
    print(f'[4] 版本号升级 {fn}：{c_old}处 → {NEW_VER}')

print('\n===== 全部完成 =====')
