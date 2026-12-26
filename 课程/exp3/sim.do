# =========================================================================
# W2C5_2025112297_exp3  ModelSim 仿真脚本（上一版：带文件名分割条）
# 用法：打开 ModelSim → File → Change Directory 到 exp3 目录 →
#       Transcript 输入：do sim.do   回车
# 重跑：restart -f  再  run -all
# =========================================================================

# 没有 work 库时自动建一个；已有则复用
if {![file exists work]} { vlib work }

vlog W2C5_2025112297_exp3_1.v W2C5_2025112297_exp3_2.v W2C5_2025112297_exp3_3.v W2C5_2025112297_exp3_test.v

# 仿真结果文件按提交要求命名
vsim -wlf W2C5_2025112297_exp3_test.wlf work.W2C5_2025112297_exp3_test

# 第一行用分割条标出被测文件名（含学号）
add wave -divider {W2C5_2025112297_exp3_test.v}

# 输入信号在上
add wave -divider {输入}
add wave -position end sim:/W2C5_2025112297_exp3_test/clk
add wave -position end sim:/W2C5_2025112297_exp3_test/en

# 输出信号在下；Q 与 codeout 用十六进制，值短、缩放时也能显示
add wave -divider {输出}
add wave -radix hexadecimal -position end sim:/W2C5_2025112297_exp3_test/Q
add wave -radix hexadecimal -position end sim:/W2C5_2025112297_exp3_test/codeout

# 展开 codeout 的每一位，便于逐位核对哪个 LED 亮
add wave -divider {codeout 各位}
add wave -radix binary -position end sim:/W2C5_2025112297_exp3_test/codeout(6)
add wave -radix binary -position end sim:/W2C5_2025112297_exp3_test/codeout(5)
add wave -radix binary -position end sim:/W2C5_2025112297_exp3_test/codeout(4)
add wave -radix binary -position end sim:/W2C5_2025112297_exp3_test/codeout(3)
add wave -radix binary -position end sim:/W2C5_2025112297_exp3_test/codeout(2)
add wave -radix binary -position end sim:/W2C5_2025112297_exp3_test/codeout(1)
add wave -radix binary -position end sim:/W2C5_2025112297_exp3_test/codeout(0)

# 窗口建好之后再设置：名称列加宽、显示完整层次路径
configure wave -namecolwidth 420
configure wave -signalnamewidth 1
configure wave -timelineunits ns

run -all
wave zoom full
