// ============================================================================
// Lab 5 test bench   W2C5_2025112304_exp5_test.v
// Covers sel = 0 (2304 Hz) and sel = 1 (304 Hz).
// The clock period is 40 ns (25 MHz), so every measured quantity is read in ns
// without unit conversion. Time stamps on both clk_out edges give the period T,
// the high time Th, the frequency f = 1e9/T and the duty cycle D = 100*Th/T.
// NOTE: keep this file pure ASCII; see the note in the design file.
// ============================================================================
`timescale 1ns/1ps

module W2C5_2025112304_exp5_test;

    reg  clk_in;
    reg  sel;
    wire clk_out;

    W2C5_2025112304_exp5 uut (
        .clk_in  (clk_in),
        .sel     (sel),
        .clk_out (clk_out)
    );

    // 25 MHz clock: 40 ns period, rising edges at 20 ns, 60 ns, 100 ns ...
    initial clk_in = 1'b0;
    always #20 clk_in = ~clk_in;

    time tr;            // time of the previous rising edge
    time tf;            // time of the falling edge inside the current period

    initial begin
        tr = 0;
        tf = 0;
    end

    // Falling edge: remember when the high level ends
    always @(negedge clk_out)
        tf = $time;

    // Rising edge: use this edge, the previous rising edge and the falling edge
    // of the current period to print T, f, Th and D
    always @(posedge clk_out) begin
        if (tr != 0)
            $display("t=%0d ns  sel=%b  T=%0d ns  f=%0.4f Hz  Th=%0d ns  D=%0.4f%%",
                     $time, sel, $time - tr, 1.0e9 / ($time - tr),
                     tf - tr, 100.0 * (tf - tr) / ($time - tr));
        tr = $time;
    end

    initial begin
        sel = 1'b0;              // 0 ns     measure the 2304 Hz ratio
        #1500000 sel = 1'b1;     // 1.5 ms   switch to the 304 Hz ratio
        #8500000 $stop;          // 10 ms    end, both ratios measured over full periods
    end

endmodule
