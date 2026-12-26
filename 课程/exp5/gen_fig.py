# -*- coding: utf-8 -*-
"""生成实验5预习报告的结构框图 exp5/img/fig_arch.png（Pillow 绘制）"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\fnw\Desktop\shudianshiyan_3"
OUT = os.path.join(ROOT, "exp5", "img", "fig_arch.png")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

W, H = 2100, 620
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

F = r"C:\Windows\Fonts\msyh.ttc"
f_big = ImageFont.truetype(F, 46)
f_mid = ImageFont.truetype(F, 40)
f_small = ImageFont.truetype(F, 34)
f_label = ImageFont.truetype(F, 38)

LINE = (0, 0, 0)
FILL = (240, 244, 250)


def box(x0, y0, x1, y1, lines, font=f_mid, fill=FILL, lw=4):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=LINE, width=lw)
    heights = [font.getbbox(t)[3] + 16 for t in lines]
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


# 输入信号
d.text((30, 190), "clk_in", font=f_big, fill=LINE)
d.text((30, 250), "25 MHz", font=f_small, fill=LINE)
d.text((30, 470), "sel", font=f_big, fill=LINE)
d.text((30, 530), "0 / 1", font=f_small, fill=LINE)

# 主功能块
box(220, 140, 700, 360, ["分频计数器", "cnt[16:0]，0～N−1"])
box(760, 140, 1160, 360, ["比较器", "cnt < TH"])
box(1220, 140, 1680, 360, ["输出寄存器", "clk_out <= 1'b1/1'b0"])
box(220, 470, 900, 600, ["N / TH 选择", "N=10884 或 84175，TH=7619 或 58923"], font=f_small)

# 连线
arrow([(180, 250), (216, 250)])
arrow([(702, 250), (756, 250)])
arrow([(1162, 250), (1216, 250)])
arrow([(1682, 250), (1800, 250)])
d.text((1810, 190), "clk_out", font=f_big, fill=LINE)
d.text((1810, 250), "70% 占空比", font=f_small, fill=LINE)

arrow([(180, 505), (216, 505)])
arrow([(440, 466), (440, 364)])
d.text((458, 395), "N", font=f_label, fill=LINE)
arrow([(900, 530), (985, 530), (985, 364)])
d.text((1000, 410), "TH", font=f_label, fill=LINE)

img.save(OUT)
print("saved", OUT, img.size)
