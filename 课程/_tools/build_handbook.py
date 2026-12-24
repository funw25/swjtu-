# -*- coding: utf-8 -*-
"""构建复习手册 DOCX：两遍编译，第一遍取页码，第二遍写入目录页码。"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"C:\Users\fnw\Desktop\shudianshiyan_3")
MD = ROOT / "数电实验期末复习手册.md"
DOCX = ROOT / "数电实验期末复习手册.docx"
PDF = ROOT / "_preview" / "handbook.pdf"
NODE = r"C:\Users\fnw\AppData\Local\Programs\DeepSeek Harness\resources\runtime\primary-runtime\dependencies\node\bin\node.exe"
CLI = r"C:\Users\fnw\AppData\Local\Programs\DeepSeek Harness\resources\app.asar.unpacked\dsh\node_modules\@deepseek-ai\libreoffice-kit\lib\cli.js"

sys.path.insert(0, str(ROOT / "_tools"))
import md2docx  # noqa: E402


def to_pdf():
    PDF.parent.mkdir(exist_ok=True)
    if PDF.exists():
        PDF.unlink()
    res = subprocess.run(
        [NODE, CLI, "convert", "--input", str(DOCX), "--output", str(PDF)],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        raise SystemExit(res.stdout + res.stderr)
    return PDF


def toc_pages(pdf_path, headings):
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    texts = [md2docx.norm(p.extract_text() or "") for p in reader.pages]
    keys = [md2docx.norm(t) for _, t in headings]

    # 目录页：同一页出现 5 个以上标题，视为目录页，搜索正文页码时跳过
    toc_idx = set()
    for idx, body in enumerate(texts):
        hits = sum(1 for k in keys if k in body)
        if hits >= 5:
            toc_idx.add(idx)
    result = {}
    for (_, title), key in zip(headings, keys):
        for idx, body in enumerate(texts):
            if idx in toc_idx:
                continue
            if key in body:
                result[title] = str(idx + 1)
                break
    return result


def main():
    heads = md2docx.convert(MD, DOCX, {})
    pages = {}
    for attempt in range(4):
        to_pdf()
        new_pages = toc_pages(PDF, heads)
        missing = [t for _, t in heads if t not in new_pages]
        print(f"pass {attempt + 1}: got {len(new_pages)}/{len(heads)} pages, missing={missing}")
        if new_pages == pages:
            break
        pages = new_pages
        md2docx.convert(MD, DOCX, pages)
    to_pdf()
    final = toc_pages(PDF, heads)
    drift = {t: (pages.get(t), final.get(t)) for _, t in heads if pages.get(t) != final.get(t)}
    print("final drift:", drift if drift else "none")
    (ROOT / "_tools" / "toc_pages.json").write_text(
        json.dumps(final, ensure_ascii=False, indent=1), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
