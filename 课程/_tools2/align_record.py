# -*- coding: utf-8 -*-
"""Align sections 六/七 of the summary report with the handwritten lab record."""
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

import sys
P = r'C:\Users\fnw\Desktop\shudianshiyan_3\report\W2C5_2025112297_exp3.docx'
OUT = sys.argv[1] if len(sys.argv) > 1 else P
BODY = 12
TBL = 10.5
doc = Document(P)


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
    pPr = para._p.get_or_add_pPr()
    rPr = pPr.find(qn('w:rPr'))
    if rPr is None:
        rPr = OxmlElement('w:rPr')
        pPr.append(rPr)
    for tag in ('w:sz', 'w:szCs'):
        el = rPr.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            rPr.append(el)
        el.set(qn('w:val'), str(int(size * 2)))


def find(prefix):
    for p in doc.paragraphs:
        if p.text.startswith(prefix):
            return p
    raise SystemExit('not found: ' + prefix)


def lose(prefix, text):
    write(find(prefix), text)


# ---------- 六（3）：按记录改写 ----------
lose('（3）上板观察与时间关系',
     '（3）上板观察与时间关系。把 clk 接到实验箱 CLK0，clk0 由 1 Hz 逐档升到 1024 Hz，记录到的现象是：'
     '随频率升高，流水灯的移动速度变快；各档下的灯序与表 6-2 一致，始终每 7 个节拍循环一次。'
     '节拍时间由频率决定，每格时间为 1/f，循环时间为 7/f，换算结果见表 6-3。'
     '1 Hz 时每格 1 s、循环 7 s；1024 Hz 时每格 0.98 ms、循环 6.8 ms，两者相差 1024 倍，'
     '与观察到的速度差异对应。每格时间短到人眼分辨不出时，逐格移动在视觉上连成一条亮带。')

# ---------- 表 6-3 题注 ----------
lose('表 6-3', '表 6-3　clk0 频率与每格时间、循环时间的换算关系')

# ---------- 表 6-3 重建为三列 ----------
old = None
for t in doc.tables:
    if t.cell(0, 0).text.strip() == 'clk0 频率':
        old = t
assert old is not None

header = ('clk0 频率', '每格时间（1/f）', '循环一次（7/f）')
rows = [
    ('1 Hz', '1 s', '7 s'),
    ('2 Hz', '0.5 s', '3.5 s'),
    ('10 Hz', '0.1 s', '0.7 s'),
    ('100 Hz', '10 ms', '70 ms'),
    ('1024 Hz', '0.98 ms', '6.8 ms'),
    ('PULSE（手动）', '每按一次一格', '按 7 次'),
    ('Key0（按键）', '由按动时刻决定', '—'),
]
new = doc.add_table(rows=len(rows) + 1, cols=3)
try:
    new.style = 'Table Grid'
except Exception:
    pass
new.alignment = WD_TABLE_ALIGNMENT.CENTER
widths = (Cm(4.0), Cm(4.6), Cm(4.2))
for r_i, row in enumerate([header] + rows):
    for c_i, val in enumerate(row):
        cell = new.cell(r_i, c_i)
        cell.width = widths[c_i]
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        write(para, val, size=TBL, bold=(r_i == 0))
old._tbl.addprevious(new._tbl)
old._tbl.getparent().remove(old._tbl)

# ---------- 六（4）：按记录改写 ----------
lose('（4）一致性与偏差核对',
     '（4）一致性与偏差核对。表 6-2 的 7 行数据与仿真波形在灯序、亮灯个数、亮窗位置上逐行一致，'
     '没有出现某一位常亮或常灭，说明译码码表与引脚的对应关系正确。clk0 接 PULSE 时，'
     '每发一个有效脉冲灯前进一格并保持不动，LED16～LED10 同时切换，符合单脉冲源的行为。'
     'clk0 接 Key0 时出现偏差：key=1 期间灯持续前进，key=0 后不再变化。'
     '原因是按键接在时钟端后，时钟不再是干净的单脉冲，按下与保持期间的触点抖动和干扰被当作多个上升沿，'
     'Q 连续加 1，于是灯连续前进；松开后时钟停在高电平，没有新的上升沿，灯停在当前格。'
     '该偏差来自时钟信号质量，计数器与译码器本身工作正常。')

# ---------- 七 ③：改为实际使用的 Key0 ----------
lose('③ clk 改接 Key2',
     '③ 按验收要求准备把 clk 接到 Key2 时，查引脚表发现 Key2 与 LED10 共用同一焊盘 PIN_30，'
     '而该引脚已分配给 codeout[0]，直接改会报 Can\'t place multiple pins assigned to pin location；'
     '若必须接 Key2，需要临时把 codeout[0] 改到 LED17（PIN_13）。'
     '实际测试时把 clk 接到了 Key0（Key0/SW0/LED8，PIN_24），该引脚在引脚表中标注为 Input only，'
     '只能作输入，用作时钟输入既不与其他输出争用引脚，也不需要改动 codeout 的分配。')

doc.save(OUT)
print('saved', OUT)

