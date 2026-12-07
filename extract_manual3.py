import zlib, base64, re, os

ROOT = r"F:\天龙传奇推广链接"
b64 = ""
for fn in ["index_d1.js", "index_d2.js", "index_d3.js"]:
    t = open(os.path.join(ROOT, fn), encoding="utf-8").read()
    m = re.search(r'="([A-Za-z0-9+/=]*)"', t)
    b64 += m.group(1)
html = zlib.decompress(base64.b64decode(b64), -15).decode("utf-8")

start = html.find('<div class="page" id="manual">')
# 找下一个同级 .page 或结尾
end = html.find('<div class="page"', start + 10)
if end == -1:
    end = html.find('</body>', start)
manual = html[start:end]

open(r"F:\天龙传奇推广链接\_manual_section.html", "w", encoding="utf-8").write(manual)
print(f"manual长度: {len(manual)} 字符")
print(f"行数: {manual.count(chr(10))}")
print(f"已写入 _manual_section.html")
