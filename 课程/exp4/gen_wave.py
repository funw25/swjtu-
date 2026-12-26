# -*- coding: utf-8 -*-
"""从 ModelSim 导出的 VCD 生成波形窗口图片（按时间段分段出图）。"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "img")
os.makedirs(IMG, exist_ok=True)

FONTS = r"C:\Windows\Fonts"


def font(path, size, index=0):
    try:
        return ImageFont.truetype(path, size, index=index)
    except Exception:
        return ImageFont.truetype(path, size)


UI = os.path.join(FONTS, "segoeui.ttf")
MONO = os.path.join(FONTS, "consola.ttf")
CJK = os.path.join(FONTS, "msyh.ttc")


# ---------------------------------------------------------------- VCD 解析
def parse_vcd(path):
    """两层扫描：先收集 $var 声明挑选标识符，再解析取值。

    ModelSim 会把实例端口的总线拆成单比特，因此 d、Q 要挑 4 位宽的声明；
    其余单比特信号优先取顶层测试模块里的声明。
    """
    want_wide = ("d", "Q")
    want_bit = ("clkin", "clr", "load", "en", "upd", "co")

    decls = []          # (scope_names, name, width, ident)
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()

    scope = []
    for line in text.split("\n"):
        line = line.strip()
        if line.startswith("$scope"):
            scope.append(line.split()[2])
        elif line.startswith("$upscope"):
            scope.pop()
        elif line.startswith("$var"):
            parts = line.split()
            width, ident, name = int(parts[2]), parts[3], parts[4]
            decls.append((tuple(scope), name, width, ident))

    id2name = {}
    for name in want_wide:      # 优先 4 位宽的总线声明
        cands = [d for d in decls if d[1] == name and d[2] == 4]
        if cands:
            id2name[cands[0][3]] = name
    for name in want_bit:
        cands = [d for d in decls if d[1] == name and d[2] == 1]
        if cands:
            id2name[cands[0][3]] = name

    cur = {n: "0" for n in want_bit}
    cur.update({"d": "0000", "Q": "x"})
    values = {k: [] for k in id2name.values()}
    t = 0
    for line in text.split("\n"):
        line = line.strip()
        if not line or line.startswith("$"):
            continue
        if line.startswith("#"):
            t = int(line[1:]) / 1000.0
            continue
        if line.startswith("b"):
            try:
                val, ident = line[1:].split()
            except ValueError:
                continue
            if ident in id2name:
                name = id2name[ident]
                if set(val) <= {"0", "1"}:
                    cur[name] = val.lstrip("0") or "0"
                else:
                    cur[name] = "x"
                values[name].append((t, cur[name]))
            continue
        val, ident = line[0], line[1:]
        if ident in id2name:
            name = id2name[ident]
            cur[name] = val
            values[name].append((t, cur[name]))
    return values


def segs(seq, t_start, t_end):
    """裁剪到 [t_start, t_end] 的跳变段 [(a, b, value)]"""
    if not seq:
        return [(t_start, t_end, "x")]
    out = []
    pts = list(seq)
    if pts[0][0] > t_start:
        out.append((t_start, min(pts[0][0], t_end), pts[0][1]))
    for i, (t, v) in enumerate(pts):
        if t < t_start:
            cur_v = v
            continue
        a = max(t, t_start)
        if a >= t_end:
            break
        b = min(pts[i + 1][0] if i + 1 < len(pts) else t_end, t_end)
        out.append((a, b, v))
    merged = []
    for s in out:
        if merged and merged[-1][2] == s[2] and abs(merged[-1][1] - s[0]) < 1e-6:
            merged[-1] = (merged[-1][0], s[1], s[2])
        else:
            merged.append(s)
    return merged


# ---------------------------------------------------------------- 波形窗口
def draw_wave(vals, out_path, t_start, t_end, cursor=None):
    W = 1240
    name_w = 250
    x0, x1 = 260, W - 26
    rows = [
        ("div", "W2C5_2025112297_exp4_test.v"),
        ("div", "输入"),
        ("sig", "clkin", "clkin", "bit"),
        ("sig", "clr", "clr", "bit"),
        ("sig", "load", "load", "bit"),
        ("sig", "en", "en", "bit"),
        ("sig", "upd", "upd", "bit"),
        ("sig", "d", "d[3:0]", "bus"),
        ("div", "输出"),
        ("sig", "Q", "Q[3:0]", "bus"),
        ("sig", "co", "co", "bit"),
    ]
    row_h = {"div": 26, "sig": 48}
    H = 92 + sum(row_h[r[0]] for r in rows) + 22

    img = Image.new("RGB", (W, H), "#FFFFFF")
    d = ImageDraw.Draw(img)
    f_title = font(UI, 15)
    f_menu = font(UI, 14)
    f_name = font(MONO, 15)
    f_bus = font(MONO, 19)
    f_tick = font(UI, 14)
    f_cjk = font(CJK, 14)

    d.rectangle([0, 0, W - 1, H - 1], outline="#8A8A8A")
    d.rectangle([1, 1, W - 2, 30], fill="#F0F0F0")
    d.text((10, 6), "Wave - Default", font=f_title, fill="#202020")
    d.line([1, 30, W - 2, 30], fill="#B0B0B0")
    d.rectangle([1, 31, W - 2, 58], fill="#F7F7F7")
    d.line([1, 58, W - 2, 58], fill="#C8C8C8")
    for i in range(8):
        x = 12 + i * 30
        d.rectangle([x, 36, x + 22, 53], outline="#9A9A9A", fill="#EDEDED")
        d.line([x + 5, 44, x + 17, 44], fill="#6A6A6A")

    d.rectangle([1, 59, name_w, H - 2], fill="#FAFAFA")
    d.line([name_w, 59, name_w, H - 2], fill="#B0B0B0")
    d.rectangle([name_w + 1, 59, W - 2, 84], fill="#ECECEC")
    d.text((name_w + 24, 65), "Hops", font=f_menu, fill="#404040")
    d.line([1, 84, W - 2, 84], fill="#B0B0B0")

    def xt(t):
        return x0 + (x1 - x0) * (t - t_start) / (t_end - t_start)

    # 时间网格与刻度
    t = (int(t_start) // 20 + 1) * 20
    while t < t_end:
        x = xt(t)
        if t % 100 == 0:
            d.line([x, 85, x, H - 18], fill="#DCDCDC")
            lbl = str(t)
            d.text((x + 3, 87), lbl, font=f_tick, fill="#606060")
        else:
            for yy in range(86, H - 18, 7):
                d.point((x, yy), fill="#ECECEC")
        t += 20

    green = "#0B7D0B"
    y = 92
    for kind, *rest in rows:
        if kind == "div":
            d.rectangle([6, y + 2, name_w - 6, y + 21], fill="#E4E4E4", outline="#B8B8B8")
            d.text((28, y + 3), rest[0], font=f_cjk, fill="#303030")
            y += row_h["div"]
            continue
        name, label, rtype = rest
        cy = y + 24
        d.polygon([(13, cy - 6), (22, cy - 6), (17, cy - 1)], fill=green, outline=green)
        d.text((30, cy - 10), label, font=f_name, fill="#101010")
        seq = segs(vals[name], t_start, t_end)
        if rtype == "bit":
            top, bot = cy - 17, cy + 15
            prev = None
            for (a, b, v) in seq:
                lev = top if v == "1" else bot
                xa, xb = xt(a), xt(b)
                d.line([xa, lev, xb, lev], fill=green, width=2)
                if prev is not None and prev != lev:
                    d.line([xa, prev, xa, lev], fill=green, width=2)
                prev = lev
        else:
            top, bot = cy - 20, cy + 16
            for (a, b, v) in seq:
                xa, xb = xt(a), xt(b)
                if b - a < 0.3:
                    continue
                txt = "X" if v == "x" else (str(int(v, 2)) if set(v) <= set("01") else "X")
                d.polygon([(xa, cy), (xa + 6, top), (xb - 6, top), (xb, cy),
                           (xb - 6, bot), (xa + 6, bot)], outline=green, fill="#F1FAF1")
                tw = d.textlength(txt, font=f_bus)
                if tw < (xb - xa) - 8:
                    d.text(((xa + xb) / 2 - tw / 2, cy - 11), txt, font=f_bus, fill="#101010")
        y += row_h["sig"]

    if cursor is not None:
        xc = xt(cursor)
        d.line([xc, 85, xc, H - 18], fill="#D8C000")
        txt = f"{cursor} ns"
        tw = d.textlength(txt, font=f_tick)
        d.rectangle([xc + 3, 62, xc + 12 + tw, 80], fill="#FDF6C8", outline="#D8C000")
        d.text((xc + 7, 64), txt, font=f_tick, fill="#6A5E00")

    d.text((x1 + 4, 87), "ns", font=f_tick, fill="#606060")
    img.save(out_path)
    return out_path


if __name__ == "__main__":
    vals = parse_vcd(os.path.join(HERE, "exp4.vcd"))
    print(draw_wave(vals, os.path.join(IMG, "fig_wave_a.png"), 0, 340, cursor=230))
    print(draw_wave(vals, os.path.join(IMG, "fig_wave_b.png"), 340, 780, cursor=530))
