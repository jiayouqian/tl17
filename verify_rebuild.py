# -*- coding: utf-8 -*-
import zlib, base64, re, os
ROOT = r'F:\天龙传奇推广链接'

b64 = ""
for fn in ["index_d1.js","index_d2.js","index_d3.js"]:
    t = open(os.path.join(ROOT,fn), encoding="utf-8").read()
    m = re.search(r'="([A-Za-z0-9+/=]*)"', t)
    b64 += m.group(1) if m else ""
html = zlib.decompress(base64.b64decode(b64), -15).decode("utf-8")

# 1. manual 块定位
s = html.find('<div class="page" id="manual">')
e = html.find('</body>', s)
blk = html[s:e]
print(f"[1] manual块长度: {len(blk)} 字符")

# 2. 图片校验
imgs = re.findall(r'assets/guide/(img\d+)\.jpg', blk)
nums = sorted(int(x[3:]) for x in imgs)
print(f"[2] 图片数: {len(imgs)}  编号连续: {nums == list(range(1,32))}")

# 3. 分区校验
for sec in ["welfare","strategy","recharge","huanhua"]:
    m = re.search(r'<details data-section="'+sec+r'">.*?</details>', blk, re.DOTALL)
    print(f"[3] {sec}: {'存在' if m else '缺失'}  ({len(m.group()) if m else 0}字符)")

# 4. 关键数据抽样（严格对齐手册）
checks = {
    "修炼节点69/74/79/84/89/94/99": "69 / 74 / 79 / 84 / 89 / 94 / 99",
    "帮贡10万": "10万",
    "宝石75颗": "75颗",
    "五色神石30450": "30450",
    "神器290神符": "290神符",
    "暗器2850修炼石": "2850",
    "武魂太白太岁太阴太阳": "太白、太岁、太阴、太阳",
    "绶印8星位": "乾、巽、坎、艮、坤、震、离、兑",
    "名望蓝田紫髓雕龙鲲鹏": "蓝田令牌",
    "经脉12英雄谱": "12个英雄谱",
    "经脉1800万银两": "1800万银两",
    "突破丹每周2个共240": "240颗",
    "元神丹1200": "1200颗",
    "龙纹1-99约4000": "4000",
    "神兽6个": "6个神兽",
    "神兽元神550": "550",
    "家园300绑元": "300绑元",
    "重楼肩126关": "126关",
    "重楼肩500关破天": "500关",
    "神秘商店每周一0点": "每周一0点",
    "总累充每日累充": "总累充和每日累充",
}
print("[4] 关键数据抽样：")
allok = True
for name, kw in checks.items():
    ok = kw in blk
    if not ok: allok = False
    print(f"    {'✓' if ok else '✗'} {name}")
print(f"[4] 数据完整性: {'全部通过' if allok else '有缺失'}")

# 5. 版本号一致性
print("[5] 版本号一致性（应全部为 v20261207400000）：")
for fn in ["version.json","assets/mohuan-shell.js","tl-mohuan.html","tianlong.html","index_d1.js","index_d2.js","index_d3.js"]:
    t = open(os.path.join(ROOT,fn), encoding="utf-8").read()
    c_new = t.count("v20261207400000")
    c_old = t.count("v20261207300000")
    print(f"    {fn}: 新={c_new} 旧={c_old}")

# 6. 无emoji标题校验
emojis = re.findall(r'(🎁|📖|🔥|🎉|⭐|✨)', blk)
print(f"[6] emoji标题残留: {len(emojis)} 个")

# 7. 样式类校验
for cls in ["guide-sec","guide-tip","guide-list","guide-step","premium-card"]:
    print(f"    .{cls}: {'✓' if cls in blk else '✗'}")
