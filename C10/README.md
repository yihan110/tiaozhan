# 挑战 C10 — 阮依涵的第二大脑（提交包）

> Elite20 挑战 C10「Build Your Own Agent」提交包
> 学生：阮依涵 ｜ 郑州西亚斯学院数字技术产业学院 2025 级软件工程
> 内核：KSTAR 五层架构 + 四层记忆 + 7 个可迭代 Skill，全部为 Markdown 纯文本，拿到即可独立运行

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
├── logs/                     ← 14 条使用日志，每条带 R̂ / R / ΔR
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
