# 阮依涵_C10_architecture.md — 第二大脑五层架构

> 本文件同时作为顶层 `阮依涵_C10_architecture.md` 的内容（见根目录副本）。
> 版本 v2（2026-12-02）：按平台初审意见补「可独立核验」「记忆溯源」「技能编排」「架构自动化校验」四项。

## 0. 设计目标
为阮依涵（软件工程大一 / 无人机社团副社长 / 备赛四级与竞赛）搭建一个 **Markdown 驱动、可执行校验、可持续 10 年** 的个人 Agent 系统。
核心约束：
- 不依赖特定 App（Obsidian/Notion 都能打开，纯 .md 也能跑）；
- 每次使用都产生 ΔR，而不是一次性文档；
- 所有 Skill 必须来自她真实场景（通知、简历、高数、调试、调研、周计划、复盘）。

**v2 修订说明**：v1 写「零代码、不写代码」，是把「存储层零依赖」误写成了「系统零代码」。实际运行需要路由、编排与自洽性校验，因此 v2 明确拆成两层：
- **记忆与 Skill 层**：仍是纯 Markdown，零依赖，手机也能读写；
- **执行与校验层**：Python 标准库实现，无第三方包，任何人 clone 后可直接跑。

## 1. 五层总览
```
┌──────────────────────────────────────────────────┐
│ L5 Interface   Markdown 文件夹 + AI 对话窗口       │
│                + 两个可执行入口（校验 / 编排）     │
├──────────────────────────────────────────────────┤
│ L4 Tool        豆包/DeepSeek/智谱、VSCode、微信、  │
│                GitHub、华为云、WPS、Notion         │
├──────────────────────────────────────────────────┤
│ L3 Agent Loop  KSTAR：K→S→T→Â→A→R→ΔR→Memory       │
│                + Skill Orchestrator（跨技能编排）  │
├──────────────────────────────────────────────────┤
│ L2 Skill       7 个已上线 Skill（见 skills/）      │
├──────────────────────────────────────────────────┤
│ L1 Memory      L1_raw / L2_episodes /            │
│                L3_skills / L4_identity            │
└──────────────────────────────────────────────────┘
```

## 2. Layer 1 — Memory（四层记忆）

### L1 原始输入（memory/L1_raw/）
- **存什么**：课堂笔记、AI 对话片段、活动现场速记、情绪日记、OCR 出来的题目照片文字。
- **怎么写入**：手机备忘录 / 微信文件传输助手 / 直接新建 `YYYY-MM-DD_主题.md`。
- **怎么读取**：按日期排序，每周日晚由 `aar-generator` 批量扫一遍。
- **示例文件**：
  - `2026-09-15_华为ICT备赛笔记.md`（L1，未结构化）
  - `2026-10-08_四级出分情绪.md`（情绪记录）
  - `2026-10-20_三下乡三坟村对接.md`（村支书电话前的准备）
- **溯源标识**：v2 起每个 L1 文件带 front-matter `id / layer / captured_at / trace_status`，供 `tools/arch_check.py` 自动核验。

### L2 KSTAR 经验（memory/L2_episodes/）
- **存什么**：把 L1 笔记按 KSTAR 结构整理后的经验，每条带 ΔR。
- **怎么写入**：每周日晚用 `aar-generator` 把本周 L1 中"反复出现 2 次以上"的事件升级成 L2。
- **怎么读取**：遇到类似场景先 `grep` 主题关键词，把命中的 L2 喂给 AI。
- **示例文件**：
  - `2026-09-20_华为ICT省赛复盘.md` → 关联 `L1-20260915-ict`
  - `2026-10-10_四级失利复盘.md` → 关联 `L1-20261008-cet4`
  - `2026-10-25_寝室卫生通知润色.md` → 声明缺口（当时只存了微信截图，L1 未落盘）
  - `2026-10-28_高数二重积分可视化教学.md` → 声明缺口（同上）

**关于溯源断链（初审重点）**：4 条 L2 中有 2 条找不到对应的 L1 原始记录。v2 的处理是**如实标注 `trace_status: declared_gap` 并写明原因**，而不是补写一份看起来很像的「原始记录」。伪造溯源比断链更严重，因此这里选择可审计的缺口声明。核验结果见 `memory/TRACE_MATRIX.md`。

### L3 Skill（memory/L3_skills/ → 指向 skills/）
- **存什么**：从 ≥3 条同类 L2 经验抽象出的可复用行动计划。
- **怎么写入**：当同一类事件在 L2 中出现 3 次以上，就新建一个 Skill 文件夹。
- **怎么读取**：见 `AGENT.md` 的"调用规则"表，或由 `engine/orchestrator.py` 自动路由。
- **已上线 7 个**：notice-hardener / resume-expander / math-visual-tutor / debug-workflow / research-scanner / weekly-planning / aar-generator。
- **索引**：`memory/L3_skills/README.md` 由脚本从真实 `skills/` 目录生成，7 行全覆盖，`arch_check` 会校验「索引行数 == Skill 目录数」。

### L4 Identity（memory/L4_identity/）
- **存什么**：我是谁、我能调什么工具、我的原则、长期目标。
- **文件**：`identity.md`（身份与原则）、`tools.md`（工具清单与调用方式）。
- **怎么读取**：每次 KSTAR 循环的 K 阶段必读。

## 3. Layer 2 — Skill System
- 每个 Skill 一个文件夹，含 `SKILL.md`（指令）+ `usage.md`（使用次数与迭代记录）。
- **契约**：`SKILL.md` 必须有 `What / When to Use / Input / Steps / Tools / Output` 六节，且 front-matter 带 `name` 与 `triggers`；缺任一节则编排器拒绝调用（不再靠人肉记忆）。
- 生命周期：候选 → 手动验证 1 次 → 上线 → 每次用后写 usage.md → ΔR 连续 3 次 > 阈值则重构。
- 详见 `skills/` 目录与顶层 `阮依涵_C10_skill汇总表.md`。

## 4. Layer 3 — Agent Loop（KSTAR）与技能编排

### 4.1 主循环
- 主循环定义见 `AGENT.md`；可执行版本为 `engine/loop.py`（含 `memory_store.py` 记忆读写、`llm.py` 模型调用、`skill_router.py` 单技能路由）。
- **ΔR 量化约定**：
  - 写作类：字数偏差、AI 味句子数量、是否被社长/老师直接通过。
  - 学习类：题目正确率、能否给别人讲明白。
  - 备赛类：模拟分数、用时。
  - 情绪类：睡眠时长、是否还在凌晨 2 点醒。
- 每次循环后必须在 `logs/` 落一行记录，否则不算"用过"。

### 4.2 技能编排（v2 新增，回应「架构缺少技能编排」）
原系统只有「一句话 → 一个 Skill」的单跳路由，遇到复合任务（先调研再复盘、排错完要重排计划）时，第二个技能要靠人记得手动再喊一次。v2 增加 `engine/orchestrator.py`：

1. **路由**：读 7 个 `SKILL.md` 的 `triggers`，对任务文本做命中打分，输出候选排序（可解释：命中了哪几个词）。
2. **编排**：按 `engine/pipelines.json` 的显式流水线串联，上一步 `Output` 作为下一步 `Input`（`task_text → step1_output → step2_output`），交接链写进日志。
3. **守门**：每步执行前校验 Skill 契约，缺章节则 `SKIP` 并记录原因；无任何技能命中则明确「转人工」，不硬套流程。

当前 4 条流水线：

| 流水线 | 入口 | 步骤 | 为什么这样串 |
|--------|------|------|--------------|
| P1_research_to_review | research-scanner | 调研 → 复盘 | 调研结论必须沉淀，否则散在聊天记录里 |
| P2_tutor_to_review | math-visual-tutor | 辅导 → 复盘 | 辅导完立刻记卡点，否则下次同一个坑再摔 |
| P3_debug_to_plan | debug-workflow | 排错 → 周计划 | 排错耗时挤占计划，结束后必须回写重排 |
| P4_notice_only | notice-hardener | 通知 | 闭环短，强行串复盘属过度编排 |

真实运行证据：`logs/orchestrator_run_2026-12-02.txt`（5 条任务，覆盖 7/7 技能，含一次「无命中转人工」的负例验证）。

## 5. Layer 4 — Tool / Access
| 类别 | 工具 | 用途 |
|------|------|------|
| LLM | 智谱 GLM-4-Flash / 豆包 / DeepSeek / Kimi | 写作、润色、辅导、复盘 |
| 代码 | VSCode + Python（标准库） | 作业、调试、脚本、校验与编排 |
| 笔记 | 本文件夹（Markdown） | 记忆系统载体 |
| 通讯 | 微信文件传输助手 | L1 快速捕获 |
| 办公 | WPS / 飞书文档 | 社团通知、简历投递 |
| 云端 | GitHub（公开仓库 `yihan110/tiaozhan`） | 版本管理与交付，评审可直接 clone 核验 |

**v1 勘误**：原文写「GitHub 私有仓、每月备份一次」，与事实不符 —— 仓库为公开仓，且是持续提交而非月度快照。公开是为了让评审无需申请权限即可复现，属于交付要求而非疏忽。

## 6. Layer 5 — Interface
- 主用：**Markdown 文件夹 + AI 对话窗口**（日常零门槛，手机可写）。
- 辅助：手机端用微信"文件传输助手"快速记 L1，周末回电脑端整理。
- **可执行入口（v2 新增）**：不做 Web UI，但提供两个 CLI，让「自洽」可被机器验证而不是只靠文字声明：
  - `python tools/arch_check.py` — 五层完整性 / Skill 契约 / L3 索引 / 记忆溯源 / 日志覆盖，31 项断言，FAIL 退出码 1，可接 CI；
  - `python engine/orchestrator.py --demo` — 跑通 5 条真实任务的路由与编排，输出覆盖矩阵。
- 完整复现步骤见 `C10/README.md`。

## 7. 设计决策记录（为什么这么做）
| 决策 | 选择 | 理由 |
|------|------|------|
| 存储格式 | 纯 Markdown | 不被 Obsidian/Notion 锁定，10 年后还能打开 |
| 记忆层数 | 4 层（L1-L4） | 严格对应 CHALLENGE.md 的 KSTAR，不自己发明 |
| Skill 数量 | 7 个 | 覆盖她真实高频场景，不凑数 |
| 是否写代码 | 写，但只写校验与编排 | 记忆层零依赖是优点，但「不可核验」是硬伤；用标准库补齐可执行性，不引入框架与数据库 |
| 编排方式 | 显式 JSON 流水线，不做自动规划 | 大一阶段任务类型可枚举，显式配置比 LLM 自由规划更可预测、可调试 |
| 溯源缺口 | 如实声明 `declared_gap` | 补造 L1 会让整条记忆链失去可信度 |
| 备份 | GitHub 公开仓持续提交 | 兼顾防丢失与评审可访问 |

## 8. 本次修订对照（初审意见 → 处理）
| 初审意见 | 处理 | 可核验物 |
|----------|------|----------|
| 仓库不可访问导致产物无法独立核验 | 公开仓库 + `C10/README.md` 一键复现 + 两个 CLI 入口 | 本文第 6 节、`C10/README.md` |
| 记忆层存在溯源断链 | 3 条 L1 / 4 条 L2 补 front-matter；2 条缺口如实声明 | `memory/TRACE_MATRIX.md`、`arch_check` C4 项 |
| 日志覆盖稀疏 | 补齐 2026-12-01 引擎运行与真实 LLM 运行日志；`arch_check` 断言 7/7 技能均有调用证据 | `logs/`、`arch_check` C5 项 |
| 架构缺少自动化校验 | 新增 `tools/arch_check.py`，31 项断言，退出码可用 | `logs/arch_check_2026-12-02.json` |
| 架构缺少技能编排 | 新增 `engine/orchestrator.py` + `pipelines.json`，4 条流水线 | `logs/orchestrator_run_2026-12-02.txt` |
