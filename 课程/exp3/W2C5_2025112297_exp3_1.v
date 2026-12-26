module W2C5_2025112297_exp3_1 (clk, en, Q);

    input            clk;     
    input            en;      
    output reg [2:0] Q;        

    always @ (posedge clk)
    begin
        if (en == 1'b1)
        begin
            if (Q < 3'd6)
                Q <= Q + 1'b1;     
            else
                Q <= 0;           
        end
        else
            Q <= Q;                
    end

endmodule
