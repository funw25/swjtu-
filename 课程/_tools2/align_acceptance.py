# -*- coding: utf-8 -*-
"""Align the report with the teacher's acceptance requirements."""
import copy
import shutil
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
from docx.enum.text import WD_ALIGN_PARAGRAPH

OFF = r'C:\Users\fnw\Desktop\shudianshiyan_3\report\W2C5_2025112297_exp3_pr.docx'
V2 = r'C:\Users\fnw\Desktop\shudianshiyan_3\report\W2C5_2025112297_exp3_pr_v2.docx'

# v2 is the version with the three compile tables -> make it the official file
shutil.copyfile(V2, OFF)
doc = Document(OFF)
TBL = 10.5
BODY = 12


def set_fonts(run, ascii_font='Times New Roman', ea_font='宋体'):
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.insert(0, rFonts)
    rFonts.set(qn('w:ascii'), ascii_font)
    rFonts.set(qn('w:hAnsi'), ascii_font)
    rFonts.set(qn('w:eastAsia'), ea_font)
    rFonts.set(qn('w:cs'), ascii_font)


def write(para, text, size=BODY, bold=False):
    for r in list(para.runs):
        r._r.getparent().remove(r._r)
    run = para.add_run(text)
    run.font.size = Pt(size)
    run.font.bold = bold
    set_fonts(run)


def append(para, text, size=BODY, bold=False):
    run = para.add_run(text)
    run.font.size = Pt(size)
    run.font.bold = bold
    set_fonts(run)


def bg(para, ind_left=420):
    p = para._p.get_or_add_pPr()
    ps = p.find(qn('w:pStyle'))
    if ps is None:
        ps = OxmlElement('w:pStyle')
        p.insert(0, ps)
    ps.set(qn('w:val'), '9')
    ind = p.find(qn('w:ind'))
    if ind is None:
        ind = OxmlElement('w:ind')
        p.append(ind)
    ind.set(qn('w:left'), str(ind_left))
    ind.set(qn('w:leftChars'), '200')
    ind.set(qn('w:firstLine'), '0')
    ind.set(qn('w:firstLineChars'), '0')
    return para


def new_after(ref, text=''):
    new_p = copy.deepcopy(ref._p)
    for child in list(new_p):
        if child.tag != qn('w:pPr'):
            new_p.remove(child)
    ref._p.addnext(new_p)
    para = Paragraph(new_p, ref._parent)
    if text:
        write(para, text)
    return para


# ---------- 1. 表 4-1：补 1024 Hz 与 Key2 两种工况 ----------
t4 = None
for t in doc.tables:
    if t.cell(0, 0).text.strip() == 'clk0 频率':
        t4 = t
assert t4 is not None, 'table 4-1 not found'

for c_i, val in enumerate(('1024 Hz', '0.98 ms', '6.8 ms', '只见一条亮带，位置几乎不变')):
    cell = t4.cell(5, c_i)
    cell.width = Cm((3.0, 3.2, 3.2, 4.6)[c_i])
    para = cell.paragraphs[0]
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_i < 3 else WD_ALIGN_PARAGRAPH.LEFT
    write(para, val, size=TBL)

row = t4.add_row()
vals = ('Key2（按键，手动）', '每次按动不确定', '—',
        '触点抖动使 Q 一次跳过多个状态，灯效跳跃、不连续')
for c_i, val in enumerate(vals):
    cell = row.cells[c_i]
    cell.width = Cm((3.0, 3.2, 3.2, 4.6)[c_i])
    para = cell.paragraphs[0]
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_i < 3 else WD_ALIGN_PARAGRAPH.LEFT
    write(para, val, size=TBL)

# ---------- 2. 表 4-1 之后补“上板验收要点” ----------
anchor = Paragraph(t4._tbl, t4._tbl.getparent())
tip = new_after(anchor, '')
bg(tip)
write(tip, '上板验收要点（按验收要求逐项观察并记录现象）。'
           '① clk0 设到 1～2 Hz：亮窗每 0.5～1 s 移动一格，7 s 循环一次，逐格核对灯序与表 1-1；'
           '② clk0 由 1 Hz 逐级升到 1024 Hz：移动随之加快，超过约 100 Hz 后单格不可分辨，'
           '只剩一条位置基本不动的亮带；'
           '③ clk0 设到 PULSE：每按一次产生一个上升沿，Q 加 1、灯移动一格，可单步核对 Q 与 codeout；'
           '④ clk 改接 Key2：按四、3 第（4）条的引脚改法重新全编译并下载，按动 Key2 观察跳格现象。')

# ---------- 3. 四、3（4）补 Key2 的引脚冲突处理 ----------
target = [p for p in doc.paragraphs if p.text.startswith('（4）clk 改接按键 Key2')]
assert target, 'paragraph (4) not found'
append(target[0],
       '上板前需注意引脚冲突：clk 现占用 PIN_88（CLK0），改接 Key2 时要改到 PIN_30，'
       '而 PIN_30 同时是 LED10 的焊盘、已分配给 codeout[0]，两个信号占用同一引脚时 Fitter 会报 '
       'Can\'t place multiple pins assigned to pin location。处理办法是这一次测试把 codeout[0] 临时改到 '
       'LED17（PIN_13，已在工程中设为普通 I/O），测试结束后把 clk 改回 PIN_88、codeout[0] 改回 PIN_30，'
       '再重新全编译。')

doc.save(OFF)
print('saved', OFF)
