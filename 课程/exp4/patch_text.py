# -*- coding: utf-8 -*-
"""修正仿真分析（3）（4）两段与实测波形不一致的表述。"""
p = "build_docx.py"
s = open(p, encoding="utf-8").read()

old3 = ('    ("（3）使能保持。252 ns 关闭 en 后，270 ns 与 290 ns 两个上升沿都没有改变 Q，Q 停在 1；500 ns 关闭 en 后 "\n'
        '     "Q 停在 10。两次保持说明 else if (en) 分支在 en=0 时确实不执行赋值，计数器相当于被暂停，恢复使能后从暂停值继续计数。"),')
new3 = ('    ("（3）使能保持。252 ns 关闭 en 后，270 ns 的上升沿没有改变 Q，Q 停在 1；500 ns 关闭 en 后，510 ns 的上升沿"\n'
        '     "同样保持 Q=10。两次保持说明 else if (en) 分支在 en=0 时确实不执行赋值，计数器相当于被暂停，恢复使能后"\n'
        '     "从暂停值继续计数。"),')

old4 = '"272 ns 恢复使能后，290 ns 的上升沿 Q 由 1 变为 10，完成减计数方向的回绕；此后 310 ns 为 9，330 ns 为 8，…，"'
new4 = '"272 ns 恢复使能后，co 立即输出高电平并在 290 ns 回绕后撤销；290 ns 的上升沿 Q 由 1 变为 10，完成减计数方向的回绕；此后 310 ns 为 9，330 ns 为 8，…，"'

for a, b in ((old3, new3), (old4, new4)):
    if a in s:
        s = s.replace(a, b, 1)
        print("ok:", a[:24])
    else:
        print("MISS:", a[:40])

open(p, "w", encoding="utf-8").write(s)
