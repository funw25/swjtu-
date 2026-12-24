//==========================================================================
// File   : W2C5_2025112297_exp3_test.v
// 功能   : 顶层电路 W2C5_2025112297_exp3_3 的测试文件（ModelSim 功能仿真）
//          产生 20 ns 周期时钟；en 在 35 ns 拉高、495 ns 拉低、
//          560 ns 调用 $stop 结束仿真
//==========================================================================
`timescale 1ns / 1ns

module W2C5_2025112297_exp3_test;

    reg        clk;
    reg        en;
    wire [2:0] Q;
    wire [6:0] codeout;

    // 例化被测顶层电路（命名端口连接）
    W2C5_2025112297_exp3_3 uut (
        .clk    (clk),
        .en     (en),
        .Q      (Q),
        .codeout(codeout)
    );

    // 20 ns 周期时钟
    initial begin
        clk = 1'b0;
        en  = 1'b0;
    end
    always #10 clk = ~clk;

    // 激励：en 在 35 ns 拉高，495 ns 拉低
    initial begin
        #35  en = 1'b1;
        #460 en = 1'b0;
        #65  $stop;
    end

    // 把结果打印到 Transcript 窗口，便于逐行核对
    initial begin
        $timeformat(-9, 0, " ns", 10);
        $monitor("time=%0t  en=%b  Q=%0d  codeout=%b", $time, en, Q, codeout);
    end

endmodule
