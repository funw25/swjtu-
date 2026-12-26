# -*- coding: utf-8 -*-
p = "build_record.py"
s = open(p, encoding="utf-8").read()

# 1) 五 的引子放到模板提示行之后
old = '''# 五、留一行引子，正文由手写记录页照片替换
Cursor(p5._p).add(make_par(
    "（本项内容见下方手写记录页照片：单脉冲测试记录、加减计数状态转移图、逻辑分析仪实测波形与"
    "时钟频率、触发字、采样率三项参数）", space_before=6)._p)'''
new = '''# 五、留一行引子，正文由手写记录页照片替换（放在模板提示行之后）
p5_hint = find_par("波形图、真值表、采样率、触发字、时钟频率")
Cursor(p5_hint._p).add(make_par(
    "（本项内容见下方手写记录页照片：单脉冲测试记录、加减计数状态转移图、逻辑分析仪实测波形与"
    "时钟频率、触发字、采样率三项参数）", space_before=6)._p)'''
assert old in s
s = s.replace(old, new, 1)

# 2) 表 1 加题注
old2 = '''cur.add(make_table([
    ("测试项", "操作", "实测现象", "结论"),'''
new2 = '''cur.add(make_par("表 1　单脉冲测试记录", size=10.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=2, keep_next=True)._p)
cur.add(make_table([
    ("测试项", "操作", "实测现象", "结论"),'''
assert old2 in s
s = s.replace(old2, new2, 1)

# 3) 表 1 列宽收进版心
s = s.replace("], widths=[2.0, 4.4, 5.2, 3.4])._tbl)", "], widths=[1.8, 4.0, 5.0, 3.6])._tbl)", 1)

open(p, "w", encoding="utf-8").write(s)
print("patched")
