module W2C5_2025112297_exp3_2 (codeout, x);

    input      [2:0] x;        
    output     [6:0] codeout;  

    reg        [6:0] codeout;  

    always @ (*)               
    begin
        case (x)
            3'd0: codeout = 7'b1111100;   
            3'd1: codeout = 7'b0111110;   
            3'd2: codeout = 7'b0011111;   
            3'd3: codeout = 7'b0001111;   
            3'd4: codeout = 7'b0000111;   
            3'd5: codeout = 7'b0000011;   
            3'd6: codeout = 7'b0000001;   
            default: codeout = 7'b0000000; 
        endcase
    end

endmodule
