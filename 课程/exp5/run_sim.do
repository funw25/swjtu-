# ---------------------------------------------------------------------------
# 实验5 可控分频器  一键仿真脚本
# 用法：ModelSim 菜单 File > Change Directory 选到 exp5 目录，
#       然后在 Transcript 窗口输入：  do run_sim.do
# 作用：建 work 库、编译两个 .v、启动仿真、把 4 个信号加到波形窗口、跑到 10 ms 停下
# ---------------------------------------------------------------------------
vlib work
vlog W2C5_2025112297_exp5.v W2C5_2025112297_exp5_test.v

# -wlf 直接生成提交要求的波形文件名
vsim -wlf W2C5_2025112297_exp5_test.wlf -voptargs=+acc work.W2C5_2025112297_exp5_test

# 波形窗口：输入在上、输出在下
add wave -divider "inputs"
add wave -radix binary   sim:/W2C5_2025112297_exp5_test/clk_in
add wave -radix binary   sim:/W2C5_2025112297_exp5_test/sel
add wave -divider "output"
add wave -radix binary   sim:/W2C5_2025112297_exp5_test/clk_out
add wave -radix unsigned sim:/W2C5_2025112297_exp5_test/uut/cnt

configure wave -namecolwidth 200
configure wave -valuecolwidth 90
configure wave -timelineunits ns

run -all
