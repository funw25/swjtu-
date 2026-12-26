// ============================================================================
// 实验 5 可控分频器 测试文件 W2C5_2025112297_exp5_test.v（中文注释版）
// 覆盖：sel=0 时的 2297Hz 输出、sel=1 时的 297Hz 输出
// clk_in 周期 40ns（25MHz），实测时间量直接以 ns 读出，不需要换算
// 在 clk_out 的上升沿与下降沿上打 $time 时间戳，直接打印周期 T、频率 f、
// 高电平时间 Th 与占空比 D=100×Th/T
// 注意：中文注释版仅供打印；工程编译用的是英文注释版
// ============================================================================
`timescale 1ns/1ps

module W2C5_2025112297_exp5_test;

    reg  clk_in;
    reg  sel;
    wire clk_out;

    W2C5_2025112297_exp5 uut (
        .clk_in  (clk_in),
        .sel     (sel),
        .clk_out (clk_out)
    );

    // 25MHz 时钟：周期 40ns，上升沿出现在 20ns、60ns、100ns…
    initial clk_in = 1'b0;
    always #20 clk_in = ~clk_in;

    time tr;            // 上一个上升沿时刻
    time tf;            // 本周期的下降沿时刻

    initial begin
        tr = 0;
        tf = 0;
    end

    // 下降沿：记录高电平结束时刻
    always @(negedge clk_out)
        tf = $time;

    // 上升沿：用本次与上次上升沿、本周期下降沿算出 T、f、Th、D
    always @(posedge clk_out) begin
        if (tr != 0)
            $display("t=%0d ns  sel=%b  T=%0d ns  f=%0.4f Hz  Th=%0d ns  D=%0.4f%%",
                     $time, sel, $time - tr, 1.0e9 / ($time - tr),
                     tf - tr, 100.0 * (tf - tr) / ($time - tr));
        tr = $time;
    end

    initial begin
        sel = 1'b0;              // 0ns     先测 sel=0，目标 2297Hz
        #1500000 sel = 1'b1;     // 1.5ms   切到 sel=1，目标 297Hz
        #8500000 $stop;          // 10ms    结束仿真，两档都测到完整周期
    end

endmodule
