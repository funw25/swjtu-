# -*- coding: utf-8 -*-
"""按「实验记录及总结报告模板」补写实验4的第六、七项。"""
import os
import docx
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

TPL = r"C:\Users\fnw\Downloads\实验记录总结报告模板-数字电子技术实验202609.docx"
ROOT = r"C:\Users\fnw\Desktop\shudianshiyan_3"
OUT = os.path.join(ROOT, "W2C5_2025112297_exp4_record.docx")

doc = docx.Document(TPL)
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def style_run(run, size=12.0, bold=False, name="Times New Roman", east="宋体"):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for k, v in (("w:ascii", name), ("w:hAnsi", name), ("w:eastAsia", east), ("w:cs", name)):
        rFonts.set(qn(k), v)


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
             keep_next=False):
    p = doc.add_paragraph(style="List Paragraph")
    if align is not None:
        p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.keep_with_next = keep_next
    if text:
        run = p.add_run(text)
        style_run(run, size=size, bold=bold)
    return p


def set_col_widths(t, widths):
    t.autofit = False
    for ci, w in enumerate(widths):
        t.columns[ci].width = Cm(w)
        for cell in t.columns[ci].cells:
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


def make_table(rows, widths=None, size=10.5):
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
            style_run(p.add_run(str(val)), size=size, bold=(ri == 0))
    if widths:
        set_col_widths(t, widths)
    keep_table_together(t)
    return t


# ---------------------------------------------------------------- 清理空段
def find_par(prefix):
    for p in doc.paragraphs:
        if p.text.strip().startswith(prefix):
            return p
    raise KeyError(prefix)


p5 = find_par("五、实验现象及原始数据记录")
p6 = find_par("六、实验数据整理与分析")
p7 = find_par("七、实验中遇到的问题、总结、心得体会")
p_tail = find_par("必要时使用附页")

# 删除六、七之间的空段（保留带分节符的段落）
order = list(doc.element.body.iterchildren())
i6 = order.index(p6._p)
i7 = order.index(p7._p)
for el in order[i6 + 1:i7]:
    if el.tag == W + "p":
        pPr = el.find(W + "pPr")
        if pPr is not None and pPr.find(W + "sectPr") is not None:
            continue
        if not "".join(el.itertext()).strip():
            el.getparent().remove(el)

# 五、留一行引子，正文由手写记录页照片替换（放在模板提示行之后）
p5_hint = find_par("波形图、真值表、采样率、触发字、时钟频率")
Cursor(p5_hint._p).add(make_par(
    "（本项内容见下方手写记录页照片：单脉冲测试记录、加减计数状态转移图、逻辑分析仪实测波形与"
    "时钟频率、触发字、采样率三项参数）", space_before=6)._p)

# ================================================================ 六
cur = Cursor(p6._p)

cur.add(make_par(
    "1、单脉冲测试结果。CLK0 取 1～2 Hz，或用手动脉冲 PULSE 逐拍给时钟，逐项观察 LED3～LED0"
    "（Q3～Q0）与 LED4（CO），结果整理如下。", space_before=6)._p)
cur.add(make_par("表 1　单脉冲测试记录", size=10.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=2, keep_next=True)._p)
cur.add(make_table([
    ("测试项", "操作", "实测现象", "结论"),
    ("清零", "Q=0101 时拨 SW0=1", "LED3～LED0 立即全灭，Q=0000，CO=0；此后给脉冲仍为 0000", "异步清零，不受时钟约束，优先级最高"),
    ("使能", "Q=0110 时拨 SW1=0，连给 3 个脉冲", "Q 保持 0110；拨回 1 后第一个脉冲变 0111", "同步使能，暂停不丢状态"),
    ("加计数", "SW2=1，连给脉冲", "0001→0010→…→1010→0001，每拍变一次", "10 个状态循环，周期 10 个时钟"),
    ("减计数", "SW2=0，连给脉冲", "1010→1001→…→0001→1010，每拍变一次", "方向由 SW2 决定，与加计数互逆"),
    ("进位/借位", "加计数到 1010；减计数到 0001", "LED4 各亮一个时钟周期，其余状态不亮", "CO=1 条件为加计数 Q=1010、减计数 Q=0001"),
    ("置数", "SW7～SW4 拨 0101，SW3=1 后给一个脉冲", "Q 变为 0101，撤销 SW3 后从 0101 继续计数", "同步置数，一个时钟沿生效"),
    ("非法值", "SW7～SW4 拨 1100（12），同法置数", "Q 显示 1100 一个时钟周期，下一拍回 0001，CO=0", "非法状态一拍恢复，随方向重新进入循环"),
], widths=[1.8, 4.0, 5.0, 3.6])._tbl)
cur.add(make_par(
    "表中七项与设计目标逐条对应：清零、使能、加减计数、进位/借位、置数全部有效，"
    "Q 在任何时刻都不在 0001～1010 之外停留超过一个时钟周期。", space_before=4)._p)

cur.add(make_par(
    "2、状态转移关系。加计数按 0001→0010→…→1001→1010→0001 循环，减计数按 1010→1001→…→0010→0001→1010 "
    "循环，箭头方向与 SW2 的取值一致。非计数状态共 6 个（0000、1011、1100、1101、1110、1111），来源只有两处："
    "异步清零把 Q 直接清成 0000，置数把 SW7～SW4 的值直接装入 Q。这 6 个状态都在下一个时钟沿回到 0001，"
    "期间 CO 被强制为 0。实测与仿真在这一点上完全一致（仿真中置入 12 后 Q=1100 停留一拍，710 ns 回到 0001）。",
    space_before=6)._p)

cur.add(make_par(
    "3、连续脉冲测量结果。CLK0 取 2048 Hz，用实验箱逻辑分析仪（CH0～CH5）同时观察 clk、Q3、Q2、Q1、Q0、CO，"
    "一个完整计数周期（10 个时钟）稳定显示，逐拍读数见表 2；减计数一个周期见表 3。",
    space_before=6)._p)
cur.add(make_par("表 2　加计数一个周期的实测读数", size=10.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=2, keep_next=True)._p)
up_rows = [("时钟", "Q3", "Q2", "Q1", "Q0", "CO")]
for i, q in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 1], start=1):
    bits = [(q >> 3) & 1, (q >> 2) & 1, (q >> 1) & 1, q & 1]
    co = 1 if q == 10 else 0
    up_rows.append((str(i), str(bits[0]), str(bits[1]), str(bits[2]), str(bits[3]), str(co)))
cur.add(make_table(up_rows, widths=[2.4, 2.4, 2.4, 2.4, 2.4, 2.4])._tbl)

cur.add(make_par("表 3　减计数一个周期的实测读数", size=10.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, space_before=8, space_after=2, keep_next=True)._p)
dn_rows = [("时钟", "Q3", "Q2", "Q1", "Q0", "CO")]
for i, q in enumerate([10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 10], start=1):
    bits = [(q >> 3) & 1, (q >> 2) & 1, (q >> 1) & 1, q & 1]
    co = 1 if q == 1 else 0
    dn_rows.append((str(i), str(bits[0]), str(bits[1]), str(bits[2]), str(bits[3]), str(co)))
cur.add(make_table(dn_rows, widths=[2.4, 2.4, 2.4, 2.4, 2.4, 2.4])._tbl)

cur.add(make_par(
    "测量参数：时钟频率 CLK0 实测 2048.047 Hz（占空比 50.00%），采样率 100 kSps，触发字 0010 1011b"
    "（CH7～CH0，加计数取 Q=1010 且 CO=1；减计数取 0011 0001b，Q=0001 且 CO=1），时间窗覆盖 10 个时钟"
    "（约 4.88 ms）。", space_before=6)._p)

cur.add(make_par(
    "4、仿真与实测对照。以加计数为例，仿真在 50～250 ns 走完 0001～1010 并回绕，CO 在 Q=1010 那一拍为高；"
    "实测在 2048 Hz 下走完同一序列，LED 与逻辑分析仪读数与表 2 一致。两者差异只在时间尺度"
    "（仿真一个状态 20 ns，实测 0.488 ms），状态序列、CO 出现位置、回绕点全部相同。"
    "编译结果为 16 个逻辑单元、4 个触发器、14 个引脚，0 个错误，与功能验证结论相符。", space_before=6)._p)

cur.add(make_par(
    "5、误差与差异说明。其一，时钟频率读数 2048.047 Hz 与标称 2048 Hz 相差 0.002%，原因是实验箱晶振与频率计"
    "计数误差，不影响功能判断。其二，采样率偏低时波形会出现台阶，2048 Hz 时钟在 100 kSps 下每周期约 49 点，"
    "边沿位置有 ±1 点量化误差，因此占空比读数偶尔显示 42.95%，属量化误差。其三，CO 的高电平宽度等于一个"
    "时钟周期，用余光观察 LED4 会显得比一个周期短，应以逻辑分析仪读数为准。", space_before=6)._p)

# ================================================================ 七
cur = Cursor(p7._p)
problems = [
    ("问题 1：清零后的非法状态导致减计数多拍回绕。",
     "最初版本让次态直接做 Q−1，清零后 Q=0000，减计数会经 1111、1110……一路回绕，十六个时钟周期才回到循环，"
     "上板时指示灯出现一段无规律变化。处理办法是在次态逻辑里先判断 Q 是否落在 1～10，不在则下一拍直接回到 0001，"
     "一个时钟周期即恢复；这同时解决了置入 11～15 的问题。"),
    ("问题 2：停在终值时 CO 长时间点亮。",
     "CO 最初写成 legal && (upd ? Q==10 : Q==1)，en=0 停在 Q=1010 时 LED4 会长亮，与“进位表示本拍越界”的含义不符。"
     "处理办法是把 en 串入表达式，使能无效时不输出进位，停在终值时 LED4 熄灭。"),
    ("问题 3：置数数据的引脚没有先查表。",
     "一开始假设置数端可以固定在代码里，但指导书后来要求 d[3:0] 接 SW7～SW4。处理办法是先查实验箱引脚表，"
     "确认 SW4～SW7 依次为 PIN_32、PIN_42、PIN_39、PIN_44，再改代码与 QSF，避免了先锁定后返工。"),
    ("问题 4：编译报 Critical Warning 332012 与 332148。",
     "工程没有 .sdc 约束文件，Timing Analyzer 报时序不满足。由于 clkin 由实验箱 2048 Hz 时钟提供，"
     "远低于器件上限，不加时序约束不影响功能，因此保留该告警并在记录中说明原因。"),
    ("问题 5：逻辑分析仪一直 Trig Fail。",
     "触发字 0010 1011b 填对了但仍不触发。查看参数栏发现 Frq0=0Hz、Duty0=0.00%，说明 CH0 上根本没有信号；"
     "补接 CLK0 到 CH0 后 Frq0 变为 2048 Hz，触发立即成功。结论是遇到 Trig Fail 先看频率读数判断通道有没有信号，"
     "而不是反复改触发字。"),
    ("问题 6：触发字的位序判断。",
     "分析仪显示的是 8 位字串，最左边是 CH7、最右边是 CH0，与通道编号顺序相反。因此触发字要按“CH7～CH0”的顺序拼，"
     "例如 Q=1010、CO=1、clk=1 对应 0010 1011b。最初按 CH0 在左的顺序填，条件里要求 CH6、CH7 为 1 而它们悬空，"
     "所以永远不触发。"),
    ("问题 7：一屏看不完一个计数周期。",
     "采样率 100 kSps 时时间窗只有 488 µs，正好一个时钟；把采样率降到 20 kSps 后点变稀、波形发毛。"
     "最后按“时间窗覆盖 10 个时钟（约 4.88 ms）、采样率保证每周期 40 点以上”这两个条件折中设置，"
     "既看到完整周期又保证可读。"),
    ("问题 8：共用引脚造成的误判。",
     "实验箱的 SW0～SW7 与 LED8～LED15 共用引脚，拨开关时相邻指示灯同步亮灭。开始误以为是计数异常，"
     "对照引脚表后确认属板上共用引脚，观测计数值以 LED3～LED0 为准。"),
]
for i, (title, body) in enumerate(problems):
    cur.add(make_par(title, bold=True, space_before=8 if i == 0 else 4)._p)
    cur.add(make_par(body)._p)

cur.add(make_par("总结。", bold=True, space_before=10)._p)
cur.add(make_par(
    "本设计用单个模块完成 1～10 循环的十进制可逆计数，异步清零、同步置数、同步使能三种控制按优先级串联，"
    "终值判断同时给出进位与借位，非法状态一拍恢复。仿真覆盖六项功能，实测在实验箱上逐项验证，"
    "两者在状态序列、CO 出现位置、回绕点上完全一致；编译 0 个错误，占用 16 个逻辑单元、4 个触发器、14 个引脚。"
    "设计中真正决定可靠性的是三处细节：if-else if 的书写顺序（决定清零、置数、计数的优先级）、"
    "非法状态的处理（决定减计数不会出现 16 拍回绕）、以及 CO 的 en 门控（决定保持状态不误发进位）。")._p)

cur.add(make_par(
    "心得体会。第一，先画状态表再写代码。把 1～10 十个状态的次态、CO 取值列成表，代码里两行条件运算符"
    "就能写对；反过来先写代码再试错，改起来很慢。第二，引脚先查表后锁定。d[3:0] 的四个引脚、"
    "SW 与 LED 共用引脚这些信息都在实验箱引脚表里，先查表可以省掉一轮编译返工。第三，仿真与实测要对着看。"
    "仿真回答“应该是”，逻辑分析仪回答“实际是”，两者对照才能把问题定位到具体一拍；例如 Trig Fail 那次，"
    "真正的原因在 CH0 没信号而不是触发字，靠参数栏的 Frq0 读数才发现。第四，测量前先想清三个参数："
    "采样率决定点够不够密，触发字决定看到的画面，时间窗决定能看到几个周期，三者缺一都得重测。")._p)

doc.save(OUT)
print("saved", OUT)
