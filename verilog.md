# **module：模块定义**

1.默认输入输出是wire，可以不写wire

2.如果是reg，必须进行声明

```Verilog
module test(
  input (wire) A,
  input (wire) B,
  output (wire) Y
);

…………
endmodule
```

另一种老式写法

```Verilog
module test(A, B, Y);

input A, B;
output Y;
```

注意两种写法，module声明的括号后面都有  **;**

第一种写法 最后一个端口声明后面没有符号，直接是右括号，前面所有端口声明，一行一个。一行一个逗号

第二种写法，一行一个。当属性一致可以多个一行进行合并，一行一个分号

![1796982468819](image/verilog/1796982468819.png)

# wire和reg

wire：连线 配合assign使用

reg：表示在过程块中赋值的变量（模块内部变量/输出端口）

![1796982567430](image/verilog/1796982567430.png)

![1796983093865](image/verilog/1796983093865.png)

数字常量:

```Verilog
位宽'进制数值
```

```Verilog
1'b0       // 1位二进制0
1'b1       // 1位二进制1
4'b1010    // 4位二进制1010
4'd10      // 4位十进制10
8'hA5      // 8位十六进制A5
```

b:二进制

d:十进制

h:十六进制

# assign

### 位运算符

|      运算符      | 名称     | 运算规则                           | 示例                             |
| :--------------: | :------- | :--------------------------------- | :------------------------------- |
|      `~`      | 按位取反 | 对每一位进行计算                   | `~4'b1011 = 4'b0100`           |
|      `&`      | 按位与   | 对两个量的每一位进行与运算         | `4'b1011 & 4'b1100 = 4'b1000`  |
|      `\|`      | 按位或   | 对两个量的每一位进行或运算         | `4'b1011 \| 4'b1100 = 4'b1111`  |
|      `^`      | 按位异或 | 比照两个量的每一位，不同时结果为 1 | `4'b1011 ^ 4'b1100 = 4'b0111`  |
| `~^` 或 `^~` | 按位同或 | 比照两个量的每一位，相同时结果为 1 | `4'b1011 ~^ 4'b1100 = 4'b1000` |

---

### 逻辑运算符（一个量视为一个整体，向量非0则整体视为逻辑1；向量全0，才视为逻辑0）

| 运算符 | 名称   | 运算规则                        | 示例                                 |
| :----: | :----- | :------------------------------ | :----------------------------------- |
| `!` | 逻辑非 | 操作数为 0 时结果为 1，否则为 0 | `!4'b0000 = 1'b1`；`!3 = 1'b0`   |
| `&&` | 逻辑与 | 两个操作数均非零时结果为 1      | `3 && 0 = 1'b0`；`2 && 5 = 1'b1` |
| `\|\|` | 逻辑或 | 至少一个操作数非零时结果为 1    | `3 \|\| 0 = 1'b1`；`0 \|\| 0 = 1'b0` |

a=4'b1010 a不为0 所以视为逻辑1
b=4'b0000 b为0

a&&b=1&&b=1'b0
!a即1'b0

---

### 缩减运算符（单目运算符，和位运算符相同，但这里只跟一个操作数

|      运算符      | 名称     | 运算规则                                   | 示例（`x = 4'b1011`） |
| :--------------: | :------- | :----------------------------------------- | :---------------------- |
|      `&`      | 缩减与   | 向量所有位都为 1 时结果为 1                | `&x = 1'b0`           |
|      `\|`      | 缩减或   | 向量至少一位为 1 时结果为 1                | `\|x = 1'b1`           |
|      `^`      | 缩减异或 | 向量中 1 的个数为奇数时结果为 1            | `^x = 1'b1`           |
|      `~&`      | 缩减与非 | 缩减与结果取反                             | `~&x = 1'b1`          |
|      `~\|`      | 缩减或非 | 缩减或结果取反                             | `~\|x = 1'b0`          |
| `~^` 或 `^~` | 缩减同或 | 缩减异或结果取反；1 的个数为偶数时结果为 1 | `~^x = 1'b0`          |

## 条件运算符

是一个整体，运算完返回某个值

```Verilog
条件 ? 条件成立时的值 : 条件不成立时的值
```

assign Y = (SEL == 1'b1) ? B : A;

# always

## 1. 组合逻辑：`always @(*)`

```Verilog
module mux(
    input wire A,
    input wire B,
    input wire SEL,
    output reg Y
);

always @(*) begin
    if (SEL == 1'b1)
        Y = B;
    else
        Y = A;
end
```

always定义一个过程块
begin end如果语句只有一条可以不用（还是用吧，这样不用动脑子
if else 条件判断，条件必须带上括号（）
case 当一个输入有多种可能情况时，常用 case。

```Verilog
always @(*) begin
    case (A)
        2'b00: Y = 1'b0;
        2'b01: Y = 1'b1;
        2'b10: Y = 1'b0;
        2'b11: Y = 1'b1;
        default: Y = 1'b0;
    endcase
end
```

`case`开始，`endcase`结束，每个分支用冒号`;`
default处理其他情况
组合逻辑一定保证所有分支都有赋值，避免意外产生锁存器

## 2. 时序逻辑：`always @(posedge clk)`

举例子：

```Verilog
module dff(
    input wire clk,
    input wire D,
    output reg Q
);

always @(posedge clk) begin
    Q <= D;
end

endmodule
```

always @(posedge clk) 表示时钟上升沿到来时，执行一次

`=`阻塞赋值，适用于组合逻辑
`<=`非阻塞赋值，适用于时序逻辑

# 题目

## 题 1　2 选 1 数据选择器的三种写法（15 分钟）

功能：SEL=0 时 L=A，SEL=1 时 L=B。
端口：input A, B, SEL；output L。

要求：

1. 写三个独立文件，分别用数据流（assign 与三目运算符）、行为（always 与 if/else）、门级（not/and/or 原语）实现，模块名分别为 W2C5_学号_exp2_q1_df、_bh、_ga。
2. 门级版不许出现 assign 与 ?:。

这是我的三段代码：

module W2C5_q1_df(A,B,SEL,L);
input A;
input B;
input SEL;
output L;

assign L=SEL?B:A;
endmodule

module _ga(A,B,SEL,L);
input A;
input B;
input SEL;
output L;

not U1(Q1,SEL);
and U2(Q2,SEL,B);
and U3(Q3,A,Q1);
or U5(L,Q3,Q2);
endmodule

module _bh(A,B,SEL,L);
input A;
input B;
input SEL;
output reg L;

always @(*)begin
if (SEL==0) L=A;
else L=B;
end

endmodule

一开始的错误：

1. module（）后面没有加上;
2. 端口声明没有;
3. 门级定义中间变量需要声明！！！

```Verilog



module _ga(A,B,SEL,L);
input A;
input B;
input SEL;
output L;

wire Q1,Q2,Q3;

not U1(Q1,SEL);
and U2(Q2,SEL,B);
and U3(Q3,A,Q1);
or U5(L,Q3,Q2);

endmodule
```

文件工程名应该和顶层模块名一致
顶层的module名字要和文件名称一致



这个时候呢，我就有个问题：这三个实现的功能一样，都可以作为顶层模块，而且呢，互相不调用，这可以吗？

可以的，顶层模块不一定必须要调用其他模块啊

而且他们三个任何一个设置为顶层，都实现了功能


如何编译呢？

切换 Top-Level Entity

![1796988881169](image/verilog/1796988881169.png)

![1796988916095](image/verilog/1796988916095.png)

记得点apply再点ok

## 题 2　4选1数据选择器

功能：S[1:0]=00 时 Y=A，01 时 Y=B，10 时 Y=C，11 时 Y=D。
端口：input A, B, C, D；input [1:0] S；output Y。

要求：

1. 写两版：数据流版用嵌套三目运算符；行为版用 case 语句。
2. 两版各截一张 RTL 图，比较结构层次。
3. 行为版必须写 default 分支，并在报告里说明不写会怎样

```Verilog
module test2(A,B,C,D,S,Y);
input A,B,C,D;
input[1:0]S;
output Y;

assign Y= (S==2'00)A:((S==2'01)B:(S==2'10)C:(S==2'11):D);

endmodule
```

错误：三目运算符错误，位宽没有b
嵌套就是在不成立的结果位置继续判断

```Verilog
module test2(A,B,C,D,S,Y);

input A,B,C,D;
input [1:0] S;
output Y;

assign Y = (S == 2'b00) ? A :
           (S == 2'b01) ? B :
           (S == 2'b10) ? C : D;

endmodule
```

```Verilog
module _bh(A,B,C,D,S,Y);
input A,B,C,D;
input [1:0]S;
output reg Y;

always @(*)begin
case(S)begin(case不能有begin 只有endcase)
2'b00:Y=A;
2'b01:Y=B;
2'b10:Y=C;
2'b11:Y=D;//要养成写default的好习惯
endcase
end
endmodule
```

## 题 3　1 位全加器的三种描述与资源对比

功能：s 为和，co 为进位，满足 a + b + ci。
端口：input a, b, ci；output s, co。
要求：

1. 数据流版：一行 assign {co, s} = a + b + ci;。
2. 行为版：用 case ({a,b,ci}) 把 8 种输入全部列出。

```
module test3(a,b,ci,s,co);
input a,b,ci;
output s,co;

assign{co,s}=a+b+ci;
endmodule

module test3_1(a,b,ci,s,co);
input a,b,ci;
output reg s,co;

always@(*)begin
case({a,b,ci})
3'b000:{co,s}=2'b00;
3'b001:{co,s}=2'b01;
3'b010:{co,s}=2'b01;
3'b011:{co,s}=2'b10;
3'b100:{co,s}=2'b01;
3'b101:{co,s}=2'b10;
3'b110:{co,s}=2'b10;
3'b111:{co,s}=2'b11;
default:{co,s}=2'b00;
endcase
end
endmodule
```


## 题4　三态缓冲器与高阻态
功能：en=1 时 d_out 输出 d_in，en=0 时 d_out 为高阻。
端口：input d_in, en；output d_out。
要求：
1. 用 tri 声明输出，用 bufif1 原语实现
   tri属于net型，wire也属于net型，用于强调三态线，有出现高阻态的可能
2. 另写一版用条件运算符实现三态（assign 与 1'bz）
```Verilog
module test4(d_in,en,d_out);
input tri d_in,en;
output d_out;

bufif1(d_out,d_in,en);
endmodule
```
```Verilog
module test4_1(d_in,en,d_out);
input d_in,en;
output tri d_out;


assign d_out=en?d_in:z;
endmodule
```

## 题目5　七进制计数器
功能：clk 上升沿且 en=1 时计数值加 1，在 0～6 之间循环；en=0 时计数值保持不变。
端口：input clk, en；output reg [2:0] Q。模块名 W2C5_学号_exp3_cnt。
要求：en 的判断写在 always 块内部。

错误：
1. Q==6时要归0。如果不写归零，则是模八计数器
2. 赋值要用阻塞赋值
3. 缺少归零判断
4. 空else可以省略，也可以写个空else，建议加上注释
5. 空else后面不能什么都没有然后下面是个end
6. 位宽写法 Q+1'b1 Q+1
   
 ```Verilog
module W2C5_学号_exp3_cnt(clk, en, Q);
    input      clk, en;
    output reg [2:0] Q;

    always @(posedge clk) begin
        if (en == 1'b1) begin
            if (Q == 3'd6)
                Q <= 3'd0;        // 到 6 后下一拍回 0
            else
                Q <= Q + 1'b1;    // 否则加 1
        end
        // 这里直接不写else  
        //en == 0 时不赋值，Q 自动保持原值
        //或者写：else ;
    
    end
endmodule

```

遇到不确定是不是多条，直接加begin end当成c语言里的大括号用
case比较特殊，case的大框架是
```Verilog
case ()

endcase
```
如果里面有小语句是多条，也要begin end
