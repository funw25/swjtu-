// ============================================================================
// Lab 5   Controllable frequency divider
// Student ID ending 2304: sn[3:0] = 2304, sn[2:0] = 304
// clk_in = 25 MHz (PIN_89)
//   sel = 0 -> clk_out = 2304 Hz, N = 25e6/2304  = 10850.69 -> 10851
//   sel = 1 -> clk_out = 304 Hz,  N = 25e6/304   = 82236.84 -> 82237
// Duty cycle D = Th/T = 70%: clk_out is high for 0.7N clock cycles per period
// NOTE: keep this file pure ASCII. A text editor that saves the file in the
// local ANSI code page deletes the non-ASCII characters and leaves a syntax
// error in the middle of the module.
// ============================================================================
module W2C5_2025112304_exp5 (
    input  wire clk_in,    // divider clock input, 25 MHz, PIN_89
    input  wire sel,       // ratio select switch, SW0
    output reg  clk_out    // divided output, 70% duty cycle, LED0
);

    // N  = 25 MHz / f_out, rounded to nearest integer
    // TH = 0.7 * N,         rounded to nearest integer
    localparam [16:0] N0 = 17'd10851;   // 25e6/2304 = 10850.69 -> 10851, f = 2303.94 Hz
    localparam [16:0] H0 = 17'd7596;    // 0.7*10851  = 7595.7   -> 7596,  D = 70.0028%
    localparam [16:0] N1 = 17'd82237;   // 25e6/304  = 82236.84 -> 82237, f = 303.9994 Hz
    localparam [16:0] H1 = 17'd57566;   // 0.7*82237  = 57565.9  -> 57566, D = 70.0001%

    // 82237 > 65535, so the counter needs at least 17 bits
    reg  [16:0] cnt;                    // counts 0 .. N-1
    wire [16:0] N  = sel ? N1 : N0;     // current ratio selected by sel
    wire [16:0] TH = sel ? H1 : H0;     // current high-level count selected by sel

    initial cnt = 17'd0;                // known start value, output toggles from the first edge

    // Counter: 0 .. N-1. The >= test lets a switch from the 304 Hz ratio to the
    // 2304 Hz ratio recover on the next clock edge instead of wrapping around.
    always @(posedge clk_in) begin
        if (cnt >= N - 17'd1)
            cnt <= 17'd0;
        else
            cnt <= cnt + 17'd1;
    end

    // Output: high while cnt < TH (TH cycles), low for the remaining N-TH
    // cycles, so D = TH/N. The output is registered, so its edges align with
    // clk_in and no combinational glitch appears on clk_out.
    always @(posedge clk_in) begin
        if (cnt < TH)
            clk_out <= 1'b1;
        else
            clk_out <= 1'b0;
    end

endmodule
