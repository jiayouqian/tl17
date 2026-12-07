import docx, sys, io

src = r"c:\Users\123\.trae-cn\attachments\0ea05cf8-a1a0-4c4e-a41a-2bb6890b22cb_ca8f6374-e68a-47a2-98db-8b8de1d64c91_最强天龙17职业国语版新手攻略  本地文档.docx"

doc = docx.Document(src)
lines = []

# 段落与标题
for p in doc.paragraphs:
    t = p.text.strip()
    if not t:
        continue
    style = p.style.name if p.style else ""
    if style.startswith("Heading") or style.startswith("标题"):
        lines.append(f"[{style}] {t}")
    else:
        lines.append(t)

# 表格
for ti, table in enumerate(doc.tables):
    lines.append(f"\n=== TABLE {ti} ({len(table.rows)}行 x {len(table.columns)}列) ===")
    for row in table.rows:
        cells = [c.text.strip() for c in row.cells]
        lines.append(" | ".join(cells))
    lines.append(f"=== END TABLE {ti} ===\n")

out = "\n".join(lines)
outpath = r"C:\Users\123\AppData\Local\Temp\docx_content.txt"
with open(outpath, "w", encoding="utf-8") as f:
    f.write(out)

print(f"段落行数: {len(lines)}")
print(f"字符数: {len(out)}")
print(f"表格数: {len(doc.tables)}")
print(f"已写入: {outpath}")
