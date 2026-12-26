# -*- coding: utf-8 -*-
p = "build_docx.py"
s = open(p, encoding="utf-8").read()
old = ('    "另一类是 WQCU_PARALLEL_USER_SHOULD_SPECIFY_NUM_PROC（未指定并行处理器数）与 "\n'
       '    "WCUT_CUT_ATOM_PINS_WITH_INCOMPLETE_IO_ASSIGNMENTS（引脚 I/O 标准未指定），两项均不影响功能与下载。"')
new = ('    "另一类是 WQCU_PARALLEL…（未指定并行处理器数）与 WCUT_CUT_ATOM_PINS…（引脚 I/O 标准未指定），"\n'
       '    "两项均不影响功能与下载。"')
if old in s:
    open(p, "w", encoding="utf-8").write(s.replace(old, new, 1))
    print("patched")
else:
    print("MISS")
