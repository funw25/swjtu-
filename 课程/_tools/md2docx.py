# -*- coding: utf-8 -*-
"""把复习手册的 Markdown 源文件转成排版好的 DOCX，支持自动目录与页码。"""
import json
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import (
    WD_ALIGN_PARAGRAPH,
    WD_LINE_SPACING,
    WD_TAB_ALIGNMENT,
    WD_TAB_LEADER,
)
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

BODY_CN = "宋体"
BODY_EN = "Times New Roman"
CODE_FONT = "Consolas"
HEAD_CN = "黑体"

TEXT_WIDTH_TWIPS = 11906 - 1247 - 1134
TEXT_WIDTH_CM = TEXT_WIDTH_TWIPS / 567.0

INLINE = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")


def set_run_fonts(run, cn, en, size=None, bold=None):
    run.font.name = en
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:ascii"), en)
    rfonts.set(qn("w:hAnsi"), en)
    rfonts.set(qn("w:eastAsia"), cn)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold


def shade(paragraph, hex_fill):
    pr = paragraph._element.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    pr.append(shd)


def shade_cell(cell, hex_fill):
    pr = cell._element.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    pr.append(shd)


def add_inline(paragraph, text, size=10.5, cn=BODY_CN, en=BODY_EN, bold=False):
    for piece in INLINE.split(text):
        if not piece:
            continue
        if piece.startswith("**") and piece.endswith("**") and len(piece) > 4:
            run = paragraph.add_run(piece[2:-2])
            set_run_fonts(run, cn, en, size, True)
        elif piece.startswith("`") and piece.endswith("`") and len(piece) > 2:
            run = paragraph.add_run(piece[1:-1])
            set_run_fonts(run, BODY_CN, CODE_FONT, size - 0.5, bold)
        else:
            run = paragraph.add_run(piece)
            set_run_fonts(run, cn, en, size, bold)


def add_footer_pagenum(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    set_run_fonts(run, BODY_CN, BODY_EN, 9)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._element.append(begin)
    run._element.append(instr)
    run._element.append(end)


def heading(doc, text, level):
    sizes = {0: 22, 1: 15, 2: 12.5, 3: 11}
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14 if level <= 1 else 10)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    if level == 0:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_run_fonts(run, HEAD_CN, HEAD_CN, sizes.get(level, 11), True)
    if level == 0:
        pPr = p._element.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "12")
        bottom.set(qn("w:space"), "6")
        bottom.set(qn("w:color"), "808080")
        bdr.append(bottom)
        pPr.append(bdr)
    return p


def add_code_block(doc, lines):
    for i, line in enumerate(lines):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_before = Pt(4 if i == 0 else 0)
        pf.space_after = Pt(4 if i == len(lines) - 1 else 0)
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
        pf.left_indent = Cm(0.25)
        pf.right_indent = Cm(0.1)
        if i < len(lines) - 1:
            pf.keep_with_next = True
        run = p.add_run(line if line else " ")
        set_run_fonts(run, BODY_CN, CODE_FONT, 8.5)
        shade(p, "F4F4F4")


def disp_width(text):
    """按全角计 2、半角计 1 估算显示宽度。"""
    w = 0
    for ch in text:
        w += 2 if ord(ch) > 0x2E7F else 1
    return w


def add_table(doc, header, rows):
    table = doc.add_table(rows=1, cols=len(header))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # 列宽按内容宽度分配，最小 2.0cm
    colw = []
    for i in range(len(header)):
        widest = disp_width(header[i].replace("**", ""))
        for row in rows:
            if i < len(row):
                widest = max(widest, disp_width(row[i].replace("**", "")))
        colw.append(min(max(widest, 6), 90))
    total = sum(colw)
    widths = [TEXT_WIDTH_CM * w / total for w in colw]
    lo, hi = TEXT_WIDTH_CM * 0.12, TEXT_WIDTH_CM * 0.55
    widths = [min(max(w, lo), hi) for w in widths]
    scale = TEXT_WIDTH_CM / sum(widths)
    widths = [w * scale for w in widths]

    # 表头重复、行不跨页断开
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)
    trPr = table.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    trPr.append(th)

    hdr = table.rows[0].cells
    for i, text in enumerate(header):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        add_inline(p, text, size=9, cn=HEAD_CN, en=HEAD_CN, bold=True)
        shade_cell(hdr[i], "E8E8E8")
    for row in rows:
        cells = table.add_row().cells
        for i in range(len(header)):
            text = row[i] if i < len(row) else ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            add_inline(p, text, size=9)

    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)
        for row in table.rows:
            row.cells[i].width = Cm(w)
    return table


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def collect_headings(lines):
    out = []
    for line in lines:
        m = re.match(r"^(#{2,3})\s+(.*)$", line.strip())
        if m:
            out.append((len(m.group(1)) - 1, m.group(2).strip()))
    return out


def add_toc(doc, headings, pages):
    heading(doc, "目　录", 1)
    for level, title in headings:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_before = Pt(5 if level == 1 else 0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        pf.left_indent = Cm(0 if level == 1 else 0.8)
        pf.tab_stops.add_tab_stop(
            Cm(TEXT_WIDTH_CM), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
        )
        size = 10.5 if level == 1 else 9.5
        run = p.add_run(title)
        set_run_fonts(run, HEAD_CN if level == 1 else BODY_CN, HEAD_CN, size, level == 1)
        run = p.add_run("\t" + pages.get(title, "—"))
        set_run_fonts(run, BODY_CN, BODY_EN, size, False)


def convert(md_path, docx_path, toc_pages=None):
    md_text = Path(md_path).read_text(encoding="utf-8")
    lines = md_text.split("\n")
    headings = collect_headings(lines)
    pages = toc_pages or {}

    doc = Document()
    sec = doc.sections[0]
    sec.page_height = Cm(29.7)
    sec.page_width = Cm(21.0)
    sec.top_margin = Cm(2.2)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.2)
    sec.right_margin = Cm(2.0)
    add_footer_pagenum(sec)

    style = doc.styles["Normal"]
    style.font.name = BODY_EN
    style.font.size = Pt(10.5)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_CN)
    style.paragraph_format.line_spacing = 1.3
    style.paragraph_format.space_after = Pt(4)

    i, n = 0, len(lines)
    while i < n:
        line = lines[i].rstrip()
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped == "---":
            doc.add_page_break()
            i += 1
            continue

        if stripped == "<!-- toc -->":
            add_toc(doc, headings, pages)
            i += 1
            continue

        m = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m:
            heading(doc, m.group(2).strip(), len(m.group(1)) - 1)
            i += 1
            continue

        if stripped.startswith("```"):
            i += 1
            block = []
            while i < n and not lines[i].strip().startswith("```"):
                block.append(lines[i].rstrip("\n"))
                i += 1
            i += 1
            add_code_block(doc, block)
            continue

        if stripped.startswith("|") and i + 1 < n and re.match(
            r"^\|[\s:\-\|]+\|?$", lines[i + 1].strip()
        ):
            header = split_row(stripped)
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i].strip()))
                i += 1
            add_table(doc, header, rows)
            continue

        if stripped.startswith("> "):
            block = []
            while i < n and lines[i].strip().startswith(">"):
                block.append(lines[i].strip().lstrip(">").strip())
                i += 1
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Cm(0.6)
            pf.right_indent = Cm(0.3)
            pf.space_before = Pt(3)
            pf.space_after = Pt(6)
            add_inline(p, " ".join(block), size=9.5)
            shade(p, "F7F7F7")
            continue

        m = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if m:
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Cm(0.9)
            pf.first_line_indent = Cm(-0.55)
            pf.space_after = Pt(3)
            add_inline(p, m.group(1) + ". " + m.group(2))
            i += 1
            continue

        if re.match(r"^[-*]\s+", stripped):
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Cm(0.9)
            pf.first_line_indent = Cm(-0.45)
            pf.space_after = Pt(3)
            add_inline(p, "• " + re.sub(r"^[-*]\s+", "", stripped))
            i += 1
            continue

        p = doc.add_paragraph()
        add_inline(p, stripped)
        i += 1

    doc.save(docx_path)
    return headings


def norm(text):
    return re.sub(r"\s+", "", text)


def page_map(pdf_path, headings):
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    texts = [norm(page.extract_text() or "") for page in reader.pages]
    result = {}
    for _, title in headings:
        key = norm(title)
        for idx, body in enumerate(texts):
            if body.startswith(key) or ("\n" + key) in body or body.find(key) >= 0:
                # 跳过目录页本身（目录页内标题连续出现）
                if body.count(key) > 1:
                    continue
                result[title] = str(idx + 1)
                break
    return result


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    pages_json = sys.argv[3] if len(sys.argv) > 3 else None
    pages = json.loads(Path(pages_json).read_text(encoding="utf-8")) if pages_json else {}
    heads = convert(src, dst, pages)
    print("saved", dst, "headings", len(heads))
