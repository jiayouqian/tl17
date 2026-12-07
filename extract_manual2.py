import zlib, base64, re, os

ROOT = r"F:\天龙传奇推广链接"
b64 = ""
for fn in ["index_d1.js", "index_d2.js", "index_d3.js"]:
    t = open(os.path.join(ROOT, fn), encoding="utf-8").read()
    m = re.search(r'="([A-Za-z0-9+/=]*)"', t)
    b64 += m.group(1)
html = zlib.decompress(base64.b64decode(b64), -15).decode("utf-8")

open(r"C:\Users\123\AppData\Local\Temp\payload_decoded.html", "w", encoding="utf-8").write(html)

# 找 manual 位置
idx = html.find('id="manual"')
print(f"manual位置: {idx}")
if idx > 0:
    # 打印前后各200字符看结构
    print("--- 上下文 ---")
    print(html[idx-50:idx+300])

# 统计分区
details = re.findall(r'data-section="([^"]+)"', html)
print(f"data-section: {details}")

containers = list(re.finditer(r'<div class="guide-imgs[^"]*">.*?</div>', html, re.DOTALL))
counts = [len(re.findall(r'img\d+\.jpg', cm.group())) for cm in containers]
print(f"containers: {len(containers)}, counts: {counts}, 总图: {sum(counts)}")
