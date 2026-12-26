# -*- coding: utf-8 -*-
"""生成实验6预习报告的结构框图 exp6/img/fig_arch.png（Pillow 绘制）
画布按 14.4cm 排版宽度设计，字号换算后约 9pt，打印可读。"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\fnw\Desktop\shudianshiyan_3"
OUT = os.path.join(ROOT, "exp6", "img", "fig_arch.png")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

W, H = 1560, 560
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

F = r"C:\Windows\Fonts\msyh.ttc"
f_big = ImageFont.truetype(F, 38)
f_mid = ImageFont.truetype(F, 34)
f_small = ImageFont.truetype(F, 29)
f_tiny = ImageFont.truetype(F, 26)

LINE = (0, 0, 0)
FILL = (240, 244, 250)
FILL2 = (252, 246, 236)


def box(x0, y0, x1, y1, lines, font=f_mid, fill=FILL, lw=4, gap=12):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=LINE, width=lw)
    heights = [font.getbbox(t)[3] + gap for t in lines]
    y = (y0 + y1) / 2 - sum(heights) / 2
    for t, hh in zip(lines, heights):
        bb = font.getbbox(t)
        d.text(((x0 + x1) / 2 - (bb[2] - bb[0]) / 2, y), t, font=font, fill=LINE)
        y += hh


def arrow(pts, lw=4, head=18):
    d.line(pts, fill=LINE, width=lw, joint="curve")
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    if y1 < y0:
        d.polygon([(x1, y1), (x1 - head * 0.6, y1 + head), (x1 + head * 0.6, y1 + head)], fill=LINE)
    elif y1 > y0:
        d.polygon([(x1, y1), (x1 - head * 0.6, y1 - head), (x1 + head * 0.6, y1 - head)], fill=LINE)
    elif x1 > x0:
        d.polygon([(x1, y1), (x1 - head, y1 - head * 0.6), (x1 - head, y1 + head * 0.6)], fill=LINE)
    else:
        d.polygon([(x1, y1), (x1 + head, y1 - head * 0.6), (x1 + head, y1 + head * 0.6)], fill=LINE)


# ---- 输入：扫描时钟 ------------------------------------------------------
d.text((18, 150), "clk", font=f_big, fill=LINE)
d.text((18, 205), "CLK1", font=f_small, fill=LINE)
d.text((18, 245), "1Hz～数kHz", font=f_tiny, fill=LINE)

# ---- 三个可编程功能块 ----------------------------------------------------
box(175, 120, 405, 290, ["扫描计数器", "cnt[1:0]"], font=f_mid)
box(490, 110, 745, 300, ["数据选择器", "data_mux"], font=f_mid)
box(830, 110, 1085, 290, ["7 段译码器", "全片 ×1"], font=f_mid)
box(830, 390, 1085, 520, ["位信号驱动", "（板外 NPN 反相）"], font=f_small, fill=FILL2)

# ---- 数码管 --------------------------------------------------------------
box(1180, 80, 1520, 350, ["3 位数码管", "共阴", "段：a～g", "位：SEG0～SEG2"], font=f_small)

# ---- 连线 ----------------------------------------------------------------
arrow([(128, 205), (171, 205)])
arrow([(407, 205), (486, 205)])
d.text((412, 158), "cnt", font=f_small, fill=LINE)

arrow([(747, 200), (826, 200)])
d.text((752, 155), "Y[3:0]", font=f_tiny, fill=LINE)

arrow([(1087, 185), (1176, 185)])
d.text((1092, 140), "a～g", font=f_small, fill=LINE)

# 位选通道：data_mux -> 位信号驱动 -> 数码管
arrow([(617, 302), (617, 455), (826, 455)])
d.text((628, 352), "SEG[7:0]，SEG[7:3]=0", font=f_tiny, fill=LINE)

arrow([(1087, 455), (1132, 455), (1132, 300), (1176, 300)])

img.save(OUT)
print("saved", OUT, img.size)
