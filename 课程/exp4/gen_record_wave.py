# -*- coding: utf-8 -*-
"""生成实验四的「记录波形」标准图（一个完整计数周期，CLK 上升沿对齐虚线）。

输出 4 张：加计数/减计数 × 两种行序（Q0→Q3 与 Q3→Q0）。
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "img")
os.makedirs(OUT_DIR, exist_ok=True)
FONTS = r"C:\Windows\Fonts"


def F(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


f_row = F("arial.ttf", 22)
f_col = F("arial.ttf", 20)


def draw(sequence, order, out_path, co_state):
    """sequence: 11 个十进制值；order: 'Q0first' 或 'Q3first'"""
    n_col = len(sequence)
    col_w = 130
    row_h = 92
    left, top = 96, 66
    W = left + n_col * col_w + 24
    H = top + 6 * row_h + 34
    img = Image.new("RGB", (W, H), "#FFFFFF")
    d = ImageDraw.Draw(img)

    rows = ["CLK"] + (["Q0", "Q1", "Q2", "Q3"] if order == "Q0first" else ["Q3", "Q2", "Q1", "Q0"]) + ["CO"]

    # 列边界虚线 + 列号（列号 = 该拍的计数值）
    for i in range(n_col + 1):
        x = left + i * col_w
        y = top - 8
        while y < top + 6 * row_h + 6:
            d.line([x, y, x, min(y + 7, top + 6 * row_h + 6)], fill="#9A9A9A")
            y += 13
    for i, val in enumerate(sequence):
        cx = left + i * col_w + col_w / 2
        d.text((cx - 7, top - 44), str(val), font=f_col, fill="#101010")

    # 每行波形
    for ri, name in enumerate(rows):
        y_hi = top + ri * row_h + 20
        y_lo = y_hi + 44
        d.text((12, y_hi + 8), name, font=f_row, fill="#101010")

        prev = None
        for i, val in enumerate(sequence):
            x0 = left + i * col_w
            if name == "CLK":
                segs = [(x0, x0 + col_w / 2, 1), (x0 + col_w / 2, x0 + col_w, 0)]
            elif name == "CO":
                segs = [(x0, x0 + col_w, 1 if val == co_state else 0)]
            else:
                bit = (val >> int(name[1])) & 1
                segs = [(x0, x0 + col_w, bit)]
            for (a, b, lev) in segs:
                y = y_hi if lev else y_lo
                d.line([a, y, b, y], fill="#101010", width=3)
                if prev is not None and prev != y:
                    d.line([a, prev, a, y], fill="#101010", width=3)
                prev = y

    d.line([8, H - 16, W - 8, H - 16], fill="#101010", width=2)
    img.save(out_path)
    return out_path


UP = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 1]
DOWN = [10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 10]

if __name__ == "__main__":
    print(draw(UP, "Q0first", os.path.join(OUT_DIR, "fig_rec_up.png"), 10))
    print(draw(DOWN, "Q0first", os.path.join(OUT_DIR, "fig_rec_down.png"), 1))
    print(draw(UP, "Q3first", os.path.join(OUT_DIR, "fig_rec_up_q3.png"), 10))
    print(draw(DOWN, "Q3first", os.path.join(OUT_DIR, "fig_rec_down_q3.png"), 1))
