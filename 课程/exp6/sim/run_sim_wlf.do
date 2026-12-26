vlib work
vmap work work
vlog -work work ../W2C5_2025112297_exp6.v
vlog -work work ../W2C5_2025112297_exp6_1.v
vlog -work work ../W2C5_2025112297_exp6_2.v
vlog -work work ../W2C5_2025112297_exp6_3.v
vlog -work work ../W2C5_2025112297_exp6_test.v
vsim -c -wlf W2C5_2025112297_exp6_test.wlf work.W2C5_2025112297_exp6_test
add wave -r /*
run -all
quit -f
