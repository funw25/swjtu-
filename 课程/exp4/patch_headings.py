# -*- coding: utf-8 -*-
"""给模板中的各级标题段落加 keep_with_next，避免标题孤立在页底。"""
p = "build_docx.py"
s = open(p, encoding="utf-8").read()

anchor = '''a7 = find_par("3、仿真结果分析")'''
addition = anchor + '''

# 标题与后文同页
for _p in (a1, a2, a3, a4, a5, a6, a7):
    _p.paragraph_format.keep_with_next = True
for _p in doc.paragraphs:
    if _p.text.strip().startswith("一、电路设计"):
        _p.paragraph_format.keep_with_next = True
        break
'''
if anchor in s and "标题与后文同页" not in s:
    s = s.replace(anchor, addition, 1)
    open(p, "w", encoding="utf-8").write(s)
    print("patched headings")
else:
    print("skip")
