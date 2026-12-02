# C4C 图形参数与复现说明（回应评审「图形参数严谨性」）

> 学号 2025140020206 ｜ 2026-12-02 ｜ 环境 Python 3.12.13 / sympy 1.14.0 / matplotlib(Agg) / Microsoft YaHei
> 配套脚本：`homework-solver/scripts/make_figures.py`（仓库内唯一出图入口）

## 一、先把话说明白：这五张图是什么，不是什么

test1 与 test2 的原题是**符号题**（ε-δ 表述、极限定义、内接正 n 边形面积趋于 π）。它们没有唯一的数值答案，答案形态是符号推导与文字结论。因此：

- 这五张图是**几何关系的可视化示意**，用来让阅卷人一眼确认「开区间 / 去心邻域 / 极限存在但 f(a)≠L」这几种情形被正确理解；
- 图中出现的 `a=2, δ=0.6, L=1` 是**为了画得出来而选的示例参数**，不是对原题某个数值特例的求解结果；
- 正确答案仍然以 `3_solutions.json` 里的符号推导为准。图上任何数字都不能被当作答案引用。

把这条写在最前面，是因为「图为示意 + 参数为示例」如果不声明，图就会被误读成「编了一个数值硬凑答案」。这也是上一版被质疑的地方。

## 二、参数在哪里：唯一真相源

所有参数集中在 `make_figures.py` 顶部的 `PARAMS` 字典，绘图函数里不再出现任何魔数：

| 参数 | 取值 | 作用 | 为什么是这个值 |
|---|---|---|---|
| `a` | 2.0 | 邻域中心 | 远离坐标轴原点，刻度标注不拥挤 |
| `delta` | 0.6 | ε-δ 中的 δ | 与 span=1.5 配合后，(a-δ,a+δ) 占画面 40%，两侧留白可见 |
| `L` | 1.0 | 极限值 | 与曲线在 a 处的取值对齐，便于比较 f(a) |
| `span` | 1.5 | 曲线左右各画多宽 | 覆盖 (a-δ,a+δ) 且留出边界外区域，能看出「邻域内外」 |
| `step` | 0.005 | 采样步长 | 曲线跨度 3.0 / 0.005 = 601 点，视觉上无折线感 |
| `dpi` | 160 | 输出分辨率 | 1280×约 350 / 832×640 像素，正文宽度内清晰 |
| `figsize_1d` | (7.0, 1.9) | 数轴型图尺寸(英寸) | 细长条，适合画区间 |
| `figsize_lim` | (5.2, 4.0) | 函数图尺寸(英寸) | 近似 4:3，函数曲线比例不失真 |
| `font` | Microsoft YaHei（兜底 SimHei/SimSun） | 中文字体 | 避免中文变方框 |

**确定性说明**：曲线点由 `xs = a - span + i*step`（i=0..600）等距生成，绘图全程**不使用随机数**，所以不需要 seed——同一份代码在任何机器上重跑，输出像素级一致（字体已装的前提下）。这不是「设了固定 seed」，而是「根本没有随机源」，比固定 seed 更强。

## 三、每张图的参数与它要表达的几何事实

| 题号 | 输出文件 | 关键绘图参数 | 表达的几何事实 | 对应原题结论 |
|---|---|---|---|---|
| test1 P2(a) | `fig_test1_P2a_within_delta.png` | a=2, δ=0.6；实心段 [a-δ,a+δ]；两端标 a-δ / a / a+δ | 满足 \|x-a\|<δ 的 x 构成**开区间**，两端不含 | P2(a)：\|x-a\|<δ ⇔ x∈(a-δ, a+δ) |
| test1 P3(a) | `fig_test1_P3a_punctured.png` | 同上，但在 a 处画**空心点**，实心段在 a±0.06 处断开 | 满足 0<\|x-a\|<δ 的 x 构成**去心开区间**，a 被挖掉 | P3(a)：去心邻域是开区间去掉中心 |
| test2 Q1(b) | `fig_test2_Q1b_limit_eq_value.png` | 601 点曲线；实心点 (a,L)；虚线 y=L；点线 x=a | 极限存在且 f(a)=L，曲线连续穿过 (a,L) | Q1(b)：极限与函数值一致 |
| test2 Q1(c) | `fig_test2_Q1c_limit_ne_value.png` | 同上，额外加实心点 (a, L+0.75)，(a,L) 画空心 | 极限为 L 但 f(a)≠L，a 处跳到另一点 | Q1(c)：极限存在≠函数值相等 |
| test2 Q1(d) | `fig_test2_Q1d_value_undefined.png` | 仅 (a,L) 空心点，无实心点 | 极限为 L 但 f(a) 不存在 | Q1(d)：极限存在与有定义无关 |

## 四、真实运行输出（未编辑）

```
> cd C4C_答案/homework-solver
> python scripts/make_figures.py
font: Microsoft YaHei
params: {'a': 2.0, 'delta': 0.6, 'L': 1.0, 'span': 1.5, 'step': 0.005, 'dpi': 160, 'figsize_1d': (7.0, 1.9), 'figsize_lim': (5.2, 4.0)}
samples per curve: 601
outdir: ...\C4C_答案\figures
OK fig_test1_P2a_within_delta.png               20162 bytes  sha256:b0381193d554
OK fig_test1_P3a_punctured.png                  21864 bytes  sha256:6f277311a2b3
OK fig_test2_Q1b_limit_eq_value.png             28176 bytes  sha256:413477ad8a2d
OK fig_test2_Q1c_limit_ne_value.png             29489 bytes  sha256:187adbb3e14d
OK fig_test2_Q1d_value_undefined.png            28895 bytes  sha256:b3dc5b4a4686
COUNT 5
exit=0
```

sha256 只取前 12 位用于快速比对；若有人替换了图，这个值会变。脚本每次运行都会重新打印，所以「图是不是本次代码生成的」是可验证的，不靠声明。

## 五、一次跑全（三条命令，全部可复现）

```bash
cd homework-solver
python scripts/make_figures.py
python scripts/verify_answers.py test_cases/test1_output_v3/3_solutions.json --strict
python scripts/verify_answers.py test_cases/test2_output_v3/3_solutions.json --strict
```

实测：出图 `COUNT 5` + `exit=0`；两条严格断言均 `ASSERTION PASSED: 0 占位符 / 0 空答，覆盖率 100%` + `exit=0`。

## 六、这一条我认下的不足

示例参数 `a=2, δ=0.6, L=1` 是**为了方便看图**选的，不是从题目里推出来的。如果阅卷标准要求「图必须对应原题的具体数值」，那这五张图不满足——但原题没有具体数值，硬套一组数只会制造假的精确性。所以这里的处理是：把示意性和参数来源写在图标题、文档和脚本注释三处，宁可承认「这是示意」，也不把示例参数伪装成答案。
