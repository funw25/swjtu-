# -*- coding: utf-8 -*-
"""Add per-module compile tables (代码1/2/3) to section 二."""
import copy
import sys
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

PATH = r'C:\Users\fnw\Desktop\shudianshiyan_3\report\W2C5_2025112297_exp3_pr.docx'
OUT = sys.argv[1] if len(sys.argv) > 1 else PATH
TBL = 10.5
doc = Document(PATH)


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


def write(para, text, size=TBL, bold=False):
    for r in list(para.runs):
        r._r.getparent().remove(r._r)
    run = para.add_run(text)
    run.font.size = Pt(size)
    run.font.bold = bold
    set_fonts(run)


cap_ref = [p for p in doc.paragraphs if p.text.startswith('表 1-1')][0]
compile_tbl = None
for t in doc.tables:
    if t.cell(0, 0).text.strip() == 'Top-level Entity name':
        compile_tbl = t
assert compile_tbl is not None

HEAD = ('Top-level Entity name', 'Family', 'Device')
MID = ('Total logic elements', 'Total registers', 'Total pins')
BOT = ('Total memory bits', 'Embedded Multiplier 9-bit elements', 'Total PLLs')


def insert_caption(anchor_el, text):
    new_p = copy.deepcopy(cap_ref._p)
    for child in list(new_p):
        if child.tag != qn('w:pPr'):
            new_p.remove(child)
    anchor_el.addprevious(new_p)
    para = Paragraph(new_p, cap_ref._parent)
    write(para, text)
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_before = Pt(8)
    para.paragraph_format.space_after = Pt(2)
    return para


def insert_table(anchor_el, entity, le, reg, pins):
    t = doc.add_table(rows=6, cols=3)
    try:
        t.style = 'Table Grid'
    except Exception:
        pass
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    rows = [
        HEAD, (entity, 'Cyclone IV E', 'EP4CE6E22C8'),
        MID, (le, reg, pins),
        BOT, ('0 / 276,480 ( 0 % )', '0 / 30 ( 0 % )', '0 / 2 ( 0 % )'),
    ]
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = t.cell(r_i, c_i)
            cell.width = Cm(4.6)
            para = cell.paragraphs[0]
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            write(para, val, bold=(r_i % 2 == 0))
    anchor_el.addprevious(t._tbl)
    return t


# ---- build from the right: 表2-3 -> 表2-2 -> 表2-1 ----
cap23 = insert_caption(compile_tbl._tbl, '表 2-3　代码 3 顶层整机（顶层实体 W2C5_2025112297_exp3_3）')

t22 = insert_table(cap23._p, 'W2C5_2025112297_exp3_2', '6 / 6,272 ( < 1 % )', '0', '10 / 92 ( 11 % )')
cap22 = insert_caption(t22._tbl, '表 2-2　代码 2 译码器单独编译（顶层实体 W2C5_2025112297_exp3_2）')

t21 = insert_table(cap22._p, 'W2C5_2025112297_exp3_1', '3 / 6,272 ( < 1 % )', '3', '5 / 92 ( 5 % )')
cap21 = insert_caption(t21._tbl, '表 2-1　代码 1 计数器单独编译（顶层实体 W2C5_2025112297_exp3_1）')

# ---- rewrite the two note paragraphs ----
notes = [p for p in doc.paragraphs if p.text.startswith('上表为引脚锁定后全编译')]
note1 = notes[0]
write(note1, '三张表分别是三个文件单独设为顶层实体后全编译（Compile Design）的 Flow Summary，'
             'Flow Status 均为 Successful，0 个错误。代码 1 只有计数器：3 个逻辑单元、3 个寄存器、5 个引脚'
             '（clk、en、Q[2:0]）。代码 2 只有译码器：6 个逻辑单元、0 个寄存器、10 个引脚'
             '（x[2:0]、codeout[6:0]），纯组合逻辑不含触发器。代码 3 为顶层整机：9 个逻辑单元、3 个寄存器、'
             '12 个引脚，逻辑单元数正好等于前两者之和（3+6=9），触发器全部来自计数器的 Q[2:0]；'
             '引脚数由 5+10=15 降到 12，是因为 Q 在层次内部直接接到译码器的 x，不必再单独引出。'
             '三个工程均不使用片内存储器、硬件乘法器与锁相环。', size=12)
notes2 = [p for p in doc.paragraphs if p.text.startswith('编译出现的告警')]
if notes2:
    write(notes2[0], '编译出现的告警有两类：一是 Q[2:0] 占用的 PIN_6（ASDO）与 PIN_8（nCSO）属于双功能配置引脚，'
                     '已在工程中把这几个引脚设为 Use as regular I/O（等价 QSF 赋值见第三部分）；'
                     '二是 Timing Analyzer 提示时钟未加约束，本实验的 clk 由实验箱的 clk0 或手动脉冲提供，'
                     '不做时序约束，不影响功能验证。单独编译代码 2 时，x[2:0] 没有引脚锁定，'
                     '由 Fitter 自动分配，因此该表的引脚号不作为锁定依据。', size=12)

doc.save(OUT)
print('ok')
