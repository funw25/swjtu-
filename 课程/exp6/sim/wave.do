# ============================================================================
# 实验 6 数码管动态扫描显示   ModelSim 波形设置（GUI 用）
# 用法：
#   1) 先把波形窗口改成浅底深线（只做一次，见文件末尾说明）
#   2) File > Change Directory 选到本 sim 目录
#   3) Transcript 输入：do wave.do
# 作用：编译 4 个源文件 + 测试文件，加载仿真，加入要截图观察的信号，跑完全程
# 说明：-label 把长路径换成短名字；-color black 把线条改成深色，配浅色背景
# ============================================================================
vlib work
vmap work work
vlog -work work ../W2C5_2025112297_exp6.v
vlog -work work ../W2C5_2025112297_exp6_1.v
vlog -work work ../W2C5_2025112297_exp6_2.v
vlog -work work ../W2C5_2025112297_exp6_3.v
vlog -work work ../W2C5_2025112297_exp6_test.v

vsim work.W2C5_2025112297_exp6_test
onerror {resume}

# ---- 波形窗口分组：截图时要能看到 clk、cnt、SEG、Y、a～g --------------------
add wave -divider {扫描时钟}
add wave -label clk -color black -position end sim:/W2C5_2025112297_exp6_test/clk

add wave -divider {扫描相位 cnt 与位选 SEG}
add wave -label cnt -color black -radix unsigned -position end sim:/W2C5_2025112297_exp6_test/uut/cnt
add wave -label SEG -color black -radix binary   -position end sim:/W2C5_2025112297_exp6_test/SEG

add wave -divider {数据选择器输出（中间信号，必须观察）}
add wave -label Y -color black -radix unsigned -position end sim:/W2C5_2025112297_exp6_test/uut/Y

add wave -divider {段选 a~g}
add wave -label a -color black -position end sim:/W2C5_2025112297_exp6_test/a
add wave -label b -color black -position end sim:/W2C5_2025112297_exp6_test/b
add wave -label c -color black -position end sim:/W2C5_2025112297_exp6_test/c
add wave -label d -color black -position end sim:/W2C5_2025112297_exp6_test/d
add wave -label e -color black -position end sim:/W2C5_2025112297_exp6_test/e
add wave -label f -color black -position end sim:/W2C5_2025112297_exp6_test/f
add wave -label g -color black -position end sim:/W2C5_2025112297_exp6_test/g

run -all

# ---- 时间轴定位（截图前在 Transcript 里分别执行一次）---------------------
# 注意：wave zoom range 的裸数字按数据集精度 ps 解释，1 ms = 1000000 ps
# 图 8（a）1 kHz 段 0～4.6 ms：   wave zoom range 0 4600000000
# 图 8（b）1 Hz 段 4.6 ms～4 s：  wave zoom range 4600000000 4004600000000
#
# ---- 加光标（量 1 ms 步进，左下角两个时间读数相减即间隔）------------------
#  wave cursor add -time 500000000  -name c1     ;# 0.5 ms 处的跳变
#  wave cursor add -time 1500000000 -name c2     ;# 1.5 ms 处的跳变，差 1 ms
#
# ---- 浅色背景（老师要求：背景浅色、线条深色）-----------------------------
# 菜单 Tools > Edit Preferences，左侧展开 By Windows > Wave Windows，
# 找到 waveBackground，把颜色改成 white，OK。线条颜色已由上面的 -color black 指定。
