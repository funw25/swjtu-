`timescale 1ns / 1ns

module W2C5_2025112297_exp3_test;

    reg        clk;
    reg        en;
    wire [2:0] Q;
    wire [6:0] codeout;


    W2C5_2025112297_exp3_3 uut (
        .clk    (clk),
        .en     (en),
        .Q      (Q),
        .codeout(codeout)
    );

 
    initial begin
        clk = 1'b0;
        en  = 1'b0;
    end
    always #10 clk = ~clk;


    initial begin
        #35  en = 1'b1;
        #460 en = 1'b0;
        #65  $stop;
    end


    initial begin
        $timeformat(-9, 0, " ns", 10);
        $monitor("time=%0t  en=%b  Q=%0d  codeout=%b", $time, en, Q, codeout);
    end

endmodule
