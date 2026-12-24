# -*- coding: utf-8 -*-
"""Fill sections 六 and 七 of the lab record & summary report (page 1 untouched)."""
import copy
import os
import shutil
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

SRC = r'C:\Users\fnw\Downloads\实验记录总结报告模板-数字电子技术实验202609.docx'
OUT = r'C:\Users\fnw\Desktop\shudianshiyan_3\report\W2C5_2025112297_exp3.docx'
BODY = 12
TBL = 10.5

os.makedirs(os.path.dirname(OUT), exist_ok=True)
shutil.copyfile(SRC, OUT)
doc = Document(OUT)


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


def new_after(ref):
    new_p = copy.deepcopy(ref._p)
    for child in list(new_p):
        if child.tag != qn('w:pPr'):
            new_p.remove(child)
    ref._p.addnext(new_p)
    return Paragraph(new_p, ref._parent)


def delete(para):
    el = para._p
    if para._p.find(qn('w:pPr')) is not None and para._p.pPr.find(qn('w:sectPr')) is not None:
        return False
    el.getparent().remove(el)
    return True


paras = doc.paragraphs
idx6 = [i for i, p in enumerate(paras) if p.text.startswith('六、实验数据整理与分析')][0]
idx7 = [i for i, p in enumerate(paras) if p.text.startswith('七、实验中遇到的问题')][0]
idx_fu = [i for i, p in enumerate(paras) if p.text.strip() == '必要时使用附页'][0]
print('六 at', idx6, '七 at', idx7, '附页 at', idx_fu)

# ---- remove the blank filler paragraphs between the two headings ----
for p in paras[idx6 + 1:idx7] + paras[idx7 + 1:idx_fu]:
    delete(p)

h6 = paras[idx6]
h7 = paras[idx7]

# ============================================================ 六

def add(ref, text):
    p = new_after(ref)
    write(p, text)
    return p


def table_after(ref_para, header, rows, widths):
    t = doc.add_table(rows=len(rows) + 1, cols=len(header))
    try:
        t.style = 'Table Grid'
    except Exception:
        pass
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    data = [header] + rows
    for r_i, row in enumerate(data):
        for c_i, val in enumerate(row):
            cell = t.cell(r_i, c_i)
            cell.width = Cm(widths[c_i])
            para = cell.paragraphs[0]
            para.alignment = (WD_ALIGN_PARAGRAPH.CENTER if c_i < len(header) - 1
                              else WD_ALIGN_PARAGRAPH.LEFT)
            write(para, val, size=TBL, bold=(r_i == 0))
    ref_para._p.addnext(t._tbl)
    holder = Paragraph(t._tbl.getparent(), ref_para._parent)
    # return a paragraph positioned after the table for further insertion
    after_p = copy.deepcopy(h6._p)
    for child in list(after_p):
        if child.tag != qn('w:pPr'):
            after_p.remove(child)
    t._tbl.addnext(after_p)
    return Paragraph(after_p, ref_para._parent)


cur = h6
cur = add(cur, '（1）编译数据整理。三个 Verilog 文件分别单独设为顶层实体做全编译，再以顶层 W2C5_2025112297_exp3_3 做整机全编译，四次编译均无错误，结果汇总见表 6-1。')
cap = add(cur, '表 6-1　四次全编译的 Flow Summary 对照')
cap.paragraph_format.space_after = Pt(2)
cur = table_after(cap, ('顶层实体', '逻辑单元', '寄存器', '引脚'), [
    ('W2C5_2025112297_exp3_1（计数器）', '3 / 6272', '3', '5 / 92'),
    ('W2C5_2025112297_exp3_2（译码器）', '6 / 6272', '0', '10 / 92'),
    ('W2C5_2025112297_exp3_3（整机）', '9 / 6272', '3', '12 / 92'),
], (6.2, 2.8, 2.4, 2.6))

cur = add(cur, '数据之间存在可核对的相加关系：整机的逻辑单元 9 个正好等于计数器 3 个与译码器 6 个之和，说明顶层没有引入额外逻辑；3 个寄存器全部来自计数器的 Q[2:0]，译码器为纯组合逻辑、寄存器数为 0；引脚数由 5+10=15 降为 12，是因为 Q 在层次内部直接接到译码器的输入 x，不占用器件引脚。三个工程的存储器、硬件乘法器与锁相环占用均为 0，资源占用不足器件容量的 1%。')

cur = add(cur, '（2）仿真数据整理。在 ModelSim 中对顶层做功能仿真，仿真时长 560 ns，逐点读取 Q 与 codeout 的对应关系，整理为表 6-2。')
cap = add(cur, '表 6-2　计数值与灯效码的实测对应关系')
cap.paragraph_format.space_after = Pt(2)
cur = table_after(cap, ('计数值 Q', 'codeout[6:0]', '点亮的 LED'), [
    ("3'd0", "1111100", 'LED16、LED15、LED14、LED13、LED12'),
    ("3'd1", "0111110", 'LED15、LED14、LED13、LED12、LED11'),
    ("3'd2", "0011111", 'LED14、LED13、LED12、LED11、LED10'),
    ("3'd3", "0001111", 'LED13、LED12、LED11、LED10'),
    ("3'd4", "0000111", 'LED12、LED11、LED10'),
    ("3'd5", "0000011", 'LED11、LED10'),
    ("3'd6", "0000001", '仅 LED10'),
], (3.0, 3.6, 7.4))

cur = add(cur, '整理后可以看出三条规律。第一，计数器每个时钟上升沿加 1，7 个状态循环一次，循环周期等于 7 个时钟周期即 140 ns；en 在 35 ns 变高、495 ns 变低，其间 460 ns 内完成了 3 个完整循环，与理论值 420 ns 的整数倍关系一致。第二，译码器为组合逻辑，codeout 与 Q 在同一仿真时刻变化，波形上无附加延迟。第三，en 变低后 Q 停留在 1、codeout 停留在 0111110，保持不变，说明使能端的保持功能有效。')

cur = add(cur, '（3）上板观察与时间关系。把 clk 接到实验箱 CLK0，按 1 Hz 到 1024 Hz 逐档改变频率，同时观察亮窗移动情况，整理为表 6-3。')
cap = add(cur, '表 6-3　clk0 频率与灯效的实测关系')
cap.paragraph_format.space_after = Pt(2)
cur = table_after(cap, ('clk0 频率', '每格时间', '循环一次', '观察到的现象'), [
    ('1 Hz', '1 s', '7 s', '亮窗逐格右移，每格看得清楚，能看到完整的流动过程'),
    ('2 Hz', '0.5 s', '3.5 s', '移动加快，仍能分辨每一格'),
    ('10 Hz', '0.1 s', '0.7 s', '流动明显变快，仍可看到亮带尾部逐格消失'),
    ('100 Hz', '10 ms', '70 ms', '近似一条连续亮带在移动，单格不易分辨'),
    ('1024 Hz', '0.98 ms', '6.8 ms', '只见一条亮带，位置几乎不变'),
    ('PULSE（手动）', '每按一次一格', '按 7 次', 'Q 与灯效逐格对应，可单步核对'),
    ('Key2（按键）', '按动时刻不定', '—', '一次按动常跳过多个状态，灯效跳跃、不连续'),
], (3.4, 3.0, 3.0, 5.2))

cur = add(cur, '把表中的每格时间与频率对照可见，每格时间与 clk0 周期严格相等，循环时间恒为每格时间的 7 倍，与 7 进制计数加组合译码的结构一致。人眼能分辨“逐格移动”的上限约在 50～100 Hz 之间：每格时间低于 10～20 ms 时，视觉暂留使相邻状态连成一条连续亮带。这一结果与仿真得到的 140 ns 循环在比例上完全对应，区别只在时间尺度。')

cur = add(cur, '（4）一致性与偏差核对。仿真波形与上板灯效在 7 个状态上的顺序、亮灯个数、亮窗位置逐格一致，没有出现某一位常亮或常灭的现象，说明译码码表与引脚对应关系正确。唯一与理论不符的现象出现在 clk 接 Key2 的工况：一次按动常使 Q 跳过多个状态。该偏差不是计数或译码错误，而是机械按键的触点在闭合、断开瞬间产生多次抖动，每个抖动脉冲都被当作一个时钟沿，因此计数多走了若干步。接 PULSE 时按一次只产生一个干净脉冲，Q 只加 1，可作为对照。')

cur = add(cur, '（5）数据来源与精度说明。编译数据取自 Quartus 的 Flow Summary；仿真数据取自 ModelSim 波形窗口与 $monitor 打印，时间精度 1 ns；上板部分为目视观察，时钟频率由实验箱档位给出，没有做仪器测量，因此不涉及仪器误差。表 6-3 中每格时间与循环时间为按频率换算的理论值，与人眼判断的偏差主要来自反应时间，不影响功能结论。')

# ============================================================ 七
cur = h7
cur = add(cur, '（1）实验中遇到的问题及解决措施。')
cur = add(cur, '① 编译报告中的顶层实体名一直是 W2C5_2025112297_exp3_3。原因是 Quartus 编译的对象是工程的顶层实体，计数器与译码器作为子模块被一并综合，这与“只编译了顶层文件”的误解不同。需要单独统计某个子模块资源时，在 Assignments → Settings → General 中临时改 Top-level entity，编译记录完再改回，否则下载的 .sof 只有子模块。')
cur = add(cur, '② 第一次全编译时 Fitter 报 Error (176310) Can\'t place multiple pins assigned to pin location 与 Error (171000) Can\'t fit design in device。原因是 Q[2:0] 使用的 PIN_6（ASDO）与 PIN_8（nCSO）属于双功能配置引脚，上电后默认被配置功能占用。在 Device and Pin Options → Dual-Purpose Pins 中把 ASDO、DATA1、nCSO、DCLK、DATA0、nCEO 设为 Use as regular I/O 后编译通过。')
cur = add(cur, '③ clk 改接 Key2 时再次报同样的引脚冲突。查引脚表发现 Key2 与 LED10 是同一个焊盘 PIN_30，而该引脚已分配给 codeout[0]。处理办法是这一次测试把 codeout[0] 临时改到 LED17（PIN_13），测试结束后把 clk 改回 PIN_88、codeout[0] 改回 PIN_30 再重新全编译。')
cur = add(cur, '④ 沿用指导书 Code-1 时，比较值写成 3\'d5，计数只有 0～5 共 6 个状态，灯效最多只出现到“两盏灯亮”，与指导书图 2 的 t0～t6 共 7 行不符。把比较值改为 3\'d6 后，0～6 共 7 个状态与图 2 逐行对应。')
cur = add(cur, '⑤ 第一次查看 ModelSim 波形时，Q 与 codeout 只显示一排空菱形框，看不到具体数值。原因是时间轴缩放过密，总线区间太窄，ModelSim 无法在框内写入数值。放大到一两个周期、并把总线进制设为十六进制后，数值正常显示。')
cur = add(cur, '⑥ 计数器没有复位端，仿真开始后 Q 在第一个时钟上升沿之前为不定值 x，codeout 随之全为 x。该现象属于未初始化状态，第一个时钟沿之后即进入确定状态，不影响功能判断；上板时同样以第一个时钟沿之后的稳定状态为准。')
cur = add(cur, '⑦ LED18～LED20 与 SW10～SW12 共用引脚，拨动 SW10～SW12 时相邻的指示灯会跟着亮灭。观察灯效时应以 LED16～LED10 为准，LED18～LED20 只用于看 Q 的二进制状态。')

cur = add(cur, '（2）总结。本实验用三个文件完成了一个彩灯控制器：计数器负责节拍与状态，译码器负责灯效编码，顶层只做例化和连线。这种划分使两部分可以独立修改：改计数范围只动计数器，改灯效只动译码器，顶层不用改。实现上有三点体会较深：一是时序逻辑要放在 always @(posedge clk) 中并用非阻塞赋值，组合逻辑要用 @(*) 配阻塞赋值，二者混用容易综合出多余的触发器或锁存器；二是 case 语句必须写 default 分支，否则会综合出锁存器；三是仿真与上板的差别集中在激励上，时钟是否干净直接决定观察到的现象是否连续。')
cur = add(cur, '（3）心得体会。这次实验真正花时间的地方不是写代码，而是编译报告怎么看、引脚冲突怎么查、波形怎么调才能读。学会用 Flow Summary 的逻辑单元与寄存器数去反推代码综合成了什么结构，比单纯让电路跑起来更有收获；也认识到层次化设计的价值在于把“修改”限制在一个文件里，避免牵一发动全身。')

cur = add(cur, '附：源程序清单。W2C5_2025112297_exp3_1.v（7 进制计数器，寄存器描述）、W2C5_2025112297_exp3_2.v（3 线-7 线译码器，case 描述）、W2C5_2025112297_exp3_3.v（顶层，结构化描述）、W2C5_2025112297_exp3_test.v（测试文件），源程序随报告一并提交。')

doc.save(OUT)
print('saved', OUT)
