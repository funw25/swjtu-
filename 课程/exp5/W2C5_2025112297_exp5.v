// 实验 5  可控分频器
// 学号 2025112297：sn[3:0]=2297，sn[2:0]=297
// clk_in=25MHz（PIN_89）
//   sel=0 时 clk_out=2297Hz，分频系数 N=25e6/2297=10883.76→10884
//   sel=1 时 clk_out=297Hz， 分频系数 N=25e6/297 =84175.08→84175
// 占空比 D=Th/T=70%：一个输出周期内 clk_out 高电平占 0.7N 个时钟拍
module W2C5_2025112297_exp5 (
    input  wire clk_in,    // 分频器时钟输入，25MHz，接 PIN_89
    input  wire sel,       // 分频比选择开关，接 SW0
    output reg  clk_out    // 分频输出，占空比 70%，接 LED0
);

    // N  = 25MHz / f_out，四舍五入取整
    // TH = 0.7 × N，     四舍五入取整
    localparam [16:0] N0 = 17'd10884;   // 25e6/2297=10883.76→10884，f=2296.95Hz
    localparam [16:0] H0 = 17'd7619;    // 0.7×10884=7618.8→7619，D=70.0018%
    localparam [16:0] N1 = 17'd84175;   // 25e6/297=84175.08→84175，f=297.0003Hz
    localparam [16:0] H1 = 17'd58923;   // 0.7×84175=58922.5→58923，D=70.0006%

    // 84175>65535，计数器至少需要 17 位
    reg  [16:0] cnt;                    // 分频计数器，计 0～N-1
    wire [16:0] N  = sel ? N1 : N0;     // 当前分频系数由 sel 选出
    wire [16:0] TH = sel ? H1 : H0;     // 当前高电平拍数由 sel 选出

    initial cnt = 17'd0;                // 上电初值确定为 0，输出从第一个时钟沿开始翻转

    // 计数器：0～N-1 循环。判归零用 >= 而不用 ==，sel 由 297Hz 档切到 2297Hz
    // 档时计数值已经超过新档的 N，下一个时钟沿立即归零，不必等计数器溢出。
    always @(posedge clk_in) begin
        if (cnt >= N - 17'd1)
            cnt <= 17'd0;
        else
            cnt <= cnt + 17'd1;
    end

    // 输出：cnt<TH 时为高电平，共 TH 拍；其余 N-TH 拍为低电平，因此 D=TH/N。
    // 输出用寄存器赋值，翻转只发生在时钟沿上，clk_out 没有组合毛刺。
    always @(posedge clk_in) begin
        if (cnt < TH)
            clk_out <= 1'b1;
        else
            clk_out <= 1'b0;
    end

endmodule