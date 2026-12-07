import zlib, base64, re, os

ROOT = r"F:\天龙传奇推广链接"
b64 = ""
for fn in ["index_d1.js", "index_d2.js", "index_d3.js"]:
    t = open(os.path.join(ROOT, fn), encoding="utf-8").read()
    m = re.search(r'="([A-Za-z0-9+/=]*)"', t)
    b64 += m.group(1)
html = zlib.decompress(base64.b64decode(b64), -15).decode("utf-8")

# 提取 #manual 内的攻略区（从 <div id="manual" 到对应结束）
m = re.search(r'<div id="manual".*?(?=<div id="(?:home|loader)"|<script)', html, re.DOTALL)
manual = m.group(0) if m else ""

out = r"F:\天龙传奇推广链接\_manual_section.html"
open(out, "w", encoding="utf-8").write(manual)

# 统计结构
containers = list(re.finditer(r'<div class="guide-imgs[^"]*">.*?</div>', manual, re.DOTALL))
counts = [len(re.findall(r'img\d+\.jpg', cm.group())) for cm in containers]
details = re.findall(r'<details[^>]*data-section="([^"]+)"[^>]*>', manual)
heads = re.findall(r'<h3[^>]*>(.*?)</h3>', manual, re.DOTALL)

print(f"manual长度: {len(manual)}")
print(f"containers: {len(containers)}, counts: {counts}, 总图: {sum(counts)}")
print(f"details分区: {details}")
print(f"h3标题数: {len(heads)}")
print(f"已写入: {out}")
