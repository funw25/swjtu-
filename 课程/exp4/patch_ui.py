# -*- coding: utf-8 -*-
"""结构框图加 d[3:0] 输入；测试代码截图用更小字号以适配一页。"""
p = "gen_ui.py"
s = open(p, encoding="utf-8").read()

old_inputs = '''    # 输入
    for name, yy in [("clkin", 72), ("clr", 105), ("en", 138), ("load", 171)]:
        box(20, yy - 13, 150, yy + 15, [name], fnt=MONO(13), fill="#EEF3FA")
        arrow(152, yy, 297, yy)
    box(20, 356, 150, 386, ["upd"], fnt=MONO(13), fill="#EEF3FA")
    arrow(152, 371, 297, 371)

    # 寄存器
    box(300, 55, 660, 175, ["4 位寄存器 Q[3:0]",
                            "posedge clkin / posedge clr",
                            "clr 异步清零，load 同步置数，en 使能"])'''
new_inputs = '''    # 输入
    for name, yy in [("clkin", 72), ("clr", 108), ("en", 144), ("load", 180), ("d[3:0]", 212)]:
        box(20, yy - 13, 150, yy + 15, [name], fnt=MONO(13), fill="#EEF3FA")
        arrow(152, yy, 297, yy)
    box(20, 356, 150, 386, ["upd"], fnt=MONO(13), fill="#EEF3FA")
    arrow(152, 371, 297, 371)

    # 寄存器
    box(300, 50, 660, 235, ["4 位寄存器 Q[3:0]",
                            "posedge clkin / posedge clr",
                            "clr 异步清零，load 载入 d[3:0]，en 使能"])'''
assert old_inputs in s
s = s.replace(old_inputs, new_inputs)

s = s.replace('''    # 次态 D 与 Q 反馈
    arrow(400, 298, 400, 178)
    label(340, 232, "次态 D")
    arrow(560, 178, 560, 298)
    label(566, 232, "Q 反馈")''',
'''    # 次态 D 与 Q 反馈
    arrow(400, 298, 400, 237)
    label(340, 255, "次态 D")
    arrow(560, 237, 560, 298)
    label(566, 255, "Q 反馈")''')

s = s.replace('''    print(draw_code_window(os.path.join(exp4, "W2C5_2025112297_exp4_test.v"),
                           os.path.join(IMG, "fig_code_test.png"),
                           "C:/Users/fnw/Desktop/shudianshiyan_3/exp4/W2C5_2025112297_exp4",
                           "W2C5_2025112297_exp4_test.v", fsz=18, lh=23))''',
'''    print(draw_code_window(os.path.join(exp4, "W2C5_2025112297_exp4_test.v"),
                           os.path.join(IMG, "fig_code_test.png"),
                           "C:/Users/fnw/Desktop/shudianshiyan_3/exp4/W2C5_2025112297_exp4",
                           "W2C5_2025112297_exp4_test.v", fsz=17, lh=21))''')

open(p, "w", encoding="utf-8").write(s)
print("gen_ui patched")
