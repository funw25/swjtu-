# -*- coding: utf-8 -*-
"""单独生成“表 4 仿真实测结果与指标对比”文档 exp5\表4_仿真实测结果与指标对比.docx"""
import os
import docx
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = r"C:\Users\fnw\Desktop\shudianshiyan_3"
OUT = os.path.join(ROOT, "exp5", "表4_仿真实测结果与指标对比.docx")

doc = docx.Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.left_margin = Cm(2.0)
sec.right_margin = Cm(2.0)
sec.top_margin = Cm(2.2)
sec.bottom_margin = Cm(2.2)


import re


def norm(s):
    """中文与数字、西文之间不留空格；数字与单位之间不留空格。"""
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


def style_run(run, size=10.5, bold=False, east="宋体", name="Times New Roman"):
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


def par(text, size=12, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, before=0, after=6):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    no_autospace(p)
    run = p.add_run(norm(text))
    style_run(run, size=size, bold=bold)
    return p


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


par("表 4　仿真实测结果与指标对比", size=10.5, bold=True,
    align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=8)

rows = [("档位", "N", "实测周期 T", "实测频率 f", "实测 Th", "实测占空比", "与指标偏差"),
        ("sel=0（2297Hz）", "10884", "435,360ns", "2296.9497Hz", "304,760ns", "70.0018%",
         "f −0.0022%，D +0.0018%"),
        ("sel=1（297Hz）", "84175", "3,367,000ns", "297.0003Hz", "2,356,920ns", "70.0006%",
         "f +0.0001%，D +0.0006%")]
table(rows, [3.0, 1.5, 2.4, 2.6, 2.4, 2.2, 3.9], size=9)

par("", size=6, after=0)
par("数据来源：ModelSim 10.5b 功能仿真，clk_in 周期 40ns（25MHz）；测试文件在 clk_out 边沿打时间戳，"
    "直接打印 T、f=1e9/T、Th 与 D=100×Th/T。指标要求：频率误差小于 1%，占空比误差小于 1%。",
    size=9, before=4, after=2)
par("换算依据：T=N×40ns（10884×40ns=435,360ns，84175×40ns=3,367,000ns）；"
    "Th=TH×40ns（7619×40ns=304,760ns，58923×40ns=2,356,920ns）；D=Th/T（70.0018%、70.0006%）。",
    size=9, before=0, after=2)

doc.save(OUT)
print("saved", OUT)
