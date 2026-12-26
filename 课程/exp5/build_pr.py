# -*- coding: utf-8 -*-
"""按预习报告模板生成实验5预习报告 W2C5_2025112297_exp5_pr.docx
内容全部来自 exp5 工程的实际编译报告与 ModelSim 仿真结果，截图位置留占位段落。"""
import os
import re
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.table import Table
from docx.text.paragraph import Paragraph

TPL = r"C:\Users\fnw\Downloads\预习报告模板-数字电子技术实验202609.docx"
ROOT = r"C:\Users\fnw\Desktop\shudianshiyan_3"
OUT = os.path.join(ROOT, "exp5", "W2C5_2025112297_exp5_pr.docx")
IMG = os.path.join(ROOT, "exp5", "img")

BASE = "W2C5_2025112297_exp5"

doc = docx.Document(TPL)

T_HEAD = doc.tables[0]
T_COMPILE = doc.tables[1]
T_PIN = doc.tables[2]


def norm(s):
    """排版规则：中文与数字、西文之间不留空格；数字与单位之间不留空格。
    西文单词之间的空格（Verilog HDL、Quartus Prime）与全角空格（表题分隔）保留。"""
    if not isinstance(s, str):
        return s
    unit = r"(?:Hz|kHz|MHz|GHz|ns|µs|ms|mV|kV|kS/s|MS/s|S/s|V)"
    s = re.sub(r"(?<=\d)[ \t]+(?=" + unit + r")", "", s)
    # 千位分组：把数字内部的分隔空格改成逗号（435 360 -> 435,360）
    for _ in range(6):
        s2 = re.sub(r"(?<=\d)[ \t](?=\d{3}(?!\d))", ",", s)
        if s2 == s:
            break
        s = s2
    s = re.sub(r"(?<=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef])[ \t]+", "", s)
    s = re.sub(r"[ \t]+(?=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef])", "", s)
    return s


_NEXT = ("w:bidi", "w:adjustRightInd", "w:snapToGrid", "w:spacing", "w:ind",
         "w:contextualSpacing", "w:mirrorIndents", "w:suppressOverlap", "w:jc",
         "w:textDirection", "w:textAlignment", "w:textboxTightWrap", "w:outlineLvl",
         "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange")


def no_autospace(p):
    """关闭“中文与西文/数字自动加间距”，段落内的中英文之间不留视觉空隙。"""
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
    """截图占位：灰色提示段落，粘贴截图后删除该段。"""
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


def make_table(rows, widths=None, size=10.5, keep=True):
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
set_cell(T_HEAD.cell(0, 1), "可控分频器设计", size=12)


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
# （模板中若有他人草稿，会被本脚本生成的内容替代，避免重复）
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
    "本实验设计一个两档可控分频器，把板上 25 MHz 时钟分频成学号对应的两路低频信号。学号为 2025112297，"
    "十进制末 4 位为 2297、末 3 位为 297，均不含 0，不需要按指导书“学号后几位为 0 时取 12345”的规则替换，"
    "因此 sel=0 时 clk_out=sn[3:0]=2297 Hz，sel=1 时 clk_out=sn[2:0]=297 Hz。端口定为 3 个：clk_in 为 25 MHz "
    "时钟输入，锁定 PIN_89；sel 为分频比选择开关；clk_out 为分频输出，两个档位的占空比都要求 D=70%。"
    "电路分四部分：17 位分频计数器、分频系数与高电平拍数选择、比较器、输出寄存器，结构见图 1。")._p)

cur.add(make_par(
    "分频的基本结构是一个模 N 计数器加一级电平比较。计数器 cnt 在 clk_in 的上升沿从 0 计到 N−1 再回到 0，"
    "一个输出周期正好占用 N 个时钟拍，因此 f_out=25 MHz/N。输出电平由计数值与阈值 TH 比较得到：cnt<TH 时输出"
    "高电平，共 TH 拍；cnt≥TH 时输出低电平，共 N−TH 拍。占空比 D=TH/N，要得到 70% 只需令 TH=0.7N。"
    "这样就把“占空比”这一时间量转换成“计数器前 70% 的计数值取高电平”，不需要另外的计时电路；"
    "换档时只改变 N 与 TH 两个常量，计数器、比较器与输出寄存器的结构不变。")._p)

cur.add(make_par(
    "FPGA 只能对整数时钟拍计数，25 MHz 除以目标频率一般除不尽，N 只能四舍五入，取整引入频率误差。"
    "2297 Hz 档：25 MHz÷2297=10883.76，取 N=10884，实得 25 MHz÷10884=2296.9497 Hz，相对误差 −0.0022%；"
    "297 Hz 档：25 MHz÷297=84175.08，取 N=84175，实得 25 MHz÷84175=297.0003 Hz，相对误差 +0.0001%。"
    "TH=0.7N 同样要取整：10884 对应 7618.8，取 7619，占空比 70.0018%；84175 对应 58922.5，取 58923，"
    "占空比 70.0006%。频率与占空比误差的绝对值都在 0.01% 以内，远小于指导书允许的 1%，计算结果见表 1。"
    "取整后的实际周期 T=N×40 ns，2297 Hz 档为 435 360 ns，297 Hz 档为 3 367 000 ns。")._p)

cur.add(make_par("表 1　分频系数、高电平拍数与取整误差（clk_in 周期 40 ns）",
                 size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=2,
                 keep_next=True)._p)

err_rows = [("sel", "目标 f0", "25 MHz÷f0", "取整 N", "实际频率", "频率误差", "取整 TH", "实际占空比"),
            ("0", "2297 Hz", "10883.76", "10884", "2296.9497 Hz", "−0.0022%", "7619", "70.0018%"),
            ("1", "297 Hz", "84175.08", "84175", "297.0003 Hz", "+0.0001%", "58923", "70.0006%")]
cur.add(make_table(err_rows, widths=[1.1, 1.9, 1.9, 1.6, 2.4, 1.9, 1.6, 2.2], size=9)._tbl)

cur.add(make_par(
    "位宽按最大分频系数确定。297 Hz 档 N=84175，超过 16 位能表示的 65535，小于 2^17=131072，"
    "因此 cnt 取 17 位，TH 取 17 位。若沿用 16 位，84175 被截断，分频比成倍偏离，"
    "这正是指导书列出的第二类常见错误；指导书列出的第一、三类错误分别是计数范围漏掉 0 值（分频比多 1）"
    "与计算占空比时漏掉 0 值，本设计用“0～N−1 共 N 个计数值”“高电平占 TH 个计数值”两条口径统一处理。",
    space_before=6)._p)

cur.add(make_par("表 2　计数值与输出电平的对应关系", size=10.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=2, keep_next=True)._p)
cmp_rows = [("计数值 cnt", "clk_out", "占用的时钟拍数"),
            ("0 ～ TH−1", "1（高电平）", "TH"),
            ("TH ～ N−1", "0（低电平）", "N−TH"),
            ("合计", "—", "N（=25 MHz/f_out）")]
cur.add(make_table(cmp_rows, widths=[5.0, 4.4, 5.0])._tbl)

cur.add(make_par(
    "写法上按《用 Verilog HDL 的 always 语句写电路》中同步时序电路的固定写法：计数器与输出各用一个 "
    "always @(posedge clk_in) 过程块，敏感列表只写时钟沿，块内用非阻塞赋值。sel 只出现在赋值号右边的条件表达式里，"
    "不出现在敏感列表内，因此它只改变“赋值什么”，不改变“何时赋值”，切换瞬间不会产生异步毛刺或竞争。"
    "计数器归零判断用 cnt>=N−1 而不是 cnt==N−1：sel 由 297 Hz 档切到 2297 Hz 档时，计数值可能已经超过新档的 N，"
    "用相等判断要等计数器溢出一整圈才恢复正常，用大于等于判断则在切换后的第一个时钟沿立即归零。"
    "输出在过程块内寄存一拍，翻转时刻严格对齐 clk_in 的上升沿，输出端没有组合逻辑毛刺。"
    "切换 sel 时正在进行的那个周期长度不确定（计数器从中途按新 N 计满），会出现一个不完整的周期，"
    "这是更改分频比的固有现象，测量与观测都取切换以后的第二、第三个周期。", space_before=6)._p)

cur.add(make_image(os.path.join(IMG, "fig_arch.png"), 14.4))
cur.add(make_par("图 1　可控分频器结构框图", size=10.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=6)._p)

cur.add(make_par(
    "AI 使用说明。本设计的代码、测试文件与本文档初稿由 DeepSeek Harness 生成，模型为 deepseek-flash。"
    "提示词为：“按实验 5 可控分频器的要求写 Verilog 代码，clk_in=25 MHz（PIN_89），sel=0 输出 sn[3:0]=2297 Hz、"
    "sel=1 输出 sn[2:0]=297 Hz，占空比 70%，说明分频系数与占空比的取整误差，给出 ModelSim 测试文件与光标测量方法；"
    "引脚按 clk_in→PIN_89、sel→SW0、clk_out→LED0 分配”。确认方式有四条：用 Quartus Prime 18.1 Lite 全编译，"
    "0 个错误；用 ModelSim 10.5b 做功能仿真，测试文件在输出边沿打时间戳打印 T、f、Th、D，实测值与表 1 的"
    "手算值逐位吻合；按 25 MHz÷f 手算 N、按 0.7N 手算 TH，与代码中的常量和表 1 一致；核对 cnt 的 17 位位宽"
    "能够表示 84175。四项通过后才写入本报告。")._p)

# ================================================================ 一、2 设计代码
cur = Cursor(a2._p)
cur.add(make_par("代码 1　可控分频器　文件 %s.v　顶层实体 %s" % (BASE, BASE),
                 bold=True, space_before=4, space_after=2, keep_next=True)._p)
cur.add(placeholder("［在此粘贴截图 1：Quartus 中 %s.v 的代码窗口］" % BASE, space_before=4))
cur.add(make_par("图 2　Quartus 代码窗口中的 %s.v（含标题栏与行号，代码完整）" % BASE,
                 size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=6)._p)

# ================================================================ 二、编译报告
t1 = T_COMPILE
set_cell(t1.cell(1, 0), BASE)
set_cell(t1.cell(1, 1), "Cyclone IV E")
set_cell(t1.cell(1, 2), "EP4CE6E22C8")
set_cell(t1.cell(3, 0), "43 / 6,272 ( < 1 % )")
set_cell(t1.cell(3, 1), "18")
set_cell(t1.cell(3, 2), "3 / 92 ( 3 % )")
set_cell(t1.cell(5, 0), "0 / 276,480 ( 0 % )")
set_cell(t1.cell(5, 1), "0 / 30 ( 0 % )")
set_cell(t1.cell(5, 2), "0 / 2 ( 0 % )")
set_col_widths(t1, [5.4, 4.4, 4.4])
keep_table_together(t1)

cur = Cursor(t1._tbl)
cur.add(make_par(
    "上表为引脚锁定后全编译（Compile Design）的 Flow Summary，Flow Status 为 Successful，0 个错误。"
    "工程共 43 个逻辑单元，其中 18 个触发器：cnt 占 17 个，clk_out 占 1 个（Total registers=18）。"
    "其余逻辑单元实现 17 位比较（cnt>=N−1 与 cnt<TH）以及 N、TH 的二选一。"
    "Total pins=3，与第三部分引脚表中的 clk_in、sel、clk_out 三个信号一致。"
    "Total memory bits、Embedded Multiplier 9-bit elements、Total PLLs 均为 0，设计不使用片内存储器、"
    "硬件乘法器与锁相环；本实验提高性内容中的 PLL 方案未采用，分频全部由计数器完成。", space_before=6)._p)
cur.add(make_par(
    "编译告警共 11 条，均不影响功能与下载。最主要的一条是 Critical Warning (332012)：工程没有 .sdc 时序约束"
    "文件，Timing Analyzer 无从得知 clk_in 的真实周期，按默认值自动建立 create_clock -period 1.000（即 1000 MHz），"
    "因此报 Timing requirements not met (332148)，setup slack 为 −4.299 ns、minimum pulse width slack 为 −3.000 ns。"
    "该负余量来自假定周期与实际不符，不代表电路不能在 25 MHz 下工作：同一份时序报告中 clk_in 的 Fmax Summary 为 "
    "188.71 MHz（Slow 1200mV 85C 模型）与 203.33 MHz（Slow 1200mV 0C 模型），是 25 MHz 的 7.5 倍以上，余量充足。"
    "其余告警为 15714（部分引脚未指定 I/O 标准）、292013（LogicLock 需要授权）、18236（未指定并行处理器数）。")._p)
cur.add(placeholder("［在此粘贴截图 2：全编译成功后的 Flow Summary 面板］"))
cur.add(make_par("图 3　全编译后的 Flow Summary（Flow Status、资源占用、Total pins）",
                 size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=6)._p)

# ================================================================ 三、引脚分配表
T_PIN._tbl.getparent().remove(T_PIN._tbl)
cur = Cursor(a4._p)
pin_rows = [("信号名", "主板器件", "PIN"),
            ("clk_in", "板上 25 MHz 时钟（指导书锁定）", "PIN_89"),
            ("sel", "SW0", "PIN_24"),
            ("clk_out", "三态指示灯（LED0 引脚）", "PIN_46")]
t2 = make_table(pin_rows, widths=[3.2, 7.2, 4.2])
cur.add(t2._tbl)
cur = Cursor(t2._tbl)
cur.add(make_par(
    "分配依据。clk_in 由指导书锁定在 PIN_89，频率 25 MHz，Fitter 报告该引脚被识别为专用时钟网络 GCLK9，"
    "时钟走全局网络，两个 17 位比较器的组合延迟因此不影响计数精度；sel 用拨动开关 SW0（PIN_24），"
    "按 0/1 选择分频比；clk_out 按指导书要求分配到板上发光二极管指示引脚（三态指示灯组），本工程取 LED0 "
    "所在的 PIN_46，再用导线从该引脚的排针引到逻辑分析仪的 CH0 通道，指示灯同时给出直观指示。若实验箱上"
    "三态指示灯另有专用引脚，只需改 QSF 里的 PIN 号，RTL 不变。sel 的引脚指导书未作规定，由设计者自行安排。",
    space_before=6)._p)
cur.add(make_par(
    "上板注意事项。一是采样率与显示窗口要分别设。指导书要求把采样率设到“屏幕上正好显示 clk_out 的 1～2 个"
    "完整周期”：2297 Hz 的周期为 435.36 µs，297 Hz 的周期为 3.367 ms，两者相差 7.7 倍，换档后要重设时间窗与"
    "采样率。采样率取 1 MS/s（每点 1 µs）时，2297 Hz 每周期约 435 点、297 Hz 每周期约 3367 点，单点量化误差"
    "0.23%，已满足 1% 的判据；若仪器采样率上限较低、每周期点数少于 100，则取相隔 10 个周期的两个读数相减再"
    "除以 10，把量化误差压到 0.1% 以下。"
    "二是 clk_out 接的是 LED0 所在引脚，实验箱上指示灯与该引脚共用焊盘，导线要接在排针上，"
    "接在限流电阻之后测不到波形。三是 sel 为机械开关，拨动瞬间有抖动，可能引起几次分频比切换，"
    "应先把开关拨到位、再启动逻辑分析仪采集。")._p)

# ================================================================ 四、1 测试代码
cur = Cursor(a5._p)
cur.add(make_par(
    "测试文件例化被测模块，把 clk_in 做成周期 40 ns 的时钟，与板上 25 MHz 一致，实测时间量因此直接以 ns 读出，"
    "不需要换算。仿真总长 10 ms：0～1.5 ms 保持 sel=0，覆盖 2297 Hz 档三个以上完整周期；1.5 ms 处把 sel 拉高，"
    "1.5～10 ms 覆盖 297 Hz 档两个以上完整周期。指导书列出的第四类常见错误是仿真时间太短看不到输出翻转："
    "297 Hz 的周期为 3.367 ms，若只跑到 1 ms，输出只翻转一次，占空比无法测量；本设计的仿真长度按档位周期确定，"
    "而不是取一个固定值。")._p)
cur.add(make_par("表 3　仿真激励时序（clk_in 周期 40 ns）", size=10.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=2, keep_next=True)._p)
stim = [("时刻", "激励", "验证内容"),
        ("0 ns", "sel=0，clk_in 开始翻转", "进入 2297 Hz 档，目标 f=2297 Hz、D=70%"),
        ("1.5 ms", "sel=1", "切到 297 Hz 档，目标 f=297 Hz、D=70%"),
        ("10 ms", "$stop", "结束仿真，两档均已测到完整周期")]
cur.add(make_table(stim, widths=[2.4, 5.2, 7.0], keep=False)._tbl)
cur.add(make_par(
    "测试文件不靠肉眼数格判读波形，而是在 clk_out 的边沿上打 $time 时间戳：上升沿记录本次与上一次上升沿之差"
    "（周期 T）以及本周期的下降沿时刻，下降沿记录高电平结束时刻，再在 $display 中打印 T、f=1e9/T、Th 与 "
    "D=100×Th/T。打印值与波形窗口的光标读数一一对应，可作为截图时的核对依据。", space_before=6)._p)
cur.add(make_par("代码 2　测试文件　文件 %s_test.v" % BASE, bold=True,
                 space_before=4, space_after=2, keep_next=True)._p)
cur.add(placeholder("［在此粘贴截图 3：Quartus 中 %s_test.v 的代码窗口］" % BASE, space_before=4))
cur.add(make_par("图 4　Quartus 代码窗口中的 %s_test.v（含标题栏与行号，代码完整）" % BASE,
                 size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=6)._p)

# ================================================================ 四、2 仿真波形
cur = Cursor(a6._p)
cur.add(make_par(
    ("仿真环境为 ModelSim（Intel FPGA Starter Edition 10.5b），对 %s_test 做功能仿真，仿真时长 10 ms。"
     "波形窗口加入 clk_in、sel、clk_out 三个端口信号与 uut 内部的 cnt，cnt 按无符号十进制显示，"
     "便于核对计数值。两个档位的周期相差 7.7 倍，同一条时间轴上无法同时看清，波形分两段截图："
     "图 5（a）取 0～1.5 ms 的 2297 Hz 档，图 5（b）取 1.5～10 ms 的 297 Hz 档。"
     "每段用标尺测量三个点：Cursor1 放在一个上升沿，Cursor2 放在下一个上升沿读出周期 T，Cursor3 放在同一周期内的"
     "下降沿读出高电平时间 Th。指导书验收还要求用标尺读出输入信号的频率：把两个光标放在相邻的两个 clk_in "
     "上升沿上（870 740 ns 与 870 780 ns），读数为 40 ns，即 25 MHz，与实验箱时钟标称值一致。2297 Hz 档的上升沿在 870 740 ns 与 1 306 100 ns、下降沿在 1 175 500 ns，"
     "应读到 T=435 360 ns、Th=304 760 ns；297 Hz 档的上升沿在 4 673 100 ns 与 8 040 100 ns、下降沿在 7 030 020 ns，"
     "应读到 T=3 367 000 ns、Th=2 356 920 ns。") % BASE, space_before=4)._p)
cur.add(placeholder("［在此粘贴截图 4：ModelSim 波形窗口 0～1.5 ms，含 clk_in、sel、clk_out、cnt 与三个光标读数］"))
cur.add(make_par("图 5（a）　2297 Hz 档（sel=0）0～1.5 ms，光标读出 T=435 360 ns、Th=304 760 ns",
                 size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=8)._p)
cur.add(placeholder("［在此粘贴截图 5：ModelSim 波形窗口 1.5～10 ms，含 297 Hz 档与三个光标读数］"))
cur.add(make_par("图 5（b）　297 Hz 档（sel=1）1.5～10 ms，光标读出 T=3 367 000 ns、Th=2 356 920 ns",
                 size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=6)._p)
cur.add(placeholder("［在此粘贴截图 6：ModelSim 波形窗口 870 700～870 900 ns，clk_in 相邻两个上升沿，光标读出 40 ns］"))
cur.add(make_par("图 5（c）　clk_in 输入时钟（光标读出 40 ns，对应 25 MHz）",
                 size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=6)._p)

# ================================================================ 四、3 结果分析
cur = Cursor(a7._p)
analysis = [
    "（1）2297 Hz 档的频率。sel=0 时计数器按 N=10884 循环。第一个上升沿在 20 ns，之后的上升沿出现在 "
    "435 380 ns、870 740 ns、1 306 100 ns，相邻上升沿之差恒为 435 360 ns，等于 10884×40 ns，与表 1 中 "
    "T=N×40 ns 的推算一致。换算频率 f=1/435 360 ns=2296.9497 Hz，与目标 2297 Hz 相差 0.0503 Hz，"
    "相对误差 −0.0022%。这一偏差来自 25 MHz÷2297=10883.76 只能取 10884：分母每多 1，周期多 40 ns，"
    "频率下降 0.05 Hz 量级，属取整必然结果，不随观测次数变化。同一屏上用另一组光标量 clk_in 相邻两个"
    "上升沿，读数为 40 ns，对应 25 MHz，与板上时钟标称频率一致，说明仿真时钟与实验箱时钟同频。",

    "（2）2297 Hz 档的占空比。同一周期内下降沿在 1 175 500 ns，高电平时间 Th=1 175 500−870 740=304 760 ns，"
    "等于 7619×40 ns，占空比 D=304 760/435 360=70.0018%。高电平占 7619 拍、低电平占 3265 拍，两者之和为 "
    "10 884 拍，与分频系数严格相等，说明计数器没有多计或少计一拍。TH=0.7×10884=7618.8 取 7619 带来的偏差为 "
    "0.2 拍，即 8 ns，在图上不足半个格，只在读数中体现。",

    "（3）297 Hz 档的频率与占空比。1.5 ms 处 sel 变高后，计数器按新的 N=84175 计满。切换后的第一个周期长度"
    "取决于切换瞬间 cnt 的值，不作测量；取之后的完整周期，上升沿在 4 673 100 ns 与 8 040 100 ns，"
    "T=3 367 000 ns=84175×40 ns，f=297.0003 Hz，相对误差 +0.0001%；下降沿在 7 030 020 ns，"
    "Th=2 356 920 ns=58923×40 ns，D=70.0006%。两个档位的实测值都与表 1 的手算值逐位吻合，"
    "说明 N 与 TH 的取值和代码中的常量一致，取整没有写错位。",

    "（4）计数值与输出的对应关系。观察 cnt 一处波形：cnt 从 0 递增到 TH−1 期间 clk_out 为高，从 TH 递增到 N−1 期间"
    " clk_out 为低，cnt 计到 N−1 后的下一个时钟沿回到 0，同时 clk_out 再次变高，与表 2 的对应关系一致。"
    "cnt 在 297 Hz 档的最大值为 84174，用 17 位表示不溢出；若按 16 位设计，84174 会被截断到 18638 附近，"
    "分频比随之缩小到约 1/4.5，实测周期不可能等于 3 367 000 ns，这一点从波形上可以直接排除。",

    "（5）切换过程的说明。sel 在 1.5 ms 由 0 变为 1 时，cnt 处在约 4848 的位置，小于两个档位的 TH，"
    "clk_out 保持高电平，切换瞬间没有窄脉冲；随后计数器按新的 N=84175 计满归零，输出转入 297 Hz 稳态。"
    "切换后第一个周期的长度取决于切换瞬间 cnt 的值：接近归零时切换，该周期接近完整；接近 N−1 时切换，"
    "该周期明显偏短。因此测量一律取切换之后的第二、第三个完整周期，上板拨动开关时同样处理。",

    "（6）与指标要求的对比。指导书要求频率误差小于 1%、占空比误差小于 1%。2297 Hz 档频率误差 −0.0022%、"
    "占空比 70.0018%（偏差 +0.0018%）；297 Hz 档频率误差 +0.0001%、占空比 70.0006%（偏差 +0.0006%）。"
    "两项指标都留有约两个数量级的余量，误差全部来自整数取整，可通过提高 clk_in 频率或改用 PLL 进一步减小，"
    "本实验的 25 MHz 已满足要求。",
]
for text in analysis:
    cur.add(make_par(text)._p)

cur.add(make_par(
    "（7）上板预期。把工程全编译后下载，sel 拨到 0 时 LED0 以 2297 Hz 翻转（人眼看到常亮），"
    "把 LED0 引到逻辑分析仪 CH0、采样率取 1 MS/s、上升沿触发，读取的周期应约为 435.4 µs、"
    "高电平约 304.8 µs；sel 拨到 1 时周期应约为 3.367 ms、高电平约 2.357 ms。"
    "时间窗按指导书调到屏幕显示 1～2 个完整周期，读一个周期的 T 与 Th：1 MS/s 下单点量化 ±1 µs，"
    "对 435.36 µs 的周期为 0.23%，已可判定 1% 门限；若仪器采样率上限低、每周期少于 100 点，则取相隔 10 个"
    "周期相减再除以 10。若读数与仿真相差一个数量级，先查分频系数常量与位宽，"
    "再查引脚是否锁定在 25 MHz 时钟源上。", space_before=6)._p)

cur.add(make_par(
    "（8）结论。设计以 17 位计数器加一级比较实现两档分频，N 与 TH 由学号末 4 位、末 3 位算出并四舍五入取整，"
    "频率误差分别为 −0.0022% 与 +0.0001%，占空比分别为 70.0018% 与 70.0006%，两项都在 1% 门限之内。"
    "Quartus 全编译 0 个错误，占用 43 个逻辑单元、18 个触发器、3 个引脚；ModelSim 功能仿真给出的周期与高电平时间"
    "与表 1 的手算值一致，可下载上板测量。", space_before=6)._p)

doc.save(OUT)
print("saved", OUT)
