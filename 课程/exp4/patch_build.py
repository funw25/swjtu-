# -*- coding: utf-8 -*-
"""对 build_docx.py 做定点修补（表宽、表内不断行、图 5 分段引用）。"""
p = "build_docx.py"
s = open(p, encoding="utf-8").read()

reps = []

reps.append((
    "cur = Cursor(t1._tbl)",
    "set_col_widths(t1, [5.4, 4.4, 4.4])\nkeep_table_together(t1)\n\ncur = Cursor(t1._tbl)",
))

reps.append((
    "            set_cell(t2.cell(i + 1, base + off), val)\n",
    "            set_cell(t2.cell(i + 1, base + off), val)\n\n"
    "set_col_widths(t2, [2.2, 2.3, 2.5, 0.5, 2.2, 2.3, 2.5])\n"
    "keep_table_together(t2)\n",
))

reps.append((
    '"清零期间 co=0。"',
    '"清零期间 co=0（图 5（a）最左端）。"',
))

reps.append((
    '"一致。加计数与减计数共用同一个终值判断，只是取的端点不同。"',
    '"一致（图 5（b）左半段）。加计数与减计数共用同一个终值判断，只是取的端点不同。"',
))

reps.append((
    '"570 ns 的上升沿 Q 由 1 变为 10，说明置数之后的计数方向仍由 upd 决定，置数值本身不改变方向。"',
    '"570 ns 的上升沿 Q 由 1 变为 10，说明置数之后的计数方向仍由 upd 决定，置数值本身不改变方向"\n'
    '     "（图 5（b）右半段）。"',
))

for a, b in reps:
    if a in s:
        s = s.replace(a, b, 1)
    else:
        print("MISS:", a[:70].replace("\n", " "))

# 分节符：把「四、电路仿真及分析」之前的空段设为第 2 节结尾，
# 使第四节内容与标题同处第 3 节，避免标题孤立在页底
move = '''
# ---------------------------------------------------------------- 移动分节符
W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def find_par(prefix):
    for p in doc.paragraphs:
        if p.text.strip().startswith(prefix):
            return p
    raise KeyError(prefix)


four = find_par("四、电路仿真及分析")._p
carriers = []
for p in doc.paragraphs:
    pPr = p._p.find(W_NS + "pPr")
    if pPr is not None and pPr.find(W_NS + "sectPr") is not None:
        carriers.append(p._p)
# 文档顺序中位于「四」之后的分节符，属于第四节的开头，移到「四」之前
order = list(doc.element.body.iterchildren())
idx_four = order.index(four)
after = None
for c in carriers:
    if order.index(c) > idx_four:
        after = c
        break
if after is not None:
    pPr_after = after.find(W_NS + "pPr")
    sect = pPr_after.find(W_NS + "sectPr")
    new_p = OxmlElement("w:p")
    new_pPr = OxmlElement("w:pPr")
    new_pPr.append(sect)
    new_p.append(new_pPr)
    four.addprevious(new_p)
    after.getparent().remove(after)
'''
s = s.replace("doc.save(OUT)", move + "\ndoc.save(OUT)")
open(p, "w", encoding="utf-8").write(s)
print("patched")
