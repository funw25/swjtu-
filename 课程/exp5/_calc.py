import math
for f in (2304, 304):
    n = round(25e6 / f)
    th = round(0.7 * n)
    f_real = 25e6 / n
    d = 100.0 * th / n
    print(f"目标 {f} Hz: N={n}, 25e6/目标={25e6/f:.4f}, 实际 f={f_real:.4f}, 误差={(f_real-f)/f*100:+.4f}%")
    print(f"   TH={th} (0.7N={0.7*n:.2f}), D={d:.4f}%, 偏差={d-70:+.4f} 个百分点")
    print(f"   T={n*40}ns={n*40/1000:.3f}us, Th={th*40}ns={th*40/1000:.3f}us")
    print(f"   位宽需要 {n.bit_length()} 位")
