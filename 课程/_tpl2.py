import docx, io
from docx.table import Table
from docx.text.paragraph import Paragraph
d = docx.Document(r"C:\Users\fnw\Downloads\预习报告模板-数字电子技术实验202609.docx")
out = io.open(r"C:\Users\fnw\Desktop\shudianshiyan_3\_tpl2.txt","w",encoding="utf-8")
ti=0
for child in d.element.body.iterchildren():
    tag=child.tag.split('}')[-1]
    if tag=='p':
        p=Paragraph(child,d)
        out.write(f"[{p.style.name}] {p.text}\n")
    elif tag=='tbl':
        tb=Table(child,d)
        out.write(f"--- TABLE {ti} rows={len(tb.rows)} cols={len(tb.columns)}\n")
        for r in tb.rows:
            out.write("   | " + " | ".join(c.text.strip() for c in r.cells) + "\n")
        ti+=1
out.close()
print("ok")
