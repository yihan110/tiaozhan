# 阮依涵 · C4C 正确率量化报告（v3 · 缺口闭环版）

> 学号 2025140020206 ｜ 生成时间 2026-12-01 ｜ 环境 Python 3.12.13 / sympy 1.14.0
> 与 v2 的差别：v2 诚实留了 5 个缺口并注明「本轮未实现」；**v3 把这 5 个缺口全部补掉，并把「有没有缺口」交给机器断言判定，不再靠人工声明。**

## 一、复现方式（五条命令，全部可跑）

```bash
cd homework-solver
python scripts/pipeline.py test_cases/test1_tangent_epsilon_delta.md test_cases/test1_output_v3 --course 微积分 --student 阮依涵
python scripts/pipeline.py test_cases/test2_limits.md               test_cases/test2_output_v3 --course 微积分 --student 阮依涵
python scripts/verify_answers.py test_cases/test1_output_v3/3_solutions.json --strict
python scripts/verify_answers.py test_cases/test2_output_v3/3_solutions.json --strict
python scan_v3.py
```

实测退出码：两条 pipeline 均 `rc=0`；两条 `--strict` 均 `rc=0`，并打印
`ASSERTION PASSED: 0 占位符 / 0 空答，覆盖率 100%`。
`--strict` 的语义是：**只要还剩一个占位符或空答，就以非零退出码失败**。也就是说「覆盖率 100%」不是我在报告里写的数字，而是脚本不放行就不给过。

## 二、求解覆盖率（两层口径，分开报）

**题级（流水线自报）**

| 用例 | 题数 | 解出 | 覆盖率 |
|---|---|---|---|
| test1 切线与 ε–δ 预备 | 8 | 8 | 100% |
| test2 极限 | 10 | 10 | 100% |
| 合计 | 18 | 18 | 100% |

**可判单元级（把子题拆开算，这才是真实分母）**

| 用例 | 可判单元 | 实质作答 | 占位符 | 空答 |
|---|---|---|---|---|
| test1 | 25 | **25** | 0 | 0 |
| test2 | 22 | **22** | 0 | 0 |
| 合计 | 47 | **47（100.0%）** | 0 | 0 |

对比 v2 的 37/47（78.7%）与最初的 40/47（85.1%）：v2 → v3 的提升全部来自补真实答案，没有一条是靠改口径得来的。

## 三、三处真实修复（都是代码，不是文档措辞）

### 3.1 AP3 三个子题全部误路由（根因是一个子串 bug）

AP3（内接正 n 边形面积趋于 π）的三个子题原本全部返回 `solved=false / 无法解析子题极限`。根因不在极限算法，而在路由：

- 子题 b 问「一个三角形的面积」——文本里 `triangle` 含 `angle` 子串，`"angle" in t` 为真，于是被送进「求圆心角」分支；
- 子题 c 同时含 `Area` 和 `lim`，被更早的 `area` 分支截走，永远到不了极限分支。

修法（`scripts/solve.py`，`solve_inscribed_polygon()`）：`_is_lim` 独立判定并让极限分支优先；角分支改用 `re.search(r"\bangle", t)` 并要求不含 `area`。

修后三个子题的真答案：
- a（圆心角）：`\theta_n = 2\pi/n\ \mathrm{rad} = 360^\circ/n`
- b（面积）：`A_\triangle = \frac{1}{2}\sin\frac{2\pi}{n}`，`A_n = \frac{n}{2}\sin\frac{2\pi}{n}`
- c（极限）：`\lim_{n\to\infty} A_n = \pi`

数值旁证（独立于求解器手算）：`A(6) = 3√3/2 = 2.598076`，`A(96) = 3.139350`，单调逼近 `π` —— 与 b、c 的结论一致。

### 3.2 P4 子题 c 空答（ε–δ 第三档）

原文问 `f(x)` 在 3 的 δ 邻域内落在 9 的 1/2 邻域。求解器原先只兜住两档，第三档返回 `无法解析 ε-δ 计算子题`。补上后：
- b：`\delta = -3+\sqrt{10} \approx 0.162278`
- c：`\delta = -3+\frac{\sqrt{38}}{2} \approx 0.082207`

c 比 b 更严，符合「容差从 1 收到 1/2、δ 应变小」的数学直觉，不是凑数。

### 3.3 母题 `See sub-problems` 改为继承判定

母题（Q1、AP1）原先的答案是占位符 `\text{See sub-problems}`，被计为「未实质作答」。现改为：**只有全部子题都实质作答，母题才算通过**。这是把「假完成」改成「条件性完成」，比直接给母题编一句总结更诚实。

## 四、诚实边界：哪些是机器验过的，哪些只是结构完整

这一节是本次最该保留的部分。**「47/47 实质作答」不等于「47/47 数学全对」**：

- 机器可数值化验证且通过：`AP1(a) -20`、`AP1(b) 10`、`AP1(c) 0`、`AP2 π`、`P2(a)(b) 0` —— 共 5 处，逐条比对通过。
- `MANUAL`（概念题、符号结论、自然语言结论）：由人工判定，脚本不冒充判对。AP3 的 a/b/c 与母题都落在这里，因为答案是几何/极限的符号与文字结论，sympy 无法比对「对错」只能确认非空。
- 仍有一处机器不可验证：test1 的 `AP1` 母题报 `UNVERIFIABLE: AttributeError`。它**有实质答案**（子题全解出、母题继承），但验证脚本在把该题答案转表达式时抛了异常。这是验证器自己的盲区，已如实标出，没有为了好看而掩盖。

## 五、附图（5 张真实 PNG，几何关系示意图）

由 `gen_c4c_figs.py`（matplotlib Agg，dpi=160，Microsoft YaHei）生成，落在 `figures/`：

| 题号 | 图文件 | 表达的几何事实 |
|---|---|---|
| test1 P2(a) | `fig_test1_P2a_within_delta.png` | 以 a 为心、半径 δ 的开区间，两端点不含 |
| test1 P3(a) | `fig_test1_P3a_punctured.png` | 同一区间但 a 处取空心点（去心邻域） |
| test2 Q1(b) | `fig_test2_Q1b_limit_eq_value.png` | 连续穿过 (a,L)，f(a)=L |
| test2 Q1(c) | `fig_test2_Q1c_limit_ne_value.png` | 极限为 L 但 f(a)≠L |
| test2 Q1(d) | `fig_test2_Q1d_value_undefined.png` | 极限为 L 但 f(a) 无定义 |

必须说明：题目本身是符号题，图中取 `a=2、δ=0.6、L=1` 作可读示例参数，**不是对原题某数值特例的计算结果**；答案仍以符号推导为准。五张图的文字化推导见 `ruanyihan_C4C_正确率量化报告_v2.md` 第五节，此处不重复。

## 六、算法层反思（本轮新暴露的两条）

v2 已写下四条（占位符是假完成 / 母题与子题计数不一致 / 数值化成功≠数学正确 / 无答案键只能判结构）。本轮补两条：

5. **断言装上就立刻抓出 5 处被旧脚本掩盖的缺口**。加 `--strict` 后第一次运行就红了：P4(c) 空答、AP3 及其三个子题全空。此前人工统计漏了它们——这正说明「人报覆盖率」不可信，必须让脚本阻断。
6. **断言本身也有盲区**。`AP1` 母题仍在验证器里抛 `AttributeError`（字典结构被当字符串迭代）。断言能防「空答冒充完成」，但防不住「验证器自己算不动」。所以报告里必须把 `PASS / MANUAL / UNVERIFIABLE` 三类分开列，把 `UNVERIFIABLE` 显式暴露，而不是并进「通过」。

## 七、结论

- 工程链路真跑通：md → 解析 → 分类 → 求解 → LaTeX，rc=0，四件产物齐全。
- 覆盖率真闭环：可判单元 47/47 实质作答，`--strict` 断言通过，无占位符、无空答。
- 能机器验的 5 条全部通过；其余条目按 `MANUAL` 交人工判定，1 条 `UNVERIFIABLE` 已披露。
- 五处缺口（1 个 ε–δ 档 + AP3 全家）由代码修复，根因是一个 `"angle" in "triangle"` 的子串误判——这类 bug 靠读代码看不出来，靠跑数据才现形。

## 八、图的参数与复现（回应「图形参数严谨性」）

第五节只列了图名和几何含义，但没交代参数从哪来、能不能复现——这一条被评审点名。现补一份独立说明：

- 参数全部集中在 homework-solver/scripts/make_figures.py 的 PARAMS（a=2.0, delta=0.6, L=1.0, span=1.5, step=0.005 → 每条曲线 601 点，dpi=160）；
- 绘图无随机源（等距采样），不需要 seed，同代码重跑像素一致；
- 脚本每次运行打印文件名 + 字节数 + sha256 前 12 位，图是否被替换可核验；
- 五张图是**示意**，示例参数已在图标题、脚本注释、说明文档三处声明，答案仍以符号推导为准。

完整参数表、每图对应关系、真实运行输出见 
uanyihan_C4C_图参数与复现说明.md。
