module W2C5_2025112297_exp3_3 (clk, en, Q, codeout);

    input        clk;          
    input        en;           
    output [2:0] Q;            
    output [6:0] codeout;      


    W2C5_2025112297_exp3_1 u_counter (
        .clk (clk),
        .en  (en),
        .Q   (Q)
    );


    W2C5_2025112297_exp3_2 u_decoder (
        .x       (Q),
        .codeout (codeout)
    );

endmodule
