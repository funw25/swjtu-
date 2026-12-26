# -*- coding: utf-8 -*-
"""成品 docx 的 OOXML 属性元素整理：按 schema 顺序排列并去重。

用法：python normalize.py <file.docx>
"""
import sys
import shutil
import zipfile

from lxml import etree

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

ORDERS = {
    "pPr": ['pStyle', 'keepNext', 'keepLines', 'pageBreakBefore', 'framePr', 'widowControl',
            'numPr', 'suppressLineNumbers', 'pBdr', 'shd', 'tabs', 'suppressAutoHyphens',
            'kinsoku', 'wordWrap', 'overflowPunct', 'topLinePunct', 'autoSpaceDE', 'autoSpaceDN',
            'bidi', 'adjustRightInd', 'snapToGrid', 'spacing', 'ind', 'contextualSpacing',
            'mirrorIndents', 'suppressOverlap', 'jc', 'textDirection', 'textAlignment',
            'textboxTightWrap', 'outlineLvl', 'divId', 'cnfStyle', 'rPr', 'sectPr', 'pPrChange'],
    "rPr": ['rStyle', 'rFonts', 'b', 'bCs', 'i', 'iCs', 'caps', 'smallCaps', 'strike', 'dstrike',
            'outline', 'shadow', 'emboss', 'imprint', 'noProof', 'snapToGrid', 'vanish',
            'webHidden', 'color', 'spacing', 'w', 'kern', 'position', 'sz', 'szCs', 'highlight',
            'u', 'effect', 'bdr', 'shd', 'fitText', 'vertAlign', 'rtl', 'cs', 'em', 'lang',
            'eastAsianLayout', 'specVanish', 'oMath'],
    "tblPr": ['tblStyle', 'tblpPr', 'tblOverlap', 'bidiVisual', 'tblStyleRowBandSize',
              'tblStyleColBandSize', 'tblW', 'jc', 'tblCellSpacing', 'tblInd', 'tblBorders', 'shd',
              'tblLayout', 'tblCellMar', 'tblLook', 'tblCaption', 'tblDescription'],
    "trPr": ['cnfStyle', 'divId', 'gridBefore', 'gridAfter', 'wBefore', 'wAfter', 'cantSplit',
             'trHeight', 'tblHeader', 'tblCellSpacing', 'jc', 'hidden', 'ins', 'del',
             'trPrChange'],
    "tcPr": ['cnfStyle', 'tcW', 'gridSpan', 'hMerge', 'vMerge', 'tcBorders', 'shd', 'noWrap',
             'tcMar', 'textDirection', 'tcFitText', 'vAlign', 'hideMark', 'headers', 'cellIns',
             'cellDel', 'cellMerge', 'tcPrChange'],
}


def fix(parent, order):
    kids = list(parent)
    seen = set()
    keep = []
    for k in kids:
        name = etree.QName(k).localname
        if name in order:
            if name in seen:          # 同名属性只保留第一个
                parent.remove(k)
                continue
            seen.add(name)
        keep.append(k)
    idx = {etree.QName(k).localname: i for i, k in enumerate(keep)}
    ordered = sorted(keep, key=lambda k: idx.get(etree.QName(k).localname, len(keep)))
    if ordered != kids:
        for k in list(parent):
            parent.remove(k)
        for k in ordered:
            parent.append(k)
        return 1
    return 0


def main(path):
    tmp = path + ".tmp"
    zin = zipfile.ZipFile(path)
    zout = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)
    changed = 0
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename == "word/document.xml" or (
                item.filename.startswith("word/") and item.filename.endswith(".xml")):
            try:
                root = etree.fromstring(data)
            except Exception:
                zout.writestr(item, data)
                continue
            n = 0
            for tag, order in ORDERS.items():
                for el in root.iter(W + tag):
                    n += fix(el, order)
            if n:
                changed += n
                data = etree.tostring(root, xml_declaration=True, encoding="UTF-8",
                                      standalone=True)
        zout.writestr(item, data)
    zout.close()
    zin.close()
    shutil.move(tmp, path)

    root = etree.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
    dup = 0
    for tag, order in ORDERS.items():
        for el in root.iter(W + tag):
            names = [etree.QName(c).localname for c in el]
            dup += len(names) - len(set(names))
    print(f"{path}: reordered={changed}, duplicate-props={dup}")


if __name__ == "__main__":
    main(sys.argv[1])
