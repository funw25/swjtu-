// 功能：1~10 循环的十进制可逆计数；异步清零、同步置数、
//       同步使能；加计数到 10 / 减计数到 1 输出进位标志 co
module W2C5_2025112297_exp4 (
    input  wire       clkin,   // 时钟输入，接实验箱 CLK0
    input  wire       clr,     // 异步清零，高有效，接 SW0
    input  wire       load,    // 同步置数，高有效，接 SW3
    input  wire       en,      // 同步使能，高有效，接 SW1
    input  wire       upd,     // 计数方向：1 加计数，0 减计数，接 SW2
    input  wire [3:0] d,       // 置数数据，接 SW7~SW4
    output reg  [3:0] Q,       // 计数值，接 LED3~LED0
    output wire       co       // 进位/借位标志，接 LED4
);

    localparam [3:0] MIN_Q  = 4'd1;    // 计数下限
    localparam [3:0] MAX_Q  = 4'd10;   // 计数上限
    localparam [3:0] PRESET = 4'd1;    // 非法状态（0、11~15）的恢复值
    wire legal = (Q >= MIN_Q) && (Q <= MAX_Q);
    // 次态：加计数 10→1，减计数 1→10；非法状态下一拍回到 1
    wire [3:0] next_q = !legal ? PRESET :
                        upd    ? (Q == MAX_Q ? MIN_Q : Q + 4'd1)
                               : (Q == MIN_Q ? MAX_Q : Q - 4'd1);

    always @(posedge clkin or posedge clr) begin
        if (clr)
            Q <= 4'd0;             // 异步清零，不等时钟沿
        else if (load)
            Q <= d;                // 同步置数，载入 SW7~SW4
        else if (en)
            Q <= next_q;           // 同步使能，en=0 时保持
    end

    assign co = en && legal && (upd ? (Q == MAX_Q) : (Q == MIN_Q));

endmodule
