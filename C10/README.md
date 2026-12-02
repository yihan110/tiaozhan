# 挑战 C10 — 阮依涵的第二大脑（提交包）

> Elite20 挑战 C10「Build Your Own Agent」提交包
> 学生：阮依涵 ｜ 郑州西亚斯学院数字技术产业学院 2025 级软件工程
> 内核：KSTAR 五层架构 + 四层记忆 + 7 个可迭代 Skill，全部为 Markdown 纯文本，拿到即可独立运行

## 〇、30 秒独立核验（三条命令）

评审不需要读完全部文档，跑这三条就能判断系统是不是真的自洽、真的能跑：

```bash
cd C10

# 1) 架构自洽性：五层完整性 / 技能契约 / 索引一致 / 记忆溯源 / 日志覆盖
python tools/arch_check.py
# 实测：检查项 31 项 | PASS 31 | WARN 0 | FAIL 0，退出码 0（FAIL 时退出码 1）

# 2) 技能编排：5 条真实任务的路由、流水线串联、转人工负例
python engine/orchestrator.py --demo
# 实测：覆盖矩阵 7/7，末尾写出 logs/orchestrator_run_2026-12-02.txt

# 3) 单任务路由（可换成任意一句话）
python engine/orchestrator.py --task "高数二重积分不会做，要画图，晚上写复盘"
# 实测：math-visual-tutor → aar-generator 两步流水线
```

三条命令只用 Python 标准库，不联网、不读私人配置，只往 `logs/` 追加运行记录。

## 一、怎么用这个包（30 秒上手）

1. 用 VSCode / Obsidian / 记事本打开本目录（不依赖任何特定 App）。
2. 先读 `AGENT.md` —— 它是整个系统的入口，写明身份、原则、KSTAR 主循环和 Skill 调用规则。
3. 做事时按 `AGENT.md` 的"调用规则"选一个 `skills/<名字>/SKILL.md`，与 `AGENT.md` 一起交给 AI。
4. 做完把结果写进 `logs/`，偏差记进该 Skill 的 `usage.md`；连续 3 次同类偏差就改 Skill 版本。

## 二、目录结构（本包根目录即系统根目录）

```
C10/
├── AGENT.md                  ← 主配置：身份 / 原则 / KSTAR 循环 / 调用规则
├── README.md                 ← 本文件
├── docs/
│   └── architecture.md       ← 五层架构详细设计
├── memory/
│   ├── L1_raw/               ← 3 篇原始笔记（未加工素材）
│   ├── L2_episodes/          ← 4 篇 KSTAR 结构化经验
│   ├── memory/L3_skills/README.md   ← Skill 索引（指向 skills/）
│   └── L4_identity/          ← identity.md（我是谁/原则）+ tools.md（工具清单）
├── skills/                   ← 7 个已上线 Skill，每个含 SKILL.md + usage.md
├── engine/                   ← 执行引擎：记忆检索 / 技能路由 / 编排 / 可选 LLM 后端
├── tools/arch_check.py       ← 31 项架构断言，FAIL 退出码 1
├── memory/TRACE_MATRIX.md    ← L1→L2→L3→日志 溯源矩阵
├── logs/                     ← 使用日志（含 ΔR）+ 引擎运行 + 真实 LLM 调用 + 自检报告
├── inbox/                    ← 未整理的原始输入
└── 提交材料（评审用，见第三节）
```

## 三、提交材料（面向评审）

| 文件 | 作用 |
|------|------|
| `阮依涵_C10_architecture.md` | 五层架构说明（与 `docs/architecture.md` 同内容） |
| `阮依涵_C10_AI日志.md` | 构建过程的多轮 AI 使用记录（10 轮对话，含失败与改向） |
| `阮依涵_C10_拿来说明.md` | 4 个参考系统的 adopted / removed / improved 三档取舍 |
| `阮依涵_C10_AAR.md` | 系统级复盘：对整个设计的诚实反思与后续改进 |
| `阮依涵_C10_usage_log.md` | 14 次使用记录 + ΔR 总表 |

## 四、系统结构总览

- **5 层架构**：Interface / Tool / Agent Loop / Skill / Memory
- **4 层记忆**：L1_raw（3 篇原始）／L2_episodes（4 篇结构化）／L3_skills（索引）／L4_identity（2 个文件）
- **7 个 Skill**：均含 `SKILL.md`（触发条件 + 步骤 + 输出格式）+ `usage.md`（使用次数 + 迭代记录）
- **14 条使用日志**：每条带 R̂（预期）/ R（实际）/ ΔR（偏差）与归因
- **3 次 Skill 真实迭代**：notice-hardener v1→v2、resume-expander v1→v1.1、weekly-planning v1→v1.1

## 五、7 个 Skill 与使用次数

| Skill | 用途 | 使用次数 | 迭代 |
|------|------|------|------|
| `notice-hardener` | 通知/寝室/检查类文案硬气润色 | 3 | v1 → v2 |
| `resume-expander` | 简历与实践材料的客观扩写 | 2 | v1 → v1.1 |
| `math-visual-tutor` | 高数/积分可视化辅导 | 2 | — |
| `debug-workflow` | 代码与配置排错 | 2 | — |
| `research-scanner` | 资料/竞品/三下乡调研扫描 | 2 | — |
| `weekly-planning` | 周计划与社团排期分解 | 2 | v1 → v1.1 |
| `aar-generator` | 周日晚复盘生成 | 3 | — |

## 六、两个完整 KSTAR 循环示范

- `logs/2026-10-08_四级出分.md` —— 从原始笔记到 L2 经验的完整链路
- `logs/2026-10-25_寝室通知.md` —— 含真实 ΔR 偏差与 Skill 修订触发

## 七、诚实边界

- `memory/L1_raw/` 中的原始笔记均为本人真实经历素材，未做美化。
- `skills/` 中所有 `usage.md` 的使用次数，均对应 `logs/` 中可查的具体条目，不做虚增。
- 已补一层轻量执行原型 `engine/`（见 `docs/执行引擎原型_2026-11-29.md`）：自动完成 K 阶段记忆检索、Skill 路由与上下文拼装，可选接兼容模型；记忆的自动归并沉淀仍按人工 + 周日复盘流程，是后续迭代项。

## 八、与初审意见的对应

| 初审意见 | 本次处理 | 可验证位置 |
|----------|----------|-----------|
| 仓库不可访问，产物无法独立核验 | 仓库公开；README 给出三条可复跑命令与期望输出 | 本文第〇节 |
| 记忆层溯源断链 | 补 front-matter + 溯源矩阵；2 条缺口如实声明不补造 | `memory/TRACE_MATRIX.md` |
| 日志覆盖稀疏 | 补齐引擎运行、真实 LLM 调用、编排运行日志 | `logs/`（11 份） |
| 缺自动化校验 | 31 项断言，FAIL 时退出码 1 | `tools/arch_check.py` |
| 缺技能编排 | 4 条流水线 + 转人工负例，真实运行 | `engine/orchestrator.py`、`engine/pipelines.json` |

## 九、已知限制（如实说明）

1. **编排是显式配置，不是自动规划**：4 条流水线由人工枚举，超出范围只走单技能路由。大一阶段任务类型可枚举，显式配置可预测、可调试。
2. **编排器不调用 LLM**：它只做路由、串联、契约守门；内容生成仍由 `engine/llm.py` 或人工对话完成，以便离线复跑、结果确定。
3. **L1 记录不完整**：3 条 L1 是一学期中少数被落盘的事件，不是全量记录，2 条 L2 缺口即为证据。
4. **技能只覆盖本人高频场景**：换人使用需重做 L1→L2→L3 抽象。
