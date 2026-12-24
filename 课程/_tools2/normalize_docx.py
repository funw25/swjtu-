# -*- coding: utf-8 -*-
"""Reorder OOXML property elements to schema order and report ordering issues.

Usage: python normalize_docx.py <file.docx>
"""
import sys
import zipfile
import shutil
from lxml import etree

Wq = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

RPR = ['rStyle', 'rFonts', 'b', 'bCs', 'i', 'iCs', 'caps', 'smallCaps', 'strike', 'dstrike',
       'outline', 'shadow', 'emboss', 'imprint', 'noProof', 'snapToGrid', 'vanish', 'webHidden',
       'color', 'spacing', 'w', 'kern', 'position', 'sz', 'szCs', 'highlight', 'u', 'effect',
       'bdr', 'shd', 'fitText', 'vertAlign', 'rtl', 'cs', 'em', 'lang', 'eastAsianLayout',
       'specVanish', 'oMath']
PPR = ['pStyle', 'keepNext', 'keepLines', 'pageBreakBefore', 'framePr', 'widowControl', 'numPr',
       'suppressLineNumbers', 'pBdr', 'shd', 'tabs', 'suppressAutoHyphens', 'kinsoku', 'wordWrap',
       'overflowPunct', 'topLinePunct', 'autoSpaceDE', 'autoSpaceDN', 'bidi', 'adjustRightInd',
       'snapToGrid', 'spacing', 'ind', 'contextualSpacing', 'mirrorIndents', 'suppressOverlap',
       'jc', 'textDirection', 'textAlignment', 'textboxTightWrap', 'outlineLvl', 'divId',
       'cnfStyle', 'rPr', 'sectPr', 'pPrChange']
TBLPR = ['tblStyle', 'tblpPr', 'tblOverlap', 'bidiVisual', 'tblStyleRowBandSize',
         'tblStyleColBandSize', 'tblW', 'jc', 'tblCellSpacing', 'tblInd', 'tblBorders', 'shd',
         'tblLayout', 'tblCellMar', 'tblLook', 'tblCaption', 'tblDescription']
TCPR = ['cnfStyle', 'tcW', 'gridSpan', 'hMerge', 'vMerge', 'tcBorders', 'shd', 'noWrap', 'tcMar',
        'textDirection', 'tcFitText', 'vAlign', 'hideMark', 'headers', 'cellIns', 'cellDel',
        'cellMerge', 'tcPrChange']


def reorder(el, order):
    kids = list(el)
    key = lambda i: (order.index(etree.QName(kids[i]).localname)
                     if etree.QName(kids[i]).localname in order else len(order) + i)
    idx = sorted(range(len(kids)), key=key)
    if idx == list(range(len(kids))):
        return 0
    for ch in kids:
        el.remove(ch)
    for i in idx:
        el.append(kids[i])
    return 1


def count_issues(root):
    bad = 0
    for tag, order in ((Wq + 'pPr', PPR), (Wq + 'rPr', RPR),
                       (Wq + 'tblPr', TBLPR), (Wq + 'tcPr', TCPR)):
        for el in root.iter(tag):
            names = [etree.QName(c).localname for c in el]
            idx = [order.index(n) for n in names if n in order]
            if idx != sorted(idx):
                bad += 1
    return bad


def main(path):
    tmp = path + '.tmp'
    zin = zipfile.ZipFile(path)
    zout = zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED)
    changed = 0
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename.startswith('word/') and item.filename.endswith('.xml'):
            try:
                root = etree.fromstring(data)
            except Exception:
                zout.writestr(item, data)
                continue
            n = 0
            for tag, order in ((Wq + 'pPr', PPR), (Wq + 'rPr', RPR),
                               (Wq + 'tblPr', TBLPR), (Wq + 'tcPr', TCPR)):
                for el in root.iter(tag):
                    n += reorder(el, order)
            if n:
                changed += n
                data = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)
        zout.writestr(item, data)
    zout.close()
    zin.close()
    shutil.move(tmp, path)

    root = etree.fromstring(zipfile.ZipFile(path).read('word/document.xml'))
    print(f'file          : {path}')
    print(f'reordered     : {changed}')
    print(f'order issues  : {count_issues(root)}')
    print(f'paragraphs    : {len(root.findall(".//" + Wq + "p"))}')
    print(f'tables        : {len(root.findall(".//" + Wq + "tbl"))}')


if __name__ == '__main__':
    main(sys.argv[1])
