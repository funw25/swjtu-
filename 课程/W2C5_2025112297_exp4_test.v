// 实验 4 十进制可逆计数器 测试文件  W2C5_2025112297_exp4_test.v
// 覆盖：清零、加计数、使能保持、减计数、同步置数、置入 Q>10 的恢复
`timescale 1ns/1ps

module W2C5_2025112297_exp4_test;

    reg        clkin;
    reg        clr;
    reg        load;
    reg        en;
    reg        upd;
    reg  [3:0] d;
    wire [3:0] Q;
    wire       co;

    W2C5_2025112297_exp4 uut (
        .clkin (clkin),
        .clr   (clr),
        .load  (load),
        .en    (en),
        .upd   (upd),
        .d     (d),
        .Q     (Q),
        .co    (co)
    );

    // 周期 20 ns 的时钟，上升沿在 10 ns、30 ns、50 ns …
    initial clkin = 1'b0;
    always #10 clkin = ~clkin;

    initial begin
        clr  = 1'b0;
        load = 1'b0;
        en   = 1'b0;
        upd  = 1'b1;
        d    = 4'd1;
        #5   clr  = 1'b1;              // 5 ns   异步清零
        #30  clr  = 1'b0;              // 35 ns  撤销清零
        #5   en   = 1'b1;              // 40 ns  加计数 1~10
        #212 en   = 1'b0;              // 252 ns 关闭使能，观察保持
        #10  upd  = 1'b0;              // 262 ns 切换为减计数
        #10  en   = 1'b1;              // 272 ns 减计数 10~1
        #228 en   = 1'b0;              // 500 ns 关闭使能，Q 停在 10
        #12  d = 4'd5;  load = 1'b1;   // 512 ns 同步置数 5
        #33  load = 1'b0;              // 545 ns 撤销置数
        #10  en   = 1'b1;              // 555 ns 从 5 继续减计数
        #105 en   = 1'b0;              // 660 ns 关闭使能
        #10  d = 4'd12; load = 1'b1;   // 670 ns 置入非法值 12
        #30  load = 1'b0;              // 700 ns Q=12
        #10  en   = 1'b1;              // 710 ns 下一拍回到 1
        #70  $stop;                    // 780 ns 结束仿真
    end

    always @(posedge clkin) begin
        #1 $display("time=%0d ns  upd=%b en=%b load=%b clr=%b d=%2d Q=%2d co=%b",
                    $time, upd, en, load, clr, d, Q, co);
    end

endmodule
