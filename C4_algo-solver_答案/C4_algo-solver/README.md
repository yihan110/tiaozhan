# algo-solver —— 算法题解生成器（C4 技能分享与传播）

> 一句话输入输出：**把一道算法题（题面 + 约束）丢进来 → 输出可直接提交的 `solution.py/.cpp` + 一套能自己判对错的 `tests/` + 一份 `verdict_report.txt`。**
> 不依赖 OJ 账号、不依赖 g++、不依赖特定机器，拿到就能跑。

---

## 一、它解决什么问题

大多数人在刷题时卡在两个环节：**写完不知道对不对**，**交上去才知道错了但不知道为什么**。
algo-solver 把这两个环节搬到本地：题目进来，代码 + 测试 + 判定报告一起出去，`PASS/FAIL` 当场可见。

四条件对应关系：

| 要求 | 本技能的落地方式 |
|------|------------------|
| 可复用 | Claude/兼容 Agent 的 Skill 包（`SKILL.md` + 固定 5 步工作流），换一道题照跑 |
| 可执行 | `scripts/judge.py` 真实编译/运行/比对，不是描述性文档 |
| 可验证 | 三组测试 + 负向用例，正确解全过、错误解必被抓（见第五节真实输出） |
| IO 明确 | 输入：题目文本 + 约束；输出：代码 + 测试目录 + 判定报告 |

---

## 二、目录结构（真实文件）

```
C4_algo-solver/
├── README.md                       ← 本文件
├── algo-solver/                    ← 技能本体（可直接放进 Agent 的 skills 目录）
│   ├── SKILL.md                    主指令：5 步工作流 + 边界情况 + 示例
│   ├── scripts/judge.py            判定器：编译/运行/逐行比对/超时控制
│   ├── references/algo-templates.md        常见算法模板
│   ├── references/complexity-cheatsheet.md 复杂度与数据规模对照
│   └── assets/sample-problem.md    示例题目（两数之和）
├── 阮依涵_C4_algo-solver.skill     打包好的技能（tar.gz，解压即用）
├── 阮依涵_C4_skill说明.md          技能说明：触发方式/边界/不做的事
├── 阮依涵_C4_教学说明.md           教学说明：怎么带别人 30 分钟上手
├── 阮依涵_C4_AI日志.md             AI 协作日志与 5 轮迭代复盘
├── 阮依涵_C4_demo.png              Demo 截图（真实运行输出渲染）
├── demo_workspace/                 正例 + 反例同一题：solution.py 4/4 PASS、buggy.py 3/4
├── demo_pat1009/                   真实真题：PAT 乙级 1009「说反话」，3/3 PASS
└── demo_range_sum/                 真实真题风格：n,m≤10^5 前缀和解法，3/3 PASS
```

---

## 三、怎么用（两条路，任选）

### A. 作为 Agent 技能使用
1. 解压 `阮依涵_C4_algo-solver.skill`；
2. 把 `algo-solver/` 放进你的 skills 目录；
3. 直接把题目贴给它，说「按 algo-solver 解这道题」。

### B. 只想用判定器（不需要 Agent）
```bash
# Python 题解
python algo-solver/scripts/judge.py solution.py --tests ./tests
# C++ 题解
python algo-solver/scripts/judge.py solution.cpp --tests ./tests
```
`tests/` 里放 `1.in` / `1.out`、`2.in` / `2.out`……按编号配对，输出逐行比对，超时默认 2.0 秒（`--tl` 可调）。

---

## 四、判定器输出长什么样

真实运行（本机 Python 3.12.13，`judge.py` 8453 字节）：

```
Running 4 test case(s) with time limit 2.0s ...

  Test 1: PASS
  Test 2: PASS
  Test 3: PASS
  Test 4: PASS

Summary: 4/4 PASS
All tests passed. The solution is ready to submit.
```

故意写错的解，同一条命令直接把它抓出来：

```
Running 4 test case(s) with time limit 2.0s ...

  Test 1: PASS
  Test 2: PASS
  Test 3: PASS
  Test 4: FAIL (output mismatch)
       line 1: got '<missing>'  expected '1 4'

Summary: 3/4 PASS
Failed: #4(wrong answer)
```

> 关键点：`buggy.py` 是个「只检查相邻两数」的错解，在只有 3 组用例时会 3/3 全过——是第 4 组「答案不相邻」的用例把它打出来的。**验证的强度取决于用例设计，不取决于工具有多花哨。**

---

## 五、真实题目验证

| 演示 | 题目来源 | 结果 |
|------|----------|------|
| `demo_workspace/` | 同题正解 vs 错解 | 4/4 PASS ／ 3/4（第 4 组抓错） |
| `demo_pat1009/` | PAT 乙级 1009「说反话」（浙大 PTA，题面与样例可查证） | 3/3 PASS |
| `demo_range_sum/` | 区间和查询，`n,m ≤ 10^5`，用前缀和 `O(n+m)` 取代暴力 `O(n·m)` | 3/3 PASS |

---

## 六、边界：它不做什么

- **不保证数学上正确**：它只保证「按你给的用例判定通过」，用例覆盖不到的错误它抓不出来（第 4 节那个 bug 就是这么被发现的，也正因如此才加了用例）。
- **不做交互题 / 特殊 judge**：只支持「标准输入 → 标准输出」的黑盒比对。
- **不联网、不提交**：不碰任何 OJ 账号，交不交由你自己决定。
- **不生成隐藏测试数据**：用例由使用者提供，质量和覆盖由使用者负责。

---

## 七、更新记录

- **v1.1（2026-10-10）**：新增真实真题验证（PAT 1009、区间和前缀和），补两个 demo 与复现记录。
- **v1.0**：首版技能包 + 判定器 + 5 轮迭代（9009 占位符、坏用例、负向用例不足）。

## 八、反馈

用着别扭的地方（报错看不懂、想支持 Java/Go、想要 HTML 报告）都可以直接说，v2 按反馈排优先级。
