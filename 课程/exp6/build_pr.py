# -*- coding: utf-8 -*-
"""按预习报告模板生成实验6预习报告 W2C5_2025112297_exp6_pr.docx
内容来自 exp6 工程的实际编译报告（Quartus 18.1 Lite）与 ModelSim 10.5b 功能仿真结果，
截图位置留灰色占位段落。"""
import os
import re
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

TPL = r"C:\Users\fnw\Downloads\预习报告模板-数字电子技术实验202609.docx"
ROOT = r"C:\Users\fnw\Desktop\shudianshiyan_3"
OUT = os.path.join(ROOT, "exp6", "W2C5_2025112297_exp6_pr.docx")
IMG = os.path.join(ROOT, "exp6", "img")

BASE = "W2C5_2025112297_exp6"

doc = docx.Document(TPL)

T_HEAD = doc.tables[0]
T_COMPILE = doc.tables[1]
T_PIN = doc.tables[2]


def norm(s):
    """排版规则：中文与数字、西文之间不留空格；数字与单位之间不留空格。
    西文单词之间的空格（Verilog HDL、Quartus Prime）与全角空格（表题分隔）保留。"""
    if not isinstance(s, str):
        return s
    unit = r"(?:Hz|kHz|MHz|GHz|ns|µs|ms|s|V)"
    s = re.sub(r"(?<=\d)[ \t]+(?=" + unit + r")(?![A-Za-z])", "", s)
    s = re.sub(r"(?<=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef])[ \t]+", "", s)
    s = re.sub(r"[ \t]+(?=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef])", "", s)
    return s


_NEXT = ("w:bidi", "w:adjustRightInd", "w:snapToGrid", "w:spacing", "w:ind",
         "w:contextualSpacing", "w:mirrorIndents", "w:suppressOverlap", "w:jc",
         "w:textDirection", "w:textAlignment", "w:textboxTightWrap", "w:outlineLvl",
         "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange")


def no_autospace(p):
    pPr = p._p.get_or_add_pPr()
    for tag in ("w:autoSpaceDE", "w:autoSpaceDN"):
        el = OxmlElement(tag)
        el.set(qn("w:val"), "0")
        pPr.insert_element_before(el, *_NEXT)


def style_run(run, size=12.0, bold=False, name="Times New Roman", east="宋体", color=None, italic=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:eastAsia"), east)
    rFonts.set(qn("w:cs"), name)


class Cursor:
    def __init__(self, element):
        self.el = element

    def add(self, new_el):
        if hasattr(new_el, "_p"):
            new_el = new_el._p
        elif hasattr(new_el, "_tbl"):
            new_el = new_el._tbl
        self.el.addnext(new_el)
        self.el = new_el
        return new_el


def make_par(text, size=12.0, bold=False, align=None, space_before=0, space_after=4,
             east="宋体", name="Times New Roman", style="List Paragraph", keep_next=False,
             color=None, italic=False):
    p = doc.add_paragraph(style=style)
    if align is not None:
        p.alignment = align
    no_autospace(p)
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.keep_with_next = keep_next
    if text:
        run = p.add_run(norm(text))
        style_run(run, size=size, bold=bold, name=name, east=east, color=color, italic=italic)
    return p


def make_image(path, width_cm, space_before=6, space_after=2):
    p = doc.add_paragraph(style="List Paragraph")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.left_indent = Cm(0)
    p.paragraph_format.right_indent = Cm(0)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width_cm))
    return p


GRAY = RGBColor(0x80, 0x80, 0x80)


def placeholder(text, space_before=6, space_after=2):
    p = doc.add_paragraph(style="List Paragraph")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.keep_with_next = True
    no_autospace(p)
    run = p.add_run(norm(text))
    style_run(run, size=10.5, color=GRAY, italic=True)
    return p


def set_col_widths(t, widths):
    t.autofit = False
    for ci, w in enumerate(widths):
        col = t.columns[ci]
        col.width = Cm(w)
        for cell in col.cells:
            cell.width = Cm(w)


def keep_table_together(t, with_keep_next=True):
    for ri, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if ri == 0:
            trPr.append(OxmlElement("w:tblHeader"))
        if with_keep_next and ri < len(t.rows) - 1:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True


def make_table(rows, widths=None, size=10.5, keep=True, row0_empty_last=False):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = t.cell(ri, ci)
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            no_autospace(p)
            run = p.add_run(norm(str(val)))
            style_run(run, size=size, bold=(ri == 0))
    if widths:
        set_col_widths(t, widths)
    keep_table_together(t, with_keep_next=keep)
    return t


def set_cell(cell, text, size=10.5, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    no_autospace(p)
    run = p.add_run(norm(text))
    style_run(run, size=size, bold=bold)


# ---------------------------------------------------------------- 删除模板中的空占位段
KEEP_FROM = "实验报告说明："
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
stop = False
for p in list(doc.paragraphs):
    if p.text.strip().startswith(KEEP_FROM):
        stop = True
    if stop:
        continue
    if p.text.strip() or p.style.name not in ("List Paragraph", "Normal"):
        continue
    pPr = p._p.find(W + "pPr")
    if pPr is not None and pPr.find(W + "sectPr") is not None:
        continue
    p._p.getparent().remove(p._p)

# ---------------------------------------------------------------- 表头
set_cell(T_HEAD.cell(0, 1), "数码管动态扫描显示电路设计", size=12)


def find_par(prefix):
    for p in doc.paragraphs:
        if p.text.strip().startswith(prefix):
            return p
    raise KeyError(prefix)


a1 = find_par("1、电路设计思路")
a2 = find_par("2、电路设计代码")
a3 = find_par("二、编译报告")
a4 = find_par("三、引脚分配表")
a5 = find_par("1、电路测试代码")
a6 = find_par("2、仿真波形")
a7 = find_par("3、仿真结果分析")

for _p in (a1, a2, a3, a4, a5, a6, a7):
    _p.paragraph_format.keep_with_next = True
for _p in doc.paragraphs:
    if _p.text.strip().startswith("一、电路设计"):
        _p.paragraph_format.keep_with_next = True
        break

# 清空“1、电路设计思路”标题与“2、电路设计代码”标题之间的既有段落
_el = a1._p.getnext()
while _el is not None and _el is not a2._p:
    _nxt = _el.getnext()
    if _el.tag == W + "p":
        _pPr = _el.find(W + "pPr")
        if _pPr is None or _pPr.find(W + "sectPr") is None:
            _el.getparent().remove(_el)
    _el = _nxt


# ================================================================ 一、1 设计思路
cur = Cursor(a1._p)

cur.add(make_par(
    "实验要求用 Verilog HDL 设计 3 位数码管动态扫描显示电路，在实验箱的数码管上固定显示学号的后 3 位。"
    "学号 2025112297 的后 3 位为 297（三位均非 0，不需要按学号后几位为 0 时的替换规则），"
    "因此 3 位数码管从左到右依次显示 2、9、7。端口分两类：clk 为扫描时钟，接实验箱可调时钟 CLK1（PIN_89），"
    "指导书说明为简化实验直接用 CLK1 作扫描时钟，不做前置分频；a～g 为段选输出，按实验箱的段信号命名用小写字母，"
    "共阴数码管上高电平点亮；SEG[7:0] 为位选输出，8 位宽、高电平有效，实际只驱动 SEG[2:0]，"
    "SEG[7:3] 恒为 0 以关闭另外 5 位数码管。整个设计用 16 个引脚。")._p)

cur.add(make_par(
    "电路按层次化方法分 4 个源文件。顶层 %s.v 只做例化与连线，不含功能逻辑；"
    "子模块 scan_counter（扫描计数器）、data_mux（数据选择器）、seg7_dec（7 段译码器）各占一个文件。"
    "扫描计数器是模 3 的 2 位计数器，输出扫描相位 cnt，在 clk 上升沿按 0→1→2→0 循环；"
    "数据选择器按 cnt 从 3 个显示数据中选出 1 个作为输出 Y，同时给出被选中位的位选码："
    "cnt=0 时 Y=7、SEG0 有效（板上最右位，个位），cnt=1 时 Y=9、SEG1 有效（十位），"
    "cnt=2 时 Y=2、SEG2 有效（板上最左位，百位）。"
    "整个电路只例化 1 个 7 段译码器，它的输入接数据选择器的输出 Y，3 位数码管分时复用同一组段信号。"
    "这就是“只能使用 1 个 7 段译码器”的实现方式：片内只有一组段码生成逻辑，段信号 a～g 由 Y 唯一决定，"
    "与当前选中哪一位无关，位数增加也不需要增加译码器数量。电路结构见图 1。" % BASE)._p)

cur.add(make_par(
    "计数器取模 3 而不取 2 位计数的自然周期 4。本实验只显示 3 位，若按模 4 计数，第 4 个相位没有对应的数码管，"
    "该相位内 3 位全灭；把扫描时钟降到 1 Hz 时，每秒有 1 秒 3 位数码管都不亮，不满足“任意时候应有 1 位数码管"
    "显示数字”的要求。模 3 让 3 个相位占满整个扫描周期，每位占空比都是 1/3，任何时刻恰好有 1 位被选中；"
    "2 位寄存器表示 0、1、2 三个状态够用，不额外增加计数器位宽，也没有空闲相位。" )._p)

cur.add(make_par(
    "位选极性由实验箱的驱动电路决定。共阴数码管的段信号在数码管引脚上高电平有效；位选信号在数码管引脚上是"
    "低电平有效，但实验箱的位选信号经 NPN 三极管放大并被反相，所以 FPGA 侧输出高电平才点亮该位。"
    "设计按高电平有效处理：SEG=8'b0000_0001 时只有 SEG0 位点亮，SEG=8'b0000_0010 时只有 SEG1 位点亮。"
    "若按低电平有效取反，上板后会出现该亮的不亮、该灭的亮。" )._p)

cur.add(make_image(os.path.join(IMG, "fig_arch.png"), 14.4))
cur.add(make_par("图 1　3 位数码管动态扫描显示电路结构框图", size=10.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=6)._p)

cur.add(make_par(
    "扫描时钟频率决定人眼看到的效果。一个扫描时钟周期只选中 1 位，因此每位点亮时间 ts=1/f，"
    "3 位轮完一遍的刷新周期是 3/f。人眼视觉暂留约 20 ms，3/f 小于 20 ms（即 f>150 Hz）时看不到闪烁，"
    "3 位看上去同时点亮；f 降到 1 Hz 时 ts=1 s，能明显看到 3 位依次单独点亮、每次只有 1 位有数字，"
    "这正是指导书要求用 1 Hz 验证的现象。频率上限由数码管与位驱动电路的切换速度决定，一般只有几 kHz，"
    "扫描频率过高会使亮度下降甚至显示错误，因此不追求高扫描频率。把 CLK1 调到不同档位时，预期现象见表 1。")._p)

cur.add(make_par("表 1　扫描时钟频率与显示现象（3 位扫描，每位占空比 1/3）", size=10.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=2, keep_next=True)._p)
freq_rows = [("扫描时钟 f", "每位点亮 ts=1/f", "3 位刷新周期 3/f", "预期现象"),
             ("1 Hz", "1 s", "3 s", "3 位依次单独点亮，任意时刻恰好 1 位有数字，可逐位核对 2、9、7"),
             ("10 Hz", "0.1 s", "0.3 s", "仍能看出 3 位轮流点亮，闪烁明显，亮度偏低"),
             ("100 Hz", "10 ms", "30 ms", "轮换已接近连续，边缘仍能感到轻微闪烁"),
             ("1 kHz", "1 ms", "3 ms", "看不到轮流过程，3 位同时稳定显示 297，实验常用档位"),
             ("10 kHz 以上", "0.1 ms 以下", "0.3 ms 以下", "亮度明显下降，可能因位驱动电路跟不上而显示错误，不宜使用")]
cur.add(make_table(freq_rows, widths=[2.6, 3.2, 3.2, 5.6], size=9)._tbl)

cur.add(make_par(
    "3 个扫描相位的数据、位选与段码对应关系见表 2。板上位选 SEG0 在最右、SEG2 在最左，所以 SEG0 送个位 7、"
    "SEG1 送十位 9、SEG2 送百位 2。段码按 {a,b,c,d,e,f,g} 的顺序列出，1 表示该段点亮。"
    "其中 2 需要 a、b、d、e、g 五段亮，c、f 灭；9 需要 a、b、c、d、f、g 六段亮，e 灭；7 需要 a、b、c 三段亮，"
    "d、e、f、g 灭。", space_before=6)._p)

cur.add(make_par("表 2　扫描相位、显示数据、位选码与段码的对应关系", size=10.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=2, keep_next=True)._p)
phase_rows = [("cnt", "选中位选", "Y（BCD）", "显示数字", "a b c d e f g", "seg＝{g,f,e,d,c,b,a}"),
              ("0", "SEG0（最右）", "7", "7", "1 1 1 0 0 0 0", "000_0111"),
              ("1", "SEG1（十位）", "9", "9", "1 1 1 1 0 1 1", "110_1111"),
              ("2", "SEG2（最左）", "2", "2", "1 1 0 1 1 0 1", "101_1011"),
              ("3～7", "SEG3～SEG7", "—", "不显示", "段码随 Y 变化但该位无位选", "SEG 对应位恒为 0")]
cur.add(make_table(phase_rows, widths=[1.2, 2.8, 1.9, 1.9, 3.6, 3.2], size=9)._tbl)

cur.add(make_par(
    "代码写法上，扫描计数器是唯一的时序块，敏感列表只写 clk 的上升沿，块内用非阻塞赋值，上电初值用 initial 置 0，"
    "不需要另设复位端。数据选择器与 7 段译码器都是组合逻辑，用 always @(*) 加 case 实现，块首给 Y 与 SEG 赋默认值，"
    "保证所有输入组合下输出都有确定值，不会综合出锁存器。位选码在 case 的每个分支里只置 1 位，其余位保持 0，"
    "所以 SEG[7:3] 在任何相位都是 0，不需要另写清零语句。译码器的输出位序定为 seg={g,f,e,d,c,b,a}，"
    "顶层再用 assign {g,f,e,d,c,b,a}=seg 拆到 7 个引脚；位序写反会造成整位数码管显示错乱，"
    "这是本实验最容易出错的地方。", space_before=6)._p)

cur.add(make_par(
    "提高性实验的“显示数字自动循环移位”可以在现有结构上加 1 个功能切换开关和 1 个 3 位移位寄存器实现："
    "开关选中移位功能时，每次扫描周期结束（cnt 回绕到 0）把 3 个显示数据循环左移 1 位，显示内容由 297 依次变为"
    "972、729、297…，扫描计数器、数据选择器与译码器的结构都不变。基础部分不接这个开关，"
    "以免上板现象与指导书的基本要求混在一起。")._p)

cur.add(make_par(
    "AI 使用说明。本设计的代码、测试文件与本文档初稿由 DeepSeek Harness 生成，模型为 deepseek-flash。"
    "提示词为：“按实验 6 数码管动态扫描显示的要求写 Verilog 代码，学号后 3 位显示 297，3 位动态扫描，"
    "层次化设计，只能使用 1 个 7 段译码器，位信号定义为 8 位并令 SEG[7:3]=0，扫描时钟用实验箱可调时钟 CLK1，"
    "1 Hz 时任意时候应有 1 位数码管显示数字；给出 ModelSim 测试文件与引脚分配表”。"
    "确认方式有四条：用 Quartus Prime 18.1 Lite 对四个源文件全编译，0 个错误，引脚锁定后重新编译仍为 0 个错误；"
    "用 ModelSim 10.5b 做功能仿真，测试文件在每个扫描时钟上升沿打印 cnt、Y、SEG 与 a～g，"
    "打印出的 3 组数据与表 2 逐位一致；按数码管笔画逐段核对 2、9、7 的段码，与表 2 一致；"
    "核对 1 Hz 段的打印结果，SEG 任何时刻只有 1 位为 1。四项通过后才写入本报告。")._p)

# ================================================================ 一、2 设计代码
cur = Cursor(a2._p)
code_items = [
    ("代码 1　顶层　W2C5_2025112297_exp6.v",
     "窗口 %s.v" % BASE,
     "图 2　Quartus 代码窗口中的 %s.v（顶层：例化 3 个子模块并拆分段信号）" % BASE),
    ("代码 2　扫描计数器　W2C5_2025112297_exp6_1.v（scan_counter）",
     "窗口 %s_1.v" % BASE,
     "图 3　Quartus 代码窗口中的 %s_1.v（模 3 扫描计数器）" % BASE),
    ("代码 3　数据选择器　W2C5_2025112297_exp6_2.v（data_mux）",
     "窗口 %s_2.v" % BASE,
     "图 4　Quartus 代码窗口中的 %s_2.v（3 选 1 数据选择与位选译码）" % BASE),
    ("代码 4　7 段译码器　W2C5_2025112297_exp6_3.v（seg7_dec）",
     "窗口 %s_3.v" % BASE,
     "图 5　Quartus 代码窗口中的 %s_3.v（共阴 7 段译码器，全片仅此 1 个）" % BASE),
]
for bi, (title, shot, cap) in enumerate(code_items):
    cur.add(make_par(title, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                     space_before=(6 if bi else 4), space_after=2, keep_next=True)._p)
    cur.add(placeholder("［在此粘贴截图 %d：Quartus %s］" % (bi + 1, shot), space_before=4))
    cur.add(make_par(cap, size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=6)._p)

# ================================================================ 二、编译报告
t1 = T_COMPILE
set_cell(t1.cell(1, 0), BASE)
set_cell(t1.cell(1, 1), "Cyclone IV E")
set_cell(t1.cell(1, 2), "EP4CE6E22C8")
set_cell(t1.cell(3, 0), "5 / 6,272 ( < 1 % )")
set_cell(t1.cell(3, 1), "2")
set_cell(t1.cell(3, 2), "16 / 92 ( 17 % )")
set_cell(t1.cell(5, 0), "0 / 276,480 ( 0 % )")
set_cell(t1.cell(5, 1), "0 / 30 ( 0 % )")
set_cell(t1.cell(5, 2), "0 / 2 ( 0 % )")
set_col_widths(t1, [5.4, 4.4, 4.4])
keep_table_together(t1)

cur = Cursor(t1._tbl)
cur.add(make_par(
    "上表为引脚锁定后全编译（Compile Design）的 Flow Summary，Flow Status 为 Successful，0 个错误、19 条告警。"
    "工程共占用 5 个逻辑单元，其中 2 个触发器就是扫描计数器的 cnt（Total registers=2）；"
    "其余 3 个逻辑单元实现数据选择（3 选 1）、位选译码与 7 段译码的组合逻辑。"
    "Total pins=16，与第三部分引脚表一致：clk 1 个、段信号 a～g 共 7 个、位选 SEG[7:0] 共 8 个。"
    "Total memory bits、Embedded Multiplier 9-bit elements、Total PLLs 均为 0，"
    "设计不使用片内存储器、硬件乘法器和锁相环。", space_before=6)._p)

cur.add(make_par(
    "告警中有两条与显示内容直接相关，需要说明清楚。一是 Warning (13410)：Pin \"a\" 与 Pin \"b\" is stuck at VCC。"
    "学号后 3 位 297 的三个数字里，2、9、7 都要点亮 a 段和 b 段，这两段在整个扫描过程中恒为高电平，"
    "综合器把它直接接到 VCC，不再用逻辑单元驱动，这是显示内容的必然结果，不是引脚接错；"
    "c、d、e、f、g 五段随相位变化，仍由译码逻辑驱动。二是 Warning (13410)：Pin \"SEG[3]\"～\"SEG[7]\" is stuck at GND，"
    "与设计里 SEG[7:3] 恒为 0 一致，这 5 位正是用来关闭未使用的 5 位数码管。"
    "其余告警为 Critical Warning (332012)/(332148)：工程没有 .sdc 时序约束文件，Timing Analyzer 按默认的 1 ns 周期"
    "（即 1000 MHz）估算，因此报 Timing requirements not met，setup slack 为 −0.810 ns、minimum pulse width slack 为"
    " −3.000 ns；同一份时序报告里 clk 的 Fmax 为 552.49 MHz（Slow 1200mV 85C）与 606.06 MHz（Slow 1200mV 0C），"
    "而本实验的扫描时钟最高只到数 kHz，余量在 4 个数量级以上，该负余量不影响功能。"
    "余下为 15714（部分引脚未指定 I/O 标准）、292013（LogicLock 需要授权）、18236（未指定并行处理器数）。")._p)
cur.add(placeholder("［在此粘贴截图 5：全编译成功后的 Flow Summary 面板］"))
cur.add(make_par("图 6　全编译后的 Flow Summary（Flow Status、资源占用、Total pins）",
                 size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=6)._p)

# ================================================================ 三、引脚分配表
T_PIN._tbl.getparent().remove(T_PIN._tbl)
cur = Cursor(a4._p)
pin_rows = [("信号名", "主板器件", "PIN", "", "信号名", "主板器件", "PIN"),
            ("clk", "CLK1 可调时钟", "PIN_89", "", "SEG[0]", "位选 SEG0（最右）", "PIN_119"),
            ("a", "数码管 a 段", "PIN_112", "", "SEG[1]", "位选 SEG1（十位）", "PIN_126"),
            ("b", "数码管 b 段", "PIN_100", "", "SEG[2]", "位选 SEG2（最左）", "PIN_115"),
            ("c", "数码管 c 段", "PIN_104", "", "SEG[3]", "位选 SEG3（关闭）", "PIN_125"),
            ("d", "数码管 d 段", "PIN_111", "", "SEG[4]", "位选 SEG4（关闭）", "PIN_114"),
            ("e", "数码管 e 段", "PIN_106", "", "SEG[5]", "位选 SEG5（关闭）", "PIN_121"),
            ("f", "数码管 f 段", "PIN_110", "", "SEG[6]", "位选 SEG6（关闭）", "PIN_113"),
            ("g", "数码管 g 段", "PIN_103", "", "SEG[7]", "位选 SEG7（关闭）", "PIN_120")]
t2 = make_table(pin_rows, widths=[1.4, 3.3, 1.7, 0.4, 1.9, 3.3, 1.7], size=9)
cur.add(make_par("表 3　引脚锁定分配表（信号名 → 主板器件名 → 引脚号）", size=10.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=2, keep_next=True)._p)
cur.add(t2._tbl)
cur = Cursor(t2._tbl)
cur.add(make_par(
    "分配依据。clk 用指导书指定的可调时钟 CLK1（PIN_89），本实验不做前置分频，扫描频率直接由 CLK1 的档位决定；"
    "段信号 a～g 按实验箱数码管段引脚 1:1 对应，信号名与引脚表上的器件名一致；位选按 SEG0～SEG7 的顺序锁定，"
    "只驱动 SEG[2:0]，SEG[7:3] 虽然不用，也一并锁定到 SEG3～SEG7 的引脚上并恒输出 0，未用的 5 位数码管因此保持关闭。"
    "若不给这 5 位分配引脚，Quartus 会把它们自动放到任意空闲引脚上，反而可能在板上留下不定电平。",
    space_before=6)._p)
cur.add(make_par(
    "位选顺序说明。指导书引脚图上 SEG3 在最左、SEG0 在最右，本实验箱实测也是这样：第一次下载后 2 落在最右的"
    "SEG0 位上，3 位数码管从左到右读成 792，与要求的 297 相反。处理办法是把 3 个显示数据按位选排列重新对号："
    "SEG0（最右）送个位 7、SEG1 送十位 9、SEG2（最左）送百位 2，即 data_mux 里 D0=7、D1=9、D2=2。"
    "改完重新全编译下载，从左到右读作 297。计数器和译码器都不需要改，因为位选排列只影响“哪个相位送哪一位的数据”，"
    "不影响扫描时序与段码。若实验箱上个别数码管损坏，按指导书要求避开该引脚：把 3 个显示数据搬到完好的"
    "3 位上，改 data_mux 中 SEG 的 case 分支与 QSF 中 SEG 的引脚号即可。")._p)
cur.add(make_par(
    "上板注意事项。一是先确认位选极性：下载后若 3 位数码管全不亮或全部同时显示同一个数字的乱码，先检查"
    "位选高有效是否设反，而不是先改段码。二是 CLK1 的频率档位要按表 1 逐档试：1 Hz 档观察逐位轮流点亮的顺序"
    "应为最左 2、中间 9、最右 7（从左到右读 297），且任意时刻只有 1 位亮；升到 1 kHz 档再看 3 位是否同时显示 297。"
    "三是扫描频率不要一味调高，超过位驱动电路的切换能力后亮度会明显下降甚至显示错误。"
    "四是段信号 a～g 与位选的排线不要插反，插反的典型现象是“所有位都显示同一个残缺笔画”。")._p)

# ================================================================ 四、1 测试代码
cur = Cursor(a5._p)
cur.add(make_par(
    "测试文件例化被测模块，把扫描时钟做成可变半周期的时钟，分两段验证指导书要求观察的两种频率。"
    "第 1 段 0～4.6 ms 取半周期 0.5 ms（扫描时钟 1 kHz），与实验箱常用扫描频率一致，覆盖 3 个扫描相位各 1 ms 以上，"
    "可以看清 cnt 的循环、位选的轮换、数据选择器输出 Y 的 7/9/2 轮换和译码后的段码；"
    "第 2 段在 4.6 ms 把半周期改为 0.5 s（扫描时钟 1 Hz），跑到 4.0046 s，覆盖 4 个相位，"
    "用来验证“任意时候应有 1 位数码管显示数字”。两段的激励时序见表 4。" )._p)

cur.add(make_par("表 4　仿真激励时序", size=10.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=2, keep_next=True)._p)
stim = [("时刻", "激励", "验证内容"),
        ("0", "half=0.5 ms，clk 开始翻转（1 kHz）", "3 个相位各 1 ms，核对 cnt、SEG、Y 与 a～g"),
        ("4.6 ms", "half 改为 0.5 s（1 Hz）", "扫描时钟降到 1 Hz，观察逐位单独点亮"),
        ("4.0046 s", "$stop", "1 Hz 下已走过 4 个相位，仿真结束")]
cur.add(make_table(stim, widths=[2.4, 5.6, 6.6], keep=False)._tbl)

cur.add(make_par(
    "测试文件不靠肉眼数格判读波形，而是在每个扫描时钟上升沿延时 1 ns 等组合逻辑稳定后，用 $display 打印扫描相位 cnt、"
    "数据选择器输出 Y、位选码 SEG 与段码 {g,f,e,d,c,b,a}。打印内容包括中间信号 Y，"
    "指导书特别要求除输出引脚电平之外还要观察数据选择器输出 Y：只看 a～g 无法区分是译码错还是选通错，"
    "确认 Y 与 cnt 的对应关系正确，才能判定数据选择器与译码器各自都没有问题。", space_before=6)._p)
cur.add(make_par("代码 5　测试文件　%s_test.v" % BASE, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                 space_before=4, space_after=2, keep_next=True)._p)
cur.add(placeholder("［在此粘贴截图 6：Quartus 中 %s_test.v 的代码窗口］" % BASE, space_before=4))
cur.add(make_par("图 7　Quartus 代码窗口中的 %s_test.v（含标题栏与行号，代码完整）" % BASE,
                 size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=6)._p)

# ================================================================ 四、2 仿真波形
cur = Cursor(a6._p)
cur.add(make_par(
    "仿真环境为 ModelSim（Intel FPGA Starter Edition 10.5b），对 %s_test 做功能仿真，仿真时长 4.0046 s。"
    "波形窗口加入 clk、cnt、SEG、Y 与段信号 a～g，cnt 与 Y 按无符号十进制显示，SEG 按二进制显示。"
    "两段的扫描频率相差 1000 倍，同一条时间轴上无法同时看清，波形分两段截图："
    "图 8（a）取 0～4.6 ms 的 1 kHz 段，图 8（b）取 4.6 ms～4.0046 s 的 1 Hz 段。"
    "截图上应能读出：1 kHz 段 cnt 每 1 ms 走一步、SEG 依次为 00000001/00000010/00000100、"
    "Y 依次为 7/9/2（对应 cnt=0、1、2，即个位、十位、百位）；"
    "1 Hz 段每个相位持续 1 s，任何时刻 SEG 只有 1 位为 1。" % BASE, space_before=4)._p)
cur.add(placeholder("［在此粘贴截图 7：ModelSim 波形窗口 0～4.6 ms，含 clk、cnt、SEG、Y、a～g］"))
cur.add(make_par("图 8（a）　1 kHz 扫描时钟下 0～4.6 ms 的波形（cnt 模 3 循环，位选独热轮换，Y=7/9/2）",
                 size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=8)._p)
cur.add(placeholder("［在此粘贴截图 8：ModelSim 波形窗口 4.6 ms～4.0046 s，1 Hz 扫描］"))
cur.add(make_par("图 8（b）　1 Hz 扫描时钟下的波形（每位持续 1 s，任意时刻 SEG 只有 1 位为 1）",
                 size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=6)._p)

# ================================================================ 四、3 结果分析
cur = Cursor(a7._p)
analysis = [
    "（1）扫描相位 cnt 的循环。1 kHz 段扫描时钟的半周期为 0.5 ms，计数器的上升沿出现在 0.5 ms、1.5 ms、"
    "2.5 ms、3.5 ms、4.5 ms，相邻间隔恒为 1 ms，与 1 kHz 的扫描周期严格相等。cnt 依次为 1、2、0、1、2，"
    "说明计数器按 0→1→2→0 循环，计到 2 之后回到 0 而不是继续计到 3，模 3 有效。",

    "（2）位选的独热轮换。同一段时间里 SEG 只在 00000001（cnt=0）、00000010（cnt=1）、"
    "00000100（cnt=2）三个值之间变化，任何时刻只有 1 位为 1，SEG[7:3] 恒为 00000。"
    "这条结果同时验证了三件事：位选是独热码、"
    "未用的 5 位数码管始终被关闭、把扫描时钟降到 1 Hz 时不会出现全灭的相位。"
    "若计数器误用模 4，这段波形上会出现 SEG=00000000 的第 4 个相位，1 Hz 时每秒有 1 秒不亮，与要求不符。",

    "（3）中间信号 Y 与相位的对应关系。cnt=1 时 Y=9，cnt=2 时 Y=2，cnt=0 时 Y=7，"
    "即个位 7、十位 9、百位 2 分别对应 cnt=0、1、2 三个相位，与表 2 的对应关系逐项吻合。"
    "Y 是数据选择器的输出，它正确才能说明“选通”这一步没有问题；随后段码 a～g 正确，说明“译码”这一步也没有问题。"
    "只看 a～g 无法把这两步分开，这也是指导书要求观察 Y 的原因。",

    "（4）段码核对。Y=7 时打印 {g,f,e,d,c,b,a}=000_0111，只有 a、b、c 亮，正是数字 7 的形状；"
    "Y=9 时为 110_1111，a、b、c、d、f、g 亮，e 灭，是数字 9；Y=2 时为 101_1011，即 a=1、b=1、c=0、"
    "d=1、e=1、f=0、g=1，对应数码管笔画 a、b、d、e、g 亮，是数字 2。三组段码与表 2 逐位一致，"
    "说明译码器的位序 {g,f,e,d,c,b,a} 没有写反。",

    "（5）1 Hz 段的现象。4.6 ms 把半周期改为 0.5 s 后，扫描时钟的上升沿出现在 505 ms、1.505 s、2.505 s、"
    "3.505 s，相邻间隔恒为 1.000 s，即扫描频率 1 Hz。每个相位持续 1 s，位选在 SEG0、SEG1、SEG2 之间每秒切换一次，"
    "SEG 始终只有 1 位为 1，Y 与段码同步变化。这就是“扫描时钟改为 1 Hz 时任意时候应有 1 位数码管显示数字”的仿真证据："
    "任何时刻都恰好有 1 位亮，不会出现 3 位全灭。",

    "（6）每位占空比与亮度。1 kHz 段一个扫描时钟周期只有 1 位被选中、持续 1 ms，3 位轮流一遍共 3 ms，"
    "每位占空比都是 1/3。3 位轮流点亮的平均亮度约为静态驱动的 1/3，这是动态扫描的固有现象；"
    "把扫描频率提到 150 Hz 以上后，刷新周期短于 20 ms，人眼因视觉暂留看不到轮流过程，看到的是 3 位同时显示 297。",

    "（7）与指导书要求的逐条对照。显示内容为学号后 3 位 297，用 3 位数码管；采用层次化设计，顶层只做例化，"
    "功能分布在 3 个子模块中；全片只例化 1 个 7 段译码器，3 位分时复用它；位信号定义为 8 位 SEG[7:0]，"
    "只用低 3 位，SEG[7:3] 恒为 0；扫描时钟取实验箱可调时钟 CLK1，未做前置分频；1 Hz 时任意时刻恰好 1 位点亮。"
    "6 条要求全部满足，引脚分配与表 3 一致。",

    "（8）结论。设计以模 3 计数器、3 选 1 数据选择器和 1 个 7 段译码器实现 3 位数码管动态扫描，"
    "固定显示学号后 3 位 297。Quartus 全编译 0 个错误，占用 5 个逻辑单元、2 个触发器、16 个引脚；"
    "ModelSim 功能仿真给出 cnt 的模 3 循环、位选独热轮换、Y 的 7/9/2 轮换与正确的段码，"
    "1 Hz 段任意时刻只有 1 位点亮，与指导书要求一致，可下载上板验证。",
]
for text in analysis:
    cur.add(make_par(text)._p)

doc.save(OUT)
print("saved", OUT)
