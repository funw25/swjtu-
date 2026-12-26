# -*- coding: utf-8 -*-
"""生成实验五《实验记录及总结报告》的第六、七节 exp5\六_七_记录报告内容.docx"""
import os
import re
import docx
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = r"C:\Users\fnw\Desktop\shudianshiyan_3"
OUT = os.path.join(ROOT, "exp5", "六_七_记录报告内容.docx")

doc = docx.Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(3.17)
sec.top_margin = sec.bottom_margin = Cm(2.54)


def norm(s):
    if not isinstance(s, str):
        return s
    unit = r"(?:Hz|kHz|MHz|GHz|ns|µs|ms|mV|kV|kS/s|MS/s|S/s|V)"
    s = re.sub(r"(?<=\d)[ \t]+(?=" + unit + r")", "", s)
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
    pPr = p._p.get_or_add_pPr()
    for tag in ("w:autoSpaceDE", "w:autoSpaceDN"):
        el = OxmlElement(tag)
        el.set(qn("w:val"), "0")
        pPr.insert_element_before(el, *_NEXT)


def style_run(run, size=12, bold=False, east="宋体", name="Times New Roman"):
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


def par(text, size=12, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True,
        before=0, after=4, spacing=1.5):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = spacing
    if indent:
        pf.first_line_indent = Cm(0.85)
    no_autospace(p)
    run = p.add_run(norm(text))
    style_run(run, size=size, bold=bold)
    return p


def formula(text):
    """算式行：不缩进、左对齐、单倍行距"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(2)
    pf.line_spacing = 1.2
    pf.left_indent = Cm(0.85)
    no_autospace(p)
    run = p.add_run(norm(text))
    style_run(run, size=11)
    return p


def caption(text):
    return par(text, size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, before=6, after=2, spacing=1.0)


def table(rows, widths, size=10.5):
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
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            no_autospace(p)
            run = p.add_run(norm(str(val)))
            style_run(run, size=size, bold=(ri == 0))
    for ci, w in enumerate(widths):
        t.columns[ci].width = Cm(w)
        for cell in t.columns[ci].cells:
            cell.width = Cm(w)
    return t


# ============================================================ 六
par("六、实验数据整理与分析", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, indent=False, before=6, after=6)

par("1、占空比参数的来源", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, indent=False, before=4, after=4)

par("占空比定义为高电平时间与周期之比。本设计用计数器实现分频，一个输出周期占用 N 个时钟拍，"
    "其中高电平占用 TH 拍、低电平占用 N−TH 拍，两段都按拍数计时，Tclk 在分子分母中约去，因此占空比只与两个计数值有关：")

formula("D = Th ÷ T = (TH × Tclk) ÷ (N × Tclk) = TH ÷ N")

par("要得到 70%，只须令 TH = 0.7N，把时间比例转换为计数值比例，不必另做计时电路。"
    "分频系数 N 由输入时钟频率与目标频率之比决定，N 与 TH 都只能取整数，两处都要四舍五入，"
    "取整后的设计值见下表。")

caption("表 1　分频系数、高电平拍数与设计值（Tclk=40ns）")
table([("档位", "目标 f", "25MHz÷f", "取整 N", "0.7N", "取整 TH", "设计频率", "设计占空比"),
       ("sel=0", "2297Hz", "10883.76", "10884", "7618.8", "7619", "2296.9497Hz", "70.0018%"),
       ("sel=1", "297Hz", "84175.08", "84175", "58922.5", "58923", "297.0003Hz", "70.0006%")],
      [1.4, 1.7, 2.0, 1.7, 1.6, 1.7, 2.4, 2.0], size=9)

par("各参数的算式如下：", before=6)
formula("sel=0：N = 25×10⁶ ÷ 2297 = 10883.76 → N = 10884")
formula("        TH = 0.7 × 10884 = 7618.8 → TH = 7619")
formula("        f = 25×10⁶ ÷ 10884 = 2296.9497Hz")
formula("        D = 7619 ÷ 10884 × 100% = 70.0018%")
formula("        T = 10884 × 40ns = 435,360ns = 435.36µs，Th = 7619 × 40ns = 304,760ns = 304.76µs")
formula("sel=1：N = 25×10⁶ ÷ 297 = 84175.08 → N = 84175")
formula("        TH = 0.7 × 84175 = 58922.5 → TH = 58923")
formula("        f = 25×10⁶ ÷ 84175 = 297.0003Hz")
formula("        D = 58923 ÷ 84175 × 100% = 70.0006%")
formula("        T = 84175 × 40ns = 3,367,000ns = 3.367ms，Th = 58923 × 40ns = 2,356,920ns ≈ 2.357ms")

par("板上验证：逻辑分析仪读出 TH0=304.78µs，与 7619×40ns=304.76µs 相差 0.02µs，属采样量化；"
    "T0=435.36µs 与 10884×40ns 一致；Duty0=70.00% 与 7619÷10884=70.0018% 相符，说明代码中的 TH 与手算值一致。",
    before=4)

par("2、两档实测结果", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, indent=False, before=8, after=4)

par("测量条件：逻辑分析仪 CH0 接 clk_out（LED0，PIN_46），共地；采样率 100kSps；"
    "触发字 00000001b（CH0=1，上升沿触发）；clk_in 由实验箱 CLK1 输出 25MHz 供给 PIN_89。")

caption("表 2　两档实测结果")
table([("档位", "N", "TH", "实测周期", "实测频率", "实测高电平", "实测占空比", "频率误差"),
       ("sel=0", "10884", "7619", "435.36µs", "2297.002Hz", "304.78µs", "70.00%", "+0.0001%"),
       ("sel=1", "84175", "58923", "3.367ms", "297.0011Hz", "2.357ms", "70%", "+0.0004%")],
      [1.4, 1.4, 1.3, 1.9, 2.3, 2.1, 1.8, 1.9], size=9)

par("频率误差以目标频率为基准，算式如下：", before=6)
formula("sel=0：δf = (2297.002 − 2297) ÷ 2297 × 100% = 0.002 ÷ 2297 × 100% = +0.0001%")
formula("sel=1：δf = (297.0011 − 297) ÷ 297 × 100% = 0.0011 ÷ 297 × 100% = +0.0004%")
formula("占空比偏差：sel=0 为 70.00% − 70% = 0.00 个百分点；sel=1 为 70% − 70% = 0.00 个百分点")

par("3、误差大小与来源", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, indent=False, before=8, after=4)

par("误差分两部分。第一部分是设计取整误差，由 N 与 TH 的四舍五入产生，与硬件无关，可以算出上限；"
    "第二部分是实测与设计值之间的差，来自晶振实际频率与仪器量化。")

par("设计取整误差的算式：", before=4)
formula("sel=0：δf = (2296.9497 − 2297) ÷ 2297 × 100% = (−0.0503 ÷ 2297) × 100% = −0.0022%")
formula("sel=1：δf = (297.0003 − 297) ÷ 297 × 100% = (0.0003 ÷ 297) × 100% = +0.0001%")
formula("占空比偏差：sel=0 为 70.0018% − 70% = +0.0018 个百分点；sel=1 为 70.0006% − 70% = +0.0006 个百分点")
formula("上限：N 四舍五入最大偏差 0.5，故 |δf| ≤ 0.5 ÷ N × 100%")
formula("      sel=0：0.5 ÷ 10884 × 100% = 0.0046%    sel=1：0.5 ÷ 84175 × 100% = 0.0006%")
formula("      TH 取整同理，占空比偏差上限同为 0.0046% 与 0.0006%")

par("实测与设计值的差，算式如下：", before=4)
formula("sel=0：δf = (2297.002 − 2296.9497) ÷ 2296.9497 × 100% = (0.0523 ÷ 2296.95) × 100% = +0.0023%")
formula("sel=1：δf = (297.0011 − 297.0003) ÷ 297.0003 × 100% = (0.0008 ÷ 297.00) × 100% = +0.0003%")

caption("表 3　误差来源与量级")
table([("误差来源", "量级", "能否减小"),
       ("分频系数 N 取整", "≤0.0046%", "提高输入时钟频率"),
       ("高电平拍数 TH 取整", "≤0.0046%", "同上"),
       ("晶振实际频率与标称值偏差", "10⁻⁵～10⁻⁴", "更换更高精度晶振"),
       ("逻辑分析仪时间量化", "≤0.01%", "提高采样率到 1MSps")],
      [6.0, 4.0, 5.0], size=10)

par("4、与仿真的对照", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, indent=False, before=8, after=4)

par("ModelSim 功能仿真的实测值为：sel=0 档 T=435,360ns、Th=304,760ns、f=2296.9497Hz、D=70.0018%；"
    "sel=1 档 T=3,367,000ns、Th=2,356,920ns、f=297.0003Hz、D=70.0006%。与板上 T0、TH0 读数逐项对应，"
    "差别只体现在仪器的采样量化上，说明计数器与比较器的行为与设计一致。"
    "仿真中切换 sel 时出现的那个不完整周期，上板拨动 SW0 时同样出现一次，属分频比切换的正常现象，测量取切换之后的周期。")

par("5、结论", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, indent=False, before=8, after=4)

par("设计以 17 位计数器加一级电平比较实现两档分频，档位只改变 N 与 TH 两个常量，占空比由 TH÷N 决定。"
    "板上实测频率为 2297.002Hz 与 297.0011Hz，与目标相差 +0.0001% 与 +0.0004%；占空比均为 70.00%，"
    "与设计值 70.0018% 与 70.0006% 的差别小于仪器分辨率。两项指标均远小于指导书要求的 1%，"
    "误差主体是设计取整，其上限 0.0046% 仍比门限小两个数量级，因此在 25MHz 时钟下无需修正。")

# ============================================================ 七
par("七、实验中遇到的问题、总结、心得体会", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, indent=False, before=12, after=6)

par("问题 1：编译报 Verilog HDL 语法错（10170），位置在第 17 行。", bold=True, before=2, after=2)
par("现象：Quartus 全编译报 syntax error at W2C5_2025112297_exp5.v(17) near text，并提示 expecting endmodule，共 5 个错误。"
    "检查文件发现第 17 行的中文注释只剩一个“。”，单独成行截断了模块体，文件大小由 2436 字节变为 815 字节。"
    "原因是 .v 文件以 UTF-8 保存中文注释，被文本编辑器按本地 ANSI 代码页重新保存，非 ASCII 字符被丢弃。"
    "处理：把注释全部改为英文，使文件成为纯 ASCII（非 ASCII 字节数为 0），重新全编译得到 0 个错误。"
    "此后不再用 Quartus 编辑器保存 .v，改用纯文本编辑器修改。")

par("问题 2：ModelSim 生成的 .wlf 文件是 0 字节。", bold=True, before=4, after=2)
par("现象：仿真运行到 10ms 的 $stop 停下后，目录中的 W2C5_2025112297_exp5_test.wlf 大小仍为 0。"
    "原因是波形数据在仿真运行期间只保存于内存，退出仿真时才写入磁盘。"
    "处理：先完成波形截图，再在 Transcript 中执行 quit -sim 退出仿真，该文件随即写成完整内容（约 1.1MB）。"
    "反过来操作会丢掉波形数据。")

par("问题 3：波形窗口看不出周期。", bold=True, before=4, after=2)
par("现象：波形默认显示 0～10ms 全时段，2297Hz 的一个周期只占屏宽 4%，画面上是一根黑条，光标无法定位到边沿。"
    "处理：用 WaveRestoreZoom {0 ns} {1500000 ns} 与 WaveRestoreZoom {1500000 ns} {10000000 ns} 把两档分别铺满窗口，"
    "再把光标放在上升沿与下降沿上读数；另用 WaveRestoreZoom {870700 ns} {870900 ns} 把 clk_in 展开成 5 个方波，"
    "量出输入时钟周期 40ns。")

par("问题 4：逻辑分析仪测到 3.01Hz，与设计的 2297Hz 相差三个数量级。", bold=True, before=4, after=2)
par("现象：CH0 上读到 Frq0=3.010665Hz、Duty0=70.10%，采样率 100kSps，触发字 00000001b，"
    "但一直显示 Trig Fail。反推时钟频率：3.010665 × 10884 = 32,772Hz ≈ 32.768kHz，"
    "说明 PIN_89 上接的是实验箱 CLK1 输出的 32768Hz 时钟，而不是要求的 25MHz。处理：把实验箱“设置 CLK1”从 32768Hz 改为 25MHz，"
    "读数立即变为 2297.002Hz、Duty0=70.00%。结论是：频率偏离一个数量级时，先查时钟源与引脚，再查分频系数与位宽；"
    "占空比读数正常而频率全错，往往是输入时钟错而不是逻辑错。")

par("问题 5：触发字全 0 导致一直 Trig Fail。", bold=True, before=4, after=2)
par("现象：触发字默认为 00000000b，分析仪在等所有通道为低，而 CH0 上只有在方波为低电平时才满足，"
    "加上触发条件过窄，屏幕始终显示 Trig Fail，Frq0 显示的是整段采集窗口的倒数（332,752µs 对应 3Hz），不是真实频率。"
    "处理：把触发字改为 00000001b（CH0=1，上升沿触发），采集恢复正常。"
    "结论：触发字的最低位对应 CH0，读数为整段窗口的倒数时应先检查触发条件是否满足。")

par("总结。", bold=True, before=8, after=2)
par("本设计用 17 位计数器加一级电平比较实现两档可控分频，档位只改变分频系数与高电平拍数两个常量，"
    "占空比由两拍数之比决定，取整误差有明确上限。仿真与上板在周期、高电平时间、占空比三项上一致，"
    "频率误差不超过 0.0004%、占空比偏差为 0.00 个百分点，均远小于 1% 门限。"
    "全过程的主要问题集中在编码、文件保存与时钟源三处，而不是设计本身。")

par("心得体会。", bold=True, before=6, after=2)
par("第一，先算参数再写代码。把 N、TH、T、Th 与位宽列成一张表，四个常量一次写对；"
    "先写代码再靠仿真试错，改一次要重新编译与重跑，效率低得多。"
    "第二，先确认条件再判断结果。这次测到 3.01Hz 时，如果先怀疑分频系数，会改很多次代码；"
    "从 70% 占空比正确这一点出发反推时钟频率，一分钟就定位到 32768Hz。"
    "上板测量前先确认时钟源、共地、引脚三件事，比事后排查省时间。")

doc.save(OUT)
print("saved", OUT)
