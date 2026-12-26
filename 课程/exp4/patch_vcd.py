# -*- coding: utf-8 -*-
"""修正 VCD 解析：d 在 uut 作用域被拆成 4 个单比特，需按位宽挑选正确的标识符。"""
p = "gen_wave.py"
s = open(p, encoding="utf-8").read()

start = s.index("def parse_vcd(path):")
end = s.index("def segs(seq, t_start, t_end):")
new = '''def parse_vcd(path):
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
    for line in text.split("\\n"):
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
    for line in text.split("\\n"):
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


'''
s = s[:start] + new + s[end:]
open(p, "w", encoding="utf-8").write(s)
print("parse_vcd rewritten")
