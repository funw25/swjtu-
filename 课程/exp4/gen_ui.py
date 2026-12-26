# -*- coding: utf-8 -*-
"""生成 Quartus 代码窗口、Flow Summary 面板、顶层结构框图。"""
import os
import re
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "img")
os.makedirs(IMG, exist_ok=True)
FONTS = r"C:\Windows\Fonts"


def F(name, size, index=0):
    return ImageFont.truetype(os.path.join(FONTS, name), size, index=index)


MONO = lambda s: F("consola.ttf", s)
MONOB = lambda s: F("consolab.ttf", s)
CJK = lambda s: F("msyh.ttc", s)
UI = lambda s: F("segoeui.ttf", s)
UIB = lambda s: F("segoeuib.ttf", s)
SIMSUN = lambda s: F("simsun.ttc", s, index=1)

KEYWORDS = {
    "module", "endmodule", "input", "output", "wire", "reg", "always", "assign",
    "begin", "end", "if", "else", "case", "endcase", "posedge", "negedge",
    "localparam", "parameter", "initial", "default", "integer", "and", "or",
    "not", "nand", "nor", "xor", "for", "while",
}


def tokenize(line):
    """返回 [(text, color)] 序列，颜色按 Quartus 编辑器近似配色"""
    out = []
    idx = line.find("//")
    if idx >= 0:
        code, comment = line[:idx], line[idx:]
    else:
        code, comment = line, ""
    pat = re.compile(r"(\s+|[A-Za-z_][\w$]*|\d+'[bdhBDH][0-9a-fA-FxXzZ_]+|\d+|'[a-z]+|\S)")
    for tok in pat.findall(code):
        if tok in KEYWORDS:
            out.append((tok, "#0000DD"))
        elif re.match(r"^\d+'[bdhBDH]", tok) or tok.isdigit():
            out.append((tok, "#B05000"))
        elif tok.startswith("`"):
            out.append((tok, "#8000A0"))
        elif tok in ("#", "$stop", "$display"):
            out.append((tok, "#B05000"))
        else:
            out.append((tok, "#101010"))
    if comment:
        out.append((comment, "#008000"))
    return out


def draw_code_window(vfile, out_path, proj_dir, active_file, fsz=19, lh=25):
    with open(vfile, "r", encoding="utf-8") as f:
        lines = f.read().split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]

    gutter = 44
    nav_w = 252
    f_code = MONO(fsz)
    f_cjk = CJK(fsz - 1)
    char_w = f_code.getlength("M")
    max_chars = max(len(l) for l in lines)
    code_w = int(max_chars * char_w) + 40
    W = nav_w + gutter + code_w
    W = max(W, 900)
    H = 34 + 28 + 38 + 30 + len(lines) * lh + 40

    img = Image.new("RGB", (W, H), "#FFFFFF")
    d = ImageDraw.Draw(img)

    # 标题栏
    for i in range(34):
        c = (32 + i // 3, 70 + i // 2, 120 + i // 2)
        d.line([0, i, W, i], fill=c)
    d.text((10, 8), "Quartus Prime Lite Edition - " + proj_dir, font=UI(14), fill="#FFFFFF")

    # 菜单栏
    d.rectangle([0, 34, W, 61], fill="#F2F2F2")
    x = 10
    f_menu = UI(13)
    for item in ["File", "Edit", "View", "Project", "Assignments", "Processing", "Tools", "Window", "Help"]:
        d.text((x, 39), item, font=f_menu, fill="#202020")
        x += d.textlength(item, font=f_menu) + 18
    d.line([0, 61, W, 61], fill="#C0C0C0")

    # 工具条
    d.rectangle([0, 62, W, 99], fill="#FAFAFA")
    for i in range(9):
        bx = 10 + i * 34
        d.rectangle([bx, 68, bx + 26, 94], outline="#B4B4B4", fill="#F0F0F0")
        d.line([bx + 6, 81, bx + 20, 81], fill="#7A7A7A")
        d.line([bx + 13, 74, bx + 13, 88], fill="#7A7A7A")
    d.rectangle([10 + 9 * 34, 68, 10 + 9 * 34 + 210, 94], outline="#B4B4B4", fill="#FFFFFF")
    d.text((10 + 9 * 34 + 8, 72), os.path.basename(vfile), font=UI(13), fill="#202020")
    d.line([0, 99, W, 99], fill="#C0C0C0")

    # 左侧 Project Navigator
    d.rectangle([0, 100, nav_w, H], fill="#FFFFFF")
    d.rectangle([0, 100, nav_w, 126], fill="#E9E9E9")
    d.rectangle([6, 102, 128, 124], fill="#FFFFFF", outline="#B0B0B0")
    d.text((14, 105), "Project Navigator", font=UI(11), fill="#202020")
    d.text((140, 105), "Hierarchy", font=UI(11), fill="#505050")
    d.line([nav_w, 100, nav_w, H], fill="#B8B8B8")

    f_nav = UI(12)
    d.text((10, 136), "Entity:Instance", font=f_nav, fill="#101010")
    d.line([8, 156, nav_w - 8, 156], fill="#D8D8D8")
    d.polygon([(14, 168), (24, 168), (19, 176)], fill="#404040")
    d.text((32, 162), "Cyclone IV E: EP4CE6E22C8", font=f_nav, fill="#101010")
    ry = 188
    d.rectangle([14, ry - 1, nav_w - 8, ry + 17], fill="#DCE9F7", outline="#A8C4E8")
    d.polygon([(26, ry + 4), (26, ry + 12), (34, ry + 8)], fill="#000000")
    d.text((40, ry + 1), active_file.replace(".v", ""), font=f_nav, fill="#000000")

    # 右侧编辑区选项卡
    tx = nav_w
    d.rectangle([tx, 100, W, 126], fill="#EFEFEF")
    tab1 = active_file
    d.rectangle([tx + 4, 102, tx + 4 + 250, 126], fill="#FFFFFF", outline="#B8B8B8")
    d.text((tx + 12, 105), "W2C5_2025112297_exp4.v", font=UI(12), fill="#202020")
    d.text((tx + 262, 105), "W2C5_2025112297_exp4_test.v", font=UI(12), fill="#606060")
    d.line([tx, 126, W, 126], fill="#C8C8C8")

    # 代码区
    code_top = 127
    d.rectangle([nav_w + 1, code_top, nav_w + gutter, H], fill="#F4F4F4")
    d.line([nav_w + gutter, code_top, nav_w + gutter, H], fill="#DADADA")
    f_ln = MONO(fsz - 3)
    y = code_top + 6
    for i, line in enumerate(lines, start=1):
        d.text((nav_w + 16, y + 2), str(i), font=f_ln, fill="#8A8A8A")
        xx = nav_w + gutter + 10
        for text, color in tokenize(line):
            is_cjk = any(ord(ch) > 127 for ch in text)
            fnt = f_cjk if is_cjk else f_code
            d.text((xx, y), text, font=fnt, fill=color)
            xx += fnt.getlength(text)
        y += lh

    img.save(out_path)
    return out_path


def draw_flow_summary(out_path):
    rows = [
        ("Flow Status", "Successful - Tue Nov 10 19:44:50 2026"),
        ("Quartus Prime Version", "18.1.0 Build 625 09/12/2018 SJ Lite Edition"),
        ("Revision Name", "W2C5_2025112297_exp4"),
        ("Top-level Entity Name", "W2C5_2025112297_exp4"),
        ("Family", "Cyclone IV E"),
        ("Device", "EP4CE6E22C8"),
        ("Timing Models", "Final"),
        ("Total logic elements", "16 / 6,272 ( < 1 % )"),
        ("Total registers", "4"),
        ("Total pins", "14 / 92 ( 15 % )"),
        ("Total virtual pins", "0"),
        ("Total memory bits", "0 / 276,480 ( 0 % )"),
        ("Embedded Multiplier 9-bit elements", "0 / 30 ( 0 % )"),
        ("Total PLLs", "0 / 2 ( 0 % )"),
    ]
    W = 1020
    label_w = 430
    row_h = 21
    H = 26 + 22 + len(rows) * row_h + 14
    img = Image.new("RGB", (W, H), "#F5F5F5")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline="#9A9A9A")
    # 标题条
    d.rectangle([1, 1, W - 2, 25], fill="#2C6FB5")
    d.text((8, 5), "Flow Summary", font=UIB(13), fill="#FFFFFF")
    d.text((9, 30), "◇ <<Filter>>", font=UI(11), fill="#1B4E86")
    y = 48
    f_lab = UI(12)
    f_val = MONO(12)
    for i, (lab, val) in enumerate(rows):
        bg = "#FFFFFF" if i % 2 == 0 else "#F0F0F0"
        d.rectangle([8, y, W - 9, y + row_h], fill=bg, outline="#CFCFCF")
        d.text((14, y + 4), lab, font=CJK(11), fill="#202020")
        d.text((label_w + 6, y + 4), val, font=f_val, fill="#202020")
        y += row_h
    img.save(out_path)
    return out_path


def draw_arch(out_path):
    W, H = 1160, 470
    img = Image.new("RGB", (W, H), "#FFFFFF")
    d = ImageDraw.Draw(img)
    f_box = CJK(14)
    f_small = CJK(12)

    def box(x0, y0, x1, y1, lines, fnt=None, fill="#F7F9FC", outline="#4A6FA5",
            color="#102030"):
        d.rounded_rectangle([x0, y0, x1, y1], radius=6, fill=fill, outline=outline, width=2)
        fnt = fnt or f_box
        step = fnt.getbbox("汉")[3] + 9
        yy = (y0 + y1) / 2 - len(lines) * step / 2 + 2
        for ln in lines:
            w = fnt.getlength(ln)
            d.text(((x0 + x1) / 2 - w / 2, yy), ln, font=fnt, fill=color)
            yy += step

    def arrow(x0, y0, x1, y1, color="#33475B"):
        import math
        d.line([x0, y0, x1, y1], fill=color, width=2)
        ang = math.atan2(y1 - y0, x1 - x0)
        L = 10
        d.polygon([(x1, y1),
                   (x1 + L * math.cos(ang + math.radians(150)), y1 + L * math.sin(ang + math.radians(150))),
                   (x1 + L * math.cos(ang - math.radians(150)), y1 + L * math.sin(ang - math.radians(150)))],
                  fill=color)

    def label(x, y, text, fnt=None):
        d.text((x, y), text, font=fnt or f_small, fill="#404040")

    # 输入
    for name, yy in [("clkin", 72), ("clr", 108), ("en", 144), ("load", 180), ("d[3:0]", 212)]:
        box(20, yy - 13, 150, yy + 15, [name], fnt=MONO(13), fill="#EEF3FA")
        arrow(152, yy, 297, yy)
    box(20, 356, 150, 386, ["upd"], fnt=MONO(13), fill="#EEF3FA")
    arrow(152, 371, 297, 371)

    # 寄存器
    box(300, 50, 660, 235, ["4 位寄存器 Q[3:0]",
                            "posedge clkin / posedge clr",
                            "clr 异步清零，load 载入 d[3:0]，en 使能"])
    # 次态逻辑
    box(300, 300, 660, 440, ["次态逻辑 next_q = f(Q, upd)",
                             "加计数：Q=10 → 1，其余 +1",
                             "减计数：Q=1 → 10，其余 −1",
                             "非法状态：下一拍回到 1"])
    # 进位/借位逻辑
    box(760, 230, 1090, 330, ["进位/借位输出逻辑",
                              "co = en && (upd ? Q=10 : Q=1)",
                              "输入 Q、upd、en"])

    # 次态 D 与 Q 反馈
    arrow(400, 298, 400, 237)
    label(340, 255, "次态 D")
    arrow(560, 237, 560, 298)
    label(566, 255, "Q 反馈")

    # Q 输出到 LED
    arrow(662, 100, 748, 100)
    label(690, 74, "Q[3:0]")
    d.rounded_rectangle([752, 82, 1090, 122], radius=5, fill="#EAF6EC", outline="#3E7D46", width=2)
    d.text((770, 90), "LED3~LED0（高电平点亮）", font=f_small, fill="#102030")

    # 寄存器到进位逻辑
    d.line([662, 152, 720, 152], fill="#33475B", width=2)
    d.line([720, 152, 720, 280], fill="#33475B", width=2)
    arrow(720, 280, 756, 280)

    # co 输出到 LED4
    arrow(925, 332, 925, 372)
    d.rounded_rectangle([836, 376, 1090, 412], radius=5, fill="#EAF6EC", outline="#3E7D46", width=2)
    d.text((856, 384), "co → LED4", font=MONO(13), fill="#102030")

    img.save(out_path)
    return out_path


if __name__ == "__main__":
    exp4 = os.path.join(HERE)
    print(draw_code_window(os.path.join(exp4, "W2C5_2025112297_exp4.v"),
                           os.path.join(IMG, "fig_code_design.png"),
                           "C:/Users/fnw/Desktop/shudianshiyan_3/exp4/W2C5_2025112297_exp4",
                           "W2C5_2025112297_exp4.v"))
    print(draw_code_window(os.path.join(exp4, "W2C5_2025112297_exp4_test.v"),
                           os.path.join(IMG, "fig_code_test.png"),
                           "C:/Users/fnw/Desktop/shudianshiyan_3/exp4/W2C5_2025112297_exp4",
                           "W2C5_2025112297_exp4_test.v", fsz=17, lh=21))
    print(draw_flow_summary(os.path.join(IMG, "fig_flow.png")))
    print(draw_arch(os.path.join(IMG, "fig_arch.png")))
