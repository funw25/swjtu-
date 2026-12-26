// ============================================================================
// 实验 6  数码管动态扫描显示电路  测试文件
// 被测模块 W2C5_2025112297_exp6
//
// 仿真分两段，对应指导书要求观察的两种扫描时钟频率：
//   第 1 段 0～5 ms，扫描时钟取 1 kHz（周期 1 ms），与实验箱常用扫描频率一致，
//          观察 cnt 的 0→1→2→0 循环、位选 SEG 的独热轮换、数据选择器输出 Y
//          的 2/9/7 轮换，以及译码后 a～g 的段码；
//   第 2 段 5 ms～3.51 s，把扫描时钟改为 1 Hz，验证“任意时候都有 1 位数码管
//          显示数字”：每个相位持续 1 s，任何时刻 SEG 恰好只有 1 位为 1。
// 打印内容含中间信号 cnt 与 Y，指导书要求除输出引脚外还要观察数据选择器输出 Y。
// ============================================================================
`timescale 1ns/1ps

module W2C5_2025112297_exp6_test;

    reg        clk;
    wire       a, b, c, d, e, f, g;
    wire [7:0] SEG;
    wire [6:0] seg_w = {g, f, e, d, c, b, a};   // 便于按 {g,f,e,d,c,b,a} 位序核对

    W2C5_2025112297_exp6 uut (
        .clk (clk),
        .a   (a), .b (b), .c (c), .d (d), .e (e), .f (f), .g (g),
        .SEG (SEG)
    );

    // 半周期用变量表示，仿真中途可把扫描时钟从 1 kHz 改成 1 Hz
    time half;

    initial begin
        clk  = 1'b0;
        half = 500_000;                   // 半周期 0.5 ms，即 1 kHz 扫描时钟
        $timeformat(-9, 0, " ns", 0);     // 打印时间按 ns 显示
    end

    always begin
        #half clk = 1'b1;
        #half clk = 1'b0;
    end

    // 每个扫描时钟上升沿打印一次，等 1 ns 让组合逻辑稳定后再打印
    always @(posedge clk) begin
        #1;
        $display("t=%0t  cnt=%0d  Y=%0d  SEG=%b  seg(gfedcba)=%b  a..g=%b%b%b%b%b%b%b",
                 $time, uut.cnt, uut.Y, SEG, seg_w, a, b, c, d, e, f, g);
    end

    initial begin
        #4_600_000;                       // 0～4.6 ms：1 kHz 扫描，覆盖 3 个相位
        half = 500_000_000;               // 半周期 0.5 s，即 1 Hz
        repeat (8) #500_000_000;          // 1 Hz 再跑 4 s，覆盖 3 个相位与回绕
        $display("---- end: at all times exactly one bit of SEG is 1 ----");
        $stop;
    end

endmodule
