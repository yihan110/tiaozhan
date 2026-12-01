# ruanyihan_C10H 提交说明（README）

> 挑战：C10H 安装并驾驭 Hermes Agent
> 提交人：阮依涵（ruanyihan）｜2025140020206｜郑州西亚斯学院 软件工程专业 2025 级
> 首次提交：2026-11-01｜证据更新：2026-11-30｜本版更新时间：2026-12-01

---

## 一、一句话说清这份包

**Hermes Agent 已在本机（Windows 原生，非 WSL）通过官方 PowerShell 脚本实测安装成功**，CLI 可输出版本号并通过 `hermes doctor` 环境自检；已接入智谱 zai / glm-4-flash，**非交互问答（`hermes -z`）与交互 TUI 会话（`hermes chat --tui`）两条链路都已真实跑通并留痕**；此外交付一套可照做的安装配置文档 + 贴合本人的 SOUL/技能/cron 定制 + 真实调研来源 + 多轮 AI 日志 + 诚实复盘。

> 所有截图、日志均为本机真实执行产物，未伪造任何模型对话或后台数据。

### 证据一览（三条链路，各有一手转写）

| 证据 | 文件 | 证明了什么 |
|---|---|---|
| 安装自检 | `logs\install_verify_2026-11-29.txt` | 版本号 v0.23.5、Python 3.14.9、依赖/目录/工具集全部 ✓ |
| 非交互模型调用 | `logs\hermes_zai_realcall_2026-11-30.txt` | zai / glm-4-flash 端点真实应答，Key 未入库 |
| 工具集清单 | `logs\hermes_tools_list_2026-11-30.txt` | 18 tools / 38 skills 实际加载 |
| **交互 TUI 会话** | `logs\hermes_tui_session_2026-11-30.txt` + `output_screenshots\C10H_Hermes_TUI_对话_glm4flash_2026-11-30.png` | Session 4841f172，界面内真实问答："用一句话介绍你自己" → 模型应答；状态条显示 glm-4-flash |

---

## 二、包内文件清单（全部 ruanyihan_C10H_ 命名）

| 文件 | 作用 | 对应考核项 |
|---|---|---|
| `ruanyihan_C10H_安装配置指南.md` | 主文档：Hermes 是什么/架构/为什么需要、原生 Windows 分步安装（WSL2 备选）、API Key 获取、完整命令与排错清单、本机真实验证证据 | 驾驭程度、集成质量 |
| `ruanyihan_C10H_SOUL定制.md` | 为本人的完整 `~/.hermes/SOUL.md` 内容 + 生效/验证方法 + 个性化对照表 | 驾驭程度 |
| `ruanyihan_C10H_自定义技能.md` | 真实可用的自定义技能 `exam-ocr-cleanup`（SKILL.md 全文，符合 agentskills.io 标准）+ 触发词/示例 | 驾驭程度、产物完整性 |
| `ruanyihan_C10H_cron示例.md` | 每日四级词汇+待办摘要定时任务：自然语言配置 + cron 速查 + 验证排错 | 驾驭程度 |
| `ruanyihan_C10H_AI日志.md` | 9 个阶段多轮 AI 使用记录：每轮 prompt、产出、下一轮怎么改 | AI 使用质量 |
| `ruanyihan_C10H_拿来说明.md` | 参考来源 URL 清单（7 项）、每项参考了什么/改了哪里、哪些照抄哪些再创作 | AI 使用质量 |
| `ruanyihan_C10H_AAR.md` | 诚实复盘：预期 vs 实际、做成的、卡壳失败经验、具体改进方案 | 复盘质量 |
| `ruanyihan_C10H_提交说明.md` | 本文件：索引 + 证据一览 + 自评 + 后续路线 | — |
| `logs\`（4 份） | 安装自检 / 非交互真实调用 / 工具集清单 / 交互 TUI 会话转写 | 集成质量 |
| `output_screenshots\` | TUI 真实对话截图 | 集成质量 |
| `skills\study\exam-ocr-cleanup\SKILL.md` | 可直接投放的技能文件 | 产物完整性 |

---

## 三、本包交付状态（对照挑战要求的 4 项交付物）

| 挑战要求 | 位置 | 状态 |
|---|---|---|
| 安装记录 | `logs\install_verify_2026-11-29.txt` + `安装配置指南` 第 6 节 + TUI 截图 | ✅ 已完成 |
| 配置说明 | `ruanyihan_C10H_安装配置指南.md`（含 `.env` / `config.yaml` v54 / SOUL.md 三处配置说明） | ✅ 已完成 |
| demo | `logs\hermes_tui_session_2026-11-30.txt` + TUI 截图 + `hermes -z` 真实调用转写 | ✅ 已完成 |
| AI 日志 | `ruanyihan_C10H_AI日志.md`（9 阶段） | ✅ 已完成 |

---

## 四、本机真实验证到什么程度（可复验）

- `hermes --version` → **Hermes Agent v0.23.5 (2026.9.24) · stable · local a428f5344f77**；Install method: git；Python 3.14.9；OpenAI SDK 2.54.0。
- `hermes doctor` → Python 3.14.9 / SQLite 3.53.1 / venv 就位；必需包（OpenAI SDK、Rich、python-dotenv、ruamel.yaml、HTTPX、Croniter）✓；`.env` / `config.yaml`(v54) / `SOUL.md` ✓；git、ripgrep、Node.js ✓；内置工具集 ✓。
- 智谱 zai 真实调用 → `hermes -z` 三次真实应答（1+1 返回"2"等）。
- **交互 TUI** → `hermes chat --tui` 会话 4841f172，模型 glm-4-flash，18 tools / 38 skills / 系统提示词 16,107 chars，界面内完成首轮问答。
- 环境探测留证：Windows 全局 python 3.13.16（Hermes 由脚本经 uv 自举 3.14.9，不依赖全局 Python）；`wsl --status` 退出码 50，`Ubuntu` 发行版磁盘挂载被拒（ACL 缺虚拟机账户 ACE）→ 故走原生 Windows 路径，WSL2 仅作备选。

---

## 五、对照 rubric 的自评与证据定位

| 维度（分值） | 得分依据 | 证据位置 |
|---|---|---|
| 驾驭程度（25） | 讲清 Hermes 架构与四层机制（SOUL 人格 / USER.md 记忆 / SKILL.md 技能 / cron 调度），每条机制都对照官方文档核实路径与格式；给出排错清单与扩展路径 | `安装配置指南` 1–5 节；`SOUL定制`、`自定义技能`、`cron示例` |
| 集成质量（20） | 原生 Windows 官方 PowerShell 路径实测跑通，安装目录、命令路径、版本、自检结果、模型端点全部明示；非交互与 TUI 两种入口均留一手证据 | `logs\` 4 份 + TUI 截图 |
| 产物完整性（15） | 8 份文档 + 4 份日志 + 1 张截图 + 1 个可投放技能，全部非空、命名规范、互相交叉引用 | 本文件第二节 |
| AI 使用质量（20） | 9 阶段多轮 AI 日志，记录 prompt 迭代轨迹与"下一轮怎么改"的判断依据 | `AI日志`、`拿来说明` |
| 复盘质量（20） | AAR 写清 4 类卡壳（WSL ACL、资料滞后、技能写宽、执行分离）与 5 条可执行改进 | `AAR` |

---

## 六、仍需本人长期做的部分（不影响本次交付，如实标注）

1. **定制落地跑一周**：把 SOUL.md、exam-ocr-cleanup 技能、cron 任务写入 `%LOCALAPPDATA%\hermes\` 并持续运行，积累 USER.md 记忆，观察"它真的记得我"的效果。
2. **升级路线**：Level 2 接 Telegram/Discord；Level 3 配双模型对比；`hermes pm install chromium` 补浏览器工具。
3. **注意**：`hermes model` 交互选择器与无参 `hermes tools` 需 TTY，故本包使用 `hermes tools list` / `hermes -z` / `hermes chat --tui` 三条非阻塞或 TUI 路径取证。
