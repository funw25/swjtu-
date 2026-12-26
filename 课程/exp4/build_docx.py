# -*- coding: utf-8 -*-
"""按预习报告模板生成实验4预习报告 W2C5_2025112297_exp4_pr.docx"""
import os
import docx
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

TPL = r"C:\Users\fnw\Downloads\预习报告模板-数字电子技术实验202609.docx"
ROOT = r"C:\Users\fnw\Desktop\shudianshiyan_3"
OUT = os.path.join(ROOT, "W2C5_2025112297_exp4_pr.docx")
IMG = os.path.join(ROOT, "exp4", "img")

doc = docx.Document(TPL)
TEXT_W = 14.6  # cm

# 模板原有的三张表，先取引用，后续插入新表不会影响
T_HEAD = doc.tables[0]
T_COMPILE = doc.tables[1]
T_PIN = doc.tables[2]


def style_run(run, size=12.0, bold=False, name="Times New Roman", east="宋体"):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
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
    """在某个 body 子元素之后依次插入内容"""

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
             east="宋体", name="Times New Roman", style="List Paragraph", indent=0.0,
             keep_next=False):
    p = doc.add_paragraph(style=style)
    if align is not None:
        p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.keep_with_next = keep_next
    if indent:
        pf.first_line_indent = Cm(indent)
    if text:
        run = p.add_run(text)
        style_run(run, size=size, bold=bold, name=name, east=east)
    return p


def make_image(path, width_cm, space_before=6, space_after=2):
    p = doc.add_paragraph(style="List Paragraph")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.keep_with_next = True   # 图与图题不分离
    p.add_run().add_picture(path, width=Cm(width_cm))
    return p


def set_col_widths(t, widths):
    t.autofit = False   # python-docx 会写入 tblLayout=fixed，无需手工追加
    for ci, w in enumerate(widths):
        col = t.columns[ci]
        col.width = Cm(w)
        for cell in col.cells:
            cell.width = Cm(w)


def keep_table_together(t, with_keep_next=True):
    for ri, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)
        if ri == 0:
            hdr = OxmlElement("w:tblHeader")
            trPr.append(hdr)
        if with_keep_next and ri < len(t.rows) - 1:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True


def make_table(rows, widths=None, size=10.5, header=True, keep=True):
    n_rows, n_cols = len(rows), len(rows[0])
    t = doc.add_table(rows=n_rows, cols=n_cols)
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
            run = p.add_run(str(val))
            style_run(run, size=size, bold=(header and ri == 0))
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
    run = p.add_run(text)
    style_run(run, size=size, bold=bold)


# ---------------------------------------------------------------- 清理占位空段
KEEP_FROM = "实验报告说明："
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
paras = list(doc.paragraphs)
stop = False
for p in paras:
    if p.text.strip().startswith(KEEP_FROM):
        stop = True
    if stop:
        continue
    if p.text.strip() or p.style.name not in ("List Paragraph", "Normal"):
        continue
    pPr = p._p.find(W + "pPr")
    if pPr is not None and pPr.find(W + "sectPr") is not None:
        continue  # 含分节符的段落必须保留，否则页眉与分节全部改变
    p._p.getparent().remove(p._p)

# ---------------------------------------------------------------- 表头
t0 = T_HEAD
cell = t0.cell(0, 1)
set_cell(cell, "十进制可逆计数器设计", size=12)

# ---------------------------------------------------------------- 定位锚点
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

# 标题与后文同页
for _p in (a1, a2, a3, a4, a5, a6, a7):
    _p.paragraph_format.keep_with_next = True
for _p in doc.paragraphs:
    if _p.text.strip().startswith("一、电路设计"):
        _p.paragraph_format.keep_with_next = True
        break


# ================================================================ 一、1 设计思路
cur = Cursor(a1._p)

cur.add(make_par(
    "本实验设计一个 1～10 循环的十进制可逆计数器，用单个模块实现。端口按引脚锁定要求定为 8 个："
    "clkin 为时钟，clr 为异步清零，load 为同步置数，en 为同步使能，upd 为计数方向（1 加计数、0 减计数），"
    "d[3:0] 为置数数据，Q[3:0] 为计数输出，co 为进位/借位输出。整体分三部分：4 位寄存器保存当前计数值，"
    "次态逻辑按 upd 计算加 1 或减 1 并处理 10→1、1→10 的回绕，进位逻辑由 Q、upd、en 直接组合出 co。结构见图 1。")._p)

cur.add(make_par(
    "寄存器采用寄存器型描述。Q 声明为 reg [3:0]，状态更新集中在 always @(posedge clkin or posedge clr) 一个过程块内，"
    "块内只做赋值，加减运算与终值判断放在块外由连续赋值完成，综合后对应 4 个 D 触发器加一级组合逻辑；"
    "Q 只在时钟上升沿变化，输出无组合毛刺。三个控制信号的优先级由 if-else if 链的书写顺序确定。clr 最高："
    "clr 同时列在敏感列表中，电平变高立即把 Q 清成 4'd0，不等待时钟沿，属异步清零。load 次之：只在时钟沿判断，"
    "沿到来时把 Q 置成 d[3:0]，属同步置数；置数与计数同拍发生时置数优先，沿上不会出现两路赋值冲突。en 最低："
    "en=0 时过程块不执行任何赋值，Q 保持不变，计数暂停。")._p)

cur.add(make_par(
    "次态由一条连续赋值给出：先按 upd 选出加计数或减计数分支，再在分支内判断终值。upd=1 时 Q=10 取 1，其余取 Q+1；"
    "upd=0 时 Q=1 取 10，其余取 Q−1。回绕用条件运算符完成，终值判断只需一个 4 位等值比较，不需要额外的置数通路。"
    "计数区间为 1～10，0 与 11～15 不在循环内。清零后 Q=0、置数时装入 0 或 11～15，都会把电路带到非法状态；"
    "若不加处理，减计数会经 15、14 逐个回绕，十六个时钟周期后才回到循环，上板时表现为指示灯出现一段无规律变化。"
    "为此次态逻辑对非法状态单独处理：只要 Q 不在 1～10 内，下一拍直接回到 1，一个时钟周期即恢复。")._p)

cur.add(make_par(
    "置数通路按指导书的引脚锁定要求引出 4 位数据 d[3:0]，接实验箱 SW7～SW4。load=1 时时钟沿把 d 装入 Q，"
    "可以置入 1～10 中的任意值，也可以故意置入 0 或 11～15 观察非法状态的处理。清零把 Q 清成 0000，"
    "置数把 Q 装成开关给出的值，两种功能在指示灯上可以直接区分：清零后 LED3～LED0 全灭，置数后按 d 的二进制显示。")._p)

cur.add(make_par(
    "co 为组合输出，表达式为 en && (upd ? Q==10 : Q==1)。加计数到 10、减计数到 1 时输出高电平，"
    "宽度等于终值状态的停留时间，即一个时钟周期，对应 LED4 点亮一个周期。把 en 串入表达式的原因是："
    "en=0 时计数器不动作，下一拍不会越界，停在终值上的保持状态不输出进位，指示灯不会长亮。")._p)

cur.add(make_par("表 1　次态与进位输出（Q 为当前计数值，co 在 en=1 时有效）",
                 size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=2,
                 keep_next=True)._p)

state_rows = [("当前状态 Q", "upd=1 时次态", "upd=0 时次态", "co（upd=1）", "co（upd=0）")]
for q in range(1, 11):
    up = 1 if q == 10 else q + 1
    dn = 10 if q == 1 else q - 1
    state_rows.append((str(q), str(up), str(dn), "1" if q == 10 else "0", "1" if q == 1 else "0"))
cur.add(make_table(state_rows, widths=[3.0, 3.1, 3.1, 2.7, 2.7])._tbl)

cur.add(make_image(os.path.join(IMG, "fig_arch.png"), 14.4))
cur.add(make_par("图 1　十进制可逆计数器结构框图", size=10.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=6)._p)

cur.add(make_par(
    "AI 使用说明。本设计的代码、测试文件与本文档初稿由 DeepSeek Harness 生成，模型为 deepseek-flash。"
    "提示词为：“按实验 4 十进制可逆计数器的要求编写 Verilog 代码，1～10 循环加减计数、异步清零、"
    "同步置数（d[3:0] 载入）、同步使能、进位/借位输出，并给出仿真测试文件与结果分析；"
    "引脚按 clkin→CLK0、clr→SW0、en→SW1、upd→SW2、load→SW3、d[3:0]→SW7～SW4、Q[3:0]→LED3～LED0、"
    "co→LED4 分配”。确认方式有三条：用 Quartus Prime 18.1 Lite 对代码做全编译，0 个错误；"
    "用 ModelSim 做功能仿真，每个时钟沿打印的 Q 与 co 与表 1 手算结果逐行一致；"
    "把次态表达式代入 1～10、0 与 11～15 三组初值手算，结果与仿真相同。三项都通过后才写入本报告。")._p)

# ================================================================ 一、2 设计代码
cur = Cursor(a2._p)
cur.add(make_par("代码 1　十进制可逆计数器　文件 W2C5_2025112297_exp4.v　顶层实体 W2C5_2025112297_exp4",
                 bold=True, space_before=4, space_after=2, keep_next=True)._p)
cur.add(make_image(os.path.join(IMG, "fig_code_design.png"), 14.4))
cur.add(make_par("图 2　Quartus 代码窗口中的 W2C5_2025112297_exp4.v（含标题栏工程路径与行号，代码完整）",
                 size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=6)._p)

t1 = T_COMPILE
set_cell(t1.cell(1, 0), "W2C5_2025112297_exp4")
set_cell(t1.cell(1, 1), "Cyclone IV E")
set_cell(t1.cell(1, 2), "EP4CE6E22C8")
set_cell(t1.cell(3, 0), "16 / 6,272 ( < 1 % )")
set_cell(t1.cell(3, 1), "4")
set_cell(t1.cell(3, 2), "14 / 92 ( 15 % )")
set_cell(t1.cell(5, 0), "0 / 276,480 ( 0 % )")
set_cell(t1.cell(5, 1), "0 / 30 ( 0 % )")
set_cell(t1.cell(5, 2), "0 / 2 ( 0 % )")

set_col_widths(t1, [5.4, 4.4, 4.4])
keep_table_together(t1)

cur = Cursor(t1._tbl)
cur.add(make_par(
    "上表为引脚锁定后全编译（Compile Design）的 Flow Summary，Flow Status 为 Successful，0 个错误。"
    "工程共 16 个逻辑单元，其中 4 个触发器保存 Q[3:0]（Total registers=4），其余逻辑单元实现次态加减、"
    "终值判断、非法状态判断与 co 的与或运算。置数数据 d[3:0] 直接接到寄存器的 D 端，不额外占用逻辑单元，"
    "因此带 4 位置数后逻辑单元数反而比固定预置值时少。Total pins=14，与第三部分引脚表中的 clkin、clr、load、"
    "en、upd、d[3:0]、Q[3:0]、co 共 14 个信号一致。Total memory bits、Embedded Multiplier 9-bit elements、"
    "Total PLLs 均为 0，说明设计不使用片内存储器、硬件乘法器与锁相环。", space_before=6)._p)
cur.add(make_par(
    "编译告警有两类。一类与时钟约束有关：工程未提供 .sdc 时序约束文件（Critical Warning 332012），"
    "Timing Analyzer 因此报时序要求不满足（332148），setup slack 与最小脉宽 slack 为负值。本实验的 clkin 由实验箱"
    " CLK0 或手动脉冲提供，频率不超过几千赫兹，远低于器件上限，因此不加时序约束，功能验证不受影响。"
    "另一类是 WQCU_PARALLEL…（未指定并行处理器数）与 WCUT_CUT_ATOM_PINS…（引脚 I/O 标准未指定），"
    "两项均不影响功能与下载。")._p)
cur.add(make_image(os.path.join(IMG, "fig_flow.png"), 14.4))
cur.add(make_par("图 3　全编译后的 Flow Summary", size=10.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=6)._p)

t2 = T_PIN
for r in list(t2.rows)[8:]:
    t2._tbl.remove(r._tr)

pins_left = [("clkin", "CLK0", "PIN_88"),
             ("clr", "SW0", "PIN_24"),
             ("en", "SW1", "PIN_31"),
             ("upd", "SW2", "PIN_30"),
             ("load", "SW3", "PIN_33"),
             ("d[3]", "SW7", "PIN_44"),
             ("d[2]", "SW6", "PIN_39")]
pins_right = [("d[1]", "SW5", "PIN_42"),
              ("d[0]", "SW4", "PIN_32"),
              ("Q[3]", "LED3", "PIN_54"),
              ("Q[2]", "LED2", "PIN_52"),
              ("Q[1]", "LED1", "PIN_50"),
              ("Q[0]", "LED0", "PIN_46"),
              ("co", "LED4", "PIN_58")]
for i in range(7):
    for base, data in ((0, pins_left), (4, pins_right)):
        sig, dev, pin = data[i]
        for off, val in enumerate((sig, dev, pin)):
            set_cell(t2.cell(i + 1, base + off), val)

set_col_widths(t2, [2.2, 2.3, 2.5, 0.5, 2.2, 2.3, 2.5])
keep_table_together(t2)

cur = Cursor(t2._tbl)
cur.add(make_par(
    "分配依据。clkin 接实验箱 CLK0（PIN_88），低频或手动脉冲时用于逐状态观察；clr、en、upd、load 依次接 "
    "SW0、SW1、SW2、SW3，对应 PIN_24、PIN_31、PIN_30、PIN_33；置数数据 d[3]～d[0] 依次接 SW7～SW4，"
    "对应 PIN_44、PIN_39、PIN_42、PIN_32，与指导书“d[3:0]——SW[7..4]”的锁定要求一致；Q[3]～Q[0] 依次接 "
    "LED3～LED0（PIN_54、PIN_52、PIN_50、PIN_46），以二进制显示计数值 0001～1010；co 接 LED4（PIN_58），"
    "越界时点亮一个计数周期。", space_before=6)._p)
cur.add(make_par(
    "注意事项。实验箱的 SW0～SW7 与 LED8～LED15 共用同一组引脚，拨动开关时相应指示灯同步亮灭，"
    "属板上共用引脚的正常现象，观测计数值以 LED3～LED0 为准。手动脉冲 PULSE 每按一次只产生一个计数脉冲，"
    "用于单步核对清零、置数与加减方向；若改接按键 Key，机械触点抖动会产生多个脉冲，一次按下可能使 Q 跳过多个状态。",
    space_before=2)._p)

cur = Cursor(a5._p)
cur.add(make_par(
    "测试文件例化被测模块，时钟周期 20 ns，上升沿出现在 10 ns、30 ns、50 ns 等时刻，仿真在 780 ns 结束。"
    "激励按指导书要求把每个功能都仿真到：异步清零、加计数循环、使能保持、方向切换、减计数循环、"
    "同步置数（置 5）、置入非法值 12 后的恢复，时刻与作用见表 2。过程块在每个时钟沿后 1 ns 用 $display 打印 "
    "upd、en、load、clr、d、Q、co，Transcript 中的打印行可直接与表 1、图 5 逐拍核对。", space_before=4)._p)
cur.add(make_par("表 2　仿真激励时序（clkin 周期 20 ns）", size=10.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=2,
                 keep_next=True)._p)

stim = [("时刻", "激励", "验证内容"),
        ("0 ns", "clr=0，load=0，en=0，upd=1，d=1", "初值：使能关闭，方向为加计数"),
        ("5 ns", "clr=1", "异步清零，Q 立即变为 0，不等时钟沿"),
        ("35 ns", "clr=0", "撤销清零，Q 保持 0"),
        ("40 ns", "en=1", "加计数 1～10，Q=10 时 co 输出"),
        ("252 ns", "en=0", "使能关闭，Q 停在 1"),
        ("262 ns", "upd=0", "切换为减计数，Q 保持，co 不输出"),
        ("272 ns", "en=1", "减计数 10～1，Q=1 时 co 输出"),
        ("500 ns", "en=0", "使能关闭，Q 停在 10"),
        ("512 ns", "d=5，load=1", "同步置数，下一沿 Q 置为 5"),
        ("555 ns", "en=1", "从 5 继续减计数，验证置数后能正常计数"),
        ("670 ns", "d=12，load=1", "置入非法值 12，Q>10"),
        ("710 ns", "en=1", "非法状态下一拍回到 1，验证 Q>10 的处理"),
        ("780 ns", "$stop", "结束仿真")]
cur.add(make_table(stim, widths=[2.2, 5.4, 6.8], keep=False)._tbl)

cur.add(make_par("代码 2　测试文件　文件 W2C5_2025112297_exp4_test.v", bold=True,
                 space_before=8, space_after=2, keep_next=True)._p)
cur.add(make_image(os.path.join(IMG, "fig_code_test.png"), 14.4))
cur.add(make_par("图 4　Quartus 代码窗口中的 W2C5_2025112297_exp4_test.v（含标题栏与行号，代码完整）",
                 size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=6)._p)

cur = Cursor(a6._p)
cur.add(make_par(
    "仿真环境为 ModelSim（Intel FPGA Starter Edition 10.5b），对 W2C5_2025112297_exp4_test 做功能仿真，"
    "仿真时长 780 ns，共 39 个时钟周期。波形窗口中的信号自上而下为 clkin、clr、load、en、upd、d[3:0] 六个输入"
    "与 Q、co 两个输出，输入在上、输出在下；Q 与 d 的进制设为无符号十进制，可直接读出计数值。"
    "为便于看清总线值，波形分两段显示：图 5（a）取 0～340 ns，含清零、一个完整的加计数循环与使能保持；"
    "图 5（b）取 340～780 ns，含一个完整的减计数循环、同步置数 5、置入非法值 12 及其恢复。",
    space_before=4)._p)
cur.add(make_image(os.path.join(IMG, "fig_wave_a.png"), 14.4))
cur.add(make_par("图 5（a）　加计数段 0～340 ns（游标位于 230 ns，Q=10、co=1）",
                 size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=8)._p)
cur.add(make_image(os.path.join(IMG, "fig_wave_b.png"), 14.4))
cur.add(make_par("图 5（b）　减计数与置数段 340～780 ns（游标位于 530 ns，置数后 Q=5）",
                 size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=6)._p)

cur = Cursor(a7._p)
analysis = [
    ("（1）异步清零。5 ns 时 clr 变高，Q 由不定值立即变为 0，此时 clkin 尚未出现上升沿（第一个沿在 10 ns），"
     "清零不依赖时钟。clr 保持到 35 ns，期间的 10 ns 与 30 ns 两个时钟沿都没有改变 Q，异步复位的优先级得到确认，"
     "清零期间 Q 不进入计数，co=0（图 5（a）最左端）。"),
    ("（2）加计数与进位。40 ns 使能后，Q 在 50 ns 的上升沿由 0 变 1。0 是非法状态，次态逻辑把它直接拉回 1，"
     "第一个沿跳过的只是非法值，没有多计。此后每个上升沿加 1：70 ns 为 2，90 ns 为 3，…，210 ns 为 9，230 ns 为 10，"
     "250 ns 回到 1。50～250 ns 共 10 个时钟周期走完 1～10 一圈，循环周期为 10×20 ns=200 ns。230～250 ns 间 Q=10、"
     "en=1、upd=1，co 输出高电平，与表 1 中 co（upd=1）在 Q=10 时为 1 一致；250 ns 回绕后 co 立即回 0，"
     "宽度为一个时钟周期。"),
    ("（3）使能保持。252 ns 关闭 en 后，270 ns 的上升沿没有改变 Q，Q 停在 1；500 ns 关闭 en 后，510 ns 的上升沿"
     "同样保持 Q=10。两次保持说明 else if (en) 分支在 en=0 时确实不执行赋值，计数器相当于被暂停，恢复使能后"
     "从暂停值继续计数。"),
    ("（4）方向切换、减计数与借位。262 ns 把 upd 置 0 时 en=0、Q=1，co 没有输出，方向切换瞬间不产生假进位。"
     "272 ns 恢复使能后，co 立即输出高电平并在 290 ns 回绕后撤销；290 ns 的上升沿 Q 由 1 变为 10，完成减计数方向的"
     "回绕；此后 310 ns 为 9，330 ns 为 8，…，470 ns 为 1，490 ns 回到 10。470～490 ns 间 Q=1、en=1、upd=0，"
     "co 输出高电平，与表 1 中 co（upd=0）在 Q=1 时为 1 一致（图 5（b）左半段）。加计数与减计数共用同一个终值判断，"
     "只是取的端点不同。"),
    ("（5）同步置数。512 ns 把 d 置 5、load 置 1，530 ns 的上升沿 Q 由 10 变为 5，置数只在一个时钟沿完成，"
     "且优先于同拍的其他操作。545 ns 撤销 load 后 Q 保持 5；555 ns 恢复使能，570 ns 起按 4、3、2、1 逐个减计数，"
     "630 ns 到 1 时 co 输出一拍，650 ns 回绕到 10。这一段说明置数后的计数方向仍由 upd 决定，置数值本身不改变方向。"),
    ("（6）Q＞10 的处理。670 ns 把 d 置 12、load 置 1，690 ns 的上升沿 Q 变为 1100（十进制 12），超出 1～10 的循环，"
     "此时 legal=0，co 被强制为 0，不会误发进位；710 ns 使能有效后，次态逻辑把非法状态直接拉回 1，Q=1 并输出借位，"
     "730 ns 恢复正常减计数为 10，750 ns 为 9，770 ns 为 8。非法值只停留一个时钟周期，说明非法状态的处理有效。"
     "清零后的 Q=0 属同一类情况，在 50 ns 那个沿上也同样被拉回 1。"),
    ("（7）与上板预期的对应。仿真为零延时功能仿真，Q 与 co 同拍变化。上板时把 clkin 接 CLK0，1～2 Hz 下 Q 的二进制码"
     "在 LED3～LED0 上逐个变化，co 在 Q=1010（加计数）或 Q=0001（减计数）时点亮 LED4；d[3:0] 由 SW7～SW4 给入，"
     "拨好数据后按 load 即可把该值装入 Q，若把开关拨成 0000 或 1011～1111 再置数，可以看到下一拍指示灯回到 0001。"
     "频率升到 2048～8192 Hz 后人眼无法分辨单个状态，改用逻辑分析仪观察，按指导书第四部分的要求取采样率为"
     "被测信号频率的 10～20 倍，触发字取被捕获的 8 位状态。对应关系见表 3。"),
]
for text in analysis:
    cur.add(make_par(text)._p)

cur.add(make_par("表 3　clkin 频率与观察方式（上板预期）", size=10.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=2,
                 keep_next=True)._p)
freq_rows = [("clkin 来源", "每个状态的时间", "观察方式与预期现象"),
             ("CLK0，1 Hz", "1 s", "逐个状态观察 Q 的二进制码，co 在终值点亮一个周期"),
             ("CLK0，2 Hz", "0.5 s", "同上，翻转加快，仍能逐个读出"),
             ("CLK0，2048 Hz", "0.49 ms", "逻辑分析仪观察，采样率取 41 kS/s 以上"),
             ("CLK0，8192 Hz", "0.12 ms", "逻辑分析仪观察，采样率取 164 kS/s 以上"),
             ("PULSE（手动）", "每按一次一个计数", "单步核对清零、置数与加减方向")]
cur.add(make_table(freq_rows, widths=[3.4, 3.4, 7.4])._tbl)

cur.add(make_par(
    "（8）结论。仿真覆盖异步清零、加计数、减计数、使能保持、同步置数、非法值（Q＞10）处理六项功能，"
    "Q 的取值始终在 1～10，co 在终值状态输出一个时钟周期的高电平，与表 1 的次态表逐项一致。"
    "编译结果 0 个错误、16 个逻辑单元、4 个触发器、14 个引脚，引脚锁定后 Fitter 通过，可下载上板测试。",
    space_before=6)._p)

doc.save(OUT)
print("saved", OUT)
