# =========================================================================
# W2C5_2025112297_exp4  十进制可逆计数器  ModelSim 仿真脚本
# 用法：打开 ModelSim → File → Change Directory 到 exp4 目录 →
#       Transcript 输入：do sim.do   回车
# 重跑：restart -f  再  run -all
# 仿真结果文件（WLF）随本次会话生成，提交时另存为
#   W2C5_2025112297_exp4_test.wlf
# =========================================================================

# 没有 work 库时自动建一个；已有则复用
if {![file exists work]} { vlib work }

vlog W2C5_2025112297_exp4.v W2C5_2025112297_exp4_test.v

# 打开仿真会话，指定波形数据文件名
vsim -wlf W2C5_2025112297_exp4_test.wlf work.W2C5_2025112297_exp4_test

# 被测文件名分割条（含学号）
add wave -divider {W2C5_2025112297_exp4_test.v}

# 输入信号在上
add wave -divider {输入}
add wave -position end sim:/W2C5_2025112297_exp4_test/clkin
add wave -position end sim:/W2C5_2025112297_exp4_test/clr
add wave -position end sim:/W2C5_2025112297_exp4_test/load
add wave -position end sim:/W2C5_2025112297_exp4_test/en
add wave -position end sim:/W2C5_2025112297_exp4_test/upd
add wave -radix unsigned -position end sim:/W2C5_2025112297_exp4_test/d

# 输出信号在下；Q 用无符号十进制，直接读出 1~10
add wave -divider {输出}
add wave -radix unsigned -position end sim:/W2C5_2025112297_exp4_test/Q
add wave -position end sim:/W2C5_2025112297_exp4_test/co

# 显示完整层次路径、时间单位设为 ns
configure wave -namecolwidth 250
configure wave -signalnamewidth 0
configure wave -timelineunits ns

run -all
wave zoom full

# 只看加计数段（报告图 5（a））：wave zoom range 0ns 340ns
# 只看减计数与置数段（报告图 5（b））：wave zoom range 340ns 780ns
