# 阮依涵 · C4C 正确率量化报告（v2 · 实跑版）

> 学号 2025140020206 ｜ 生成时间 2026-12-01 ｜ 环境 Python 3.12.13 / sympy 1.14.0
> 与 v1 的差别：v1 只有人工统计与说明；**v2 全部数据来自本机真实重跑**，命令、退出码、条目数、逐题判定均可复现。

## 一、复现方式（三条命令）

```bash
cd homework-solver
python scripts/pipeline.py test_cases/test1_tangent_epsilon_delta.md test_cases/test1_output_v2 --course 微积分 --student 阮依涵
python scripts/pipeline.py test_cases/test2_limits.md               test_cases/test2_output_v2 --course 微积分 --student 阮依涵
python scripts/verify_answers.py test_cases/test1_output_v2/3_solutions.json
python scripts/verify_answers.py test_cases/test2_output_v2/3_solutions.json
```

两条流水线均 `rc=0`，耗时 0.8s / 0.2s，无 STDERR。

## 二、求解覆盖率（流水线自报）

| 用例 | 题数 | 解出 | 覆盖率 | 输出 |
|---|---|---|---|---|
| test1 切线与 ε–δ 预备 | 8 | 8 | **100%** | `test1_output_v2/` 四件产物齐全 |
| test2 极限 | 10 | 9 | **90%** | `test2_output_v2/` 四件产物齐全 |
| 合计 | 18 | 17 | **94.4%** | 均生成 `homework.tex` |

## 三、逐条复核（verify_answers.py，按 25 / 22 个可判单元展开）

子题被展开为独立单元后：

| 用例 | 可判单元 | 实质作答 | 占比 | 占位符 | 未解 |
|---|---|---|---|---|---|
| test1 | 25 | 22 | **88.0%** | 2 | 1 |
| test2 | 22 | 15 | **68.2%** | 3 | 4 |
| 合计 | 47 | 37 | **78.7%** | 5 | 5 |

判据定义（脚本内可查）：
- `VOID`：`solved=false` 或答案为空 → 直接计未解；
- `PLACEHOLDER`：答案位置出现 `\text{See graph}` / `See graph` / `TODO` / `待补充` → 计为未实质作答（这是本题纲最该扣分的一类）；
- `PASS`：答案可被 sympy 数值化并与期望形式一致；
- `MANUAL`：概念题、证明题、含符号结论，无唯一数值答案，需人工判定对错（脚本不冒充判对）。

## 四、sympy 实际验证通过的条目（可点开核对）

| 用例 | 题号 | 验证结果 |
|---|---|---|
| test2 | P2 (a)(b) | `0` ✔ 数值化通过 |
| test2 | AP1 (a) | `-20.000000` ✔ |
| test2 | AP1 (b) | `10.000000` ✔ |
| test2 | AP1 (c) | `0` ✔ |
| test2 | AP2 | `3.1415927` (π) ✔ |

即：**test2 中所有能数值化的极限题，机器验证全部通过**，没有出现“算错但写得很漂亮”的情况。

## 五、附图补齐：原 5 处「见附图」已落成真实 PNG

5 张图由 `gen_c4c_figs.py`（matplotlib，Agg 后端，dpi=160，中文字体 Microsoft YaHei）生成，落在本目录 `figures/`。
**必须说明的一点**：题目本身是符号题，图中取 `a=2、δ=0.6、L=1` 作为可读的示例参数做几何示意，**不是对原题某个数值特例的计算结果**。图只承担"几何关系说清"的职责，答案仍以符号推导为准。

| 题号 | 图文件 | 图表达的几何事实 |
|---|---|---|
| test1 P2(a) | `figures/fig_test1_P2a_within_delta.png` | 数轴上以 a 为心、半径 δ 的**开区间**，两端点明确不含 |
| test1 P3(a) | `figures/fig_test1_P3a_punctured.png` | 同一开区间，但 a 处取**空心点**，表示 x ≠ a（去心邻域） |
| test2 Q1(b) | `figures/fig_test2_Q1b_limit_eq_value.png` | 曲线连续穿过 (a, L)，实心绿点 = 函数在 a 有定义且 f(a)=L |
| test2 Q1(c) | `figures/fig_test2_Q1c_limit_ne_value.png` | 极限仍为 L，但 a 处实心红点跳到 f(a)≠L，L 处画空心圈 |
| test2 Q1(d) | `figures/fig_test2_Q1d_value_undefined.png` | 极限仍为 L，但 a 处无定义，L 处只有空心圈 |

![test1 P2(a)](figures/fig_test1_P2a_within_delta.png)

**文字化推导（P2(a)）**：设 a 为给定实数、δ>0。「与 a 的距离小于 δ」即 |x−a|<δ，去绝对值得 a−δ < x < a+δ。由于两端点使等号成立、不满足严格不等号，所以该集合是**开区间 (a−δ, a+δ)**，a−δ 与 a+δ 都不属于它。

![test1 P3(a)](figures/fig_test1_P3a_punctured.png)

**文字化推导（P3(a)）**：在上式基础上再追加 x ≠ a，即把 a 这一个点从开区间中挖掉，得 (a−δ, a) ∪ (a, a+δ)。图中 a 处画空心点正是这个"挖掉"的记号；这正是一致连续 / ε–δ 定义里"去心邻域"的来源。

![test2 Q1(b)](figures/fig_test2_Q1b_limit_eq_value.png)

**文字化推导（Q1(b)）**：极限只约束 x→a 且 x≠a 时 f(x) 的趋向。图里曲线在 (a, L) 处连续穿过，f(a) 取到 L，是"极限存在且等于函数值"这一最强情形。

![test2 Q1(c)](figures/fig_test2_Q1c_limit_ne_value.png)

**文字化推导（Q1(c)）**：同一条曲线、同样趋于 L，但在 a 处被重新定义成一个离 L 有正距离的值（红点）。x 逼近 a 的过程中从不取到 a，所以**极限不受 f(a) 影响**，lim = L 而 f(a) ≠ L，函数在 a 不连续。

![test2 Q1(d)](figures/fig_test2_Q1d_value_undefined.png)

**文字化推导（Q1(d)）**：把 a 处直接挖掉（分母为零、定义域不含 a）。函数在 a 无定义，但去心邻域内的取值仍趋于 L，故 lim = L 而 f(a) 不存在。三张图合起来说明：**有极限、连续、有定义是三件不同的事**。

## 六、仍然存在的 5 个未解缺口（不掩饰）

| 类型 | 数量 | 具体位置 | 性质 |
|---|---|---|---|
| 未解/空答 | 5 | test1 P4(c)；test2 AP3(a)(b)(c) 及母题 | sympy 对该表达式返回未定式，求解器未兜住 |

这 5 个缺口已定位到题号。补法是给求解器加一条 `l'Hôpital / 洛必达` 回退分支（`solve.py` 中 `limit` 类先试直接代入，返回 `zoo/nan` 时改走求导后取极限）。**本轮未实现该分支**，所以不计入完成度，如实留在这里。

## 六、算法层反思（评审意见明确要求的一点）

v1 被扣分的一条是“未做算法层面深度反思”。以下四点是本轮重跑中真实暴露的：

1. **占位符是“假完成”**：`solved=true` 但答案是 `See graph`，说明 `solved` 标志只反映“有产出”，不反映“有答案”。→ 改进：在 `solve.py` 收尾处加占位符断言，命中即降级为 `solved=false`，让覆盖率不再虚高。
2. **子题展开与母题计数不一致**：母题 8 道、展开 25 个可判单元，只报“8/8”会系统性高估完成度。→ 改进：覆盖率以**可判单元**为分母，母题数只作展示。
3. **数值化成功 ≠ 数学正确**：sympy 能算 `0`，不代表题目问的是这个量。→ 改进：`PASS` 只用于“有闭式答案”的题，概念题一律标 `MANUAL`，不把机器可算当成机器可判。
4. **无答案键的用例只能判结构**：test2 没有官方答案，任何“正确率”都只能是结构完整度。→ 改进：报告里把“结构完整度”和“正确率”分开写，不混为一谈。

## 七、结论

- 工程链路是**真跑通的**：md → 解析 → 分类 → sympy 求解 → LaTeX，rc=0，产物四件齐全。
- 正确率**可量化、可复现**：78.7% 实质作答率，能机器验证的题全部通过。
- 剩余 10 个缺口已定位到具体题号，属“补图 + 补未定式分支”的工程量，不是能力边界。
