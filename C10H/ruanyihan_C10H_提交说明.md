# ruanyihan_C10H 提交说明（README）

> 挑战：C10H 安装并驾驭 Hermes Agent
> 提交人：阮依涵（ruanyihan）｜郑州西亚斯学院 软件工程专业 2025 级
> 提交日期：2026-11-01

---

## 一、本包是什么

这是 C10H 挑战的提交包。**Hermes Agent 已在本机（Windows 原生，非 WSL）通过官方 PowerShell 脚本实测安装成功**，CLI 可正常输出版本号并通过 `hermes doctor` 环境自检；已接入智谱 zai / glm-4-flash 并完成非交互真实问答留痕。同时交付一套完整、可照做的安装配置文档 + 贴合本人的 SOUL/技能/cron 定制模板 + 真实调研来源 + 多轮 AI 日志 + 诚实复盘。凡需本人在交互终端完成的环节，均已逐条标注，未伪造任何模型对话截图或后台数据。

> 安装自检转写见 `logs\install_verify_2026-11-29.txt`；智谱 zai 真实调用转写见 `logs\hermes_zai_realcall_2026-11-30.txt`。

---

## 二、包内文件清单（全部 ruanyihan_C10H_ 拼音命名）

| 文件 | 作用 |
|---|---|
| `ruanyihan_C10H_安装配置指南.md` | 主文档：Hermes 是什么/架构/为什么需要、原生 Windows 安装分步（WSL2 备选）、API Key 获取、完整安装命令与排错清单、本机真实验证证据 |
| `ruanyihan_C10H_SOUL定制.md` | 为本人定制的完整 `~/.hermes/SOUL.md` 内容 + 生效/验证方法 + 个性化对照表 |
| `ruanyihan_C10H_自定义技能.md` | 一个真实可用的自定义技能 `exam-ocr-cleanup`（SKILL.md 全文，符合 agentskills.io 标准）+ 触发词/示例 |
| `ruanyihan_C10H_cron示例.md` | 每日四级词汇+待办摘要定时任务：自然语言配置法 + cron 表达式速查 + 验证/排错 |
| `ruanyihan_C10H_AI日志.md` | 9 个阶段的多轮 AI 使用记录：每轮 prompt、产出、下一轮怎么改 |
| `ruanyihan_C10H_拿来说明.md` | 参考来源 URL 清单（7 项）、每项参考了什么/改了哪里、哪些照抄哪些再创作 |
| `ruanyihan_C10H_AAR.md` | 诚实复盘：预期 vs 实际、做成的、卡壳失败经验、具体改进方案 |
| `ruanyihan_C10H_提交说明.md` | 本文件：包索引 + 待用户在真实环境补的环节清单 |

---

## 三、需要用户（阮依涵）在真实环境完成的环节（逐条）

> Hermes 本体已在本机原生 Windows 安装成功，智谱 zai Key 已备进本机 `.env`（见第四节证据）。下面只剩交互终端对话类环节。

1. **（已完成）接入模型**：本机 `.env` 已配 `GLM_API_KEY` / `GLM_BASE_URL`（智谱 zai，glm-4-flash）；非交互 `hermes -z` 问答已跑通。
2. **交互终端完成首次对话**：在自己的终端跑 `hermes model` 选 zai / glm-4-flash → 进入 `hermes` 交互界面完成一段有实质内容的对话（指南第 3 节）。`hermes model` / 无参 `hermes tools` 需交互终端；`hermes tools list` 已可非交互导出清单。
3. **补真实证据**：工具集清单已由 `hermes tools list` 归档（`logs\hermes_tools_list_2026-11-30.txt`）；剩余把首次 TUI 对话截图/录屏归档进本目录（命名 `ruanyihan_C10H_安装记录.md` / demo 截图）。
4. **落地定制**：把 SOUL.md、exam-ocr-cleanup 技能、cron 任务真的写进 `~/AppData/Local/hermes/` 对应位置并跑一周，让它积累 USER.md 记忆。
5. **（进阶）** 接 Telegram/Discord（Level 2）、配两个模型对比（Level 3）；按需 `hermes pm install chromium` 补浏览器工具。

> 备注：本机 WSL 的 `Ubuntu` 发行版磁盘挂载被拒（ACL 缺虚拟机账户 ACE，非提权无法修复），故走通的是原生 Windows 路径；WSL2 仅作为备选环境，不是前置条件。

---

## 四、本机真实验证了什么（附证据）

- `hermes --version` → **Hermes Agent v0.23.5 (2026.9.24) · stable · local a428f5344f77**；Install method: git；**Python: 3.14.9**；OpenAI SDK: 2.54.0；Up to date。
- `hermes doctor` → Python 3.14.9 / SQLite 3.53.1 / 运行 venv 已就位；必需包（OpenAI SDK、Rich、python-dotenv、ruamel.yaml、HTTPX、Croniter 等）✓；配置文件 `.env` / `config.yaml`(v54) / `SOUL.md` ✓；git、ripgrep、Node.js ✓；内置工具集（文件、终端、技能、记忆、cron、代码执行、网页搜索/提取等）✓。
- 智谱 zai 真实调用 → `hermes -z` 经 `zai` provider / glm-4-flash / 国内兼容端点三次真实应答（1+1 返回"2"等），转写见 `logs\hermes_zai_realcall_2026-11-30.txt`；Key 仅存本机 `.env`，未入库。
- 早期环境探测：Windows 侧全局 `python --version` 为 **3.13.16**（仅参考，Hermes 由脚本经 uv 自举 3.14.9，不依赖全局 Python）；`wsl --status` 退出码 **50** 提示 WSL 未完整安装，现有 `Ubuntu` 发行版磁盘挂载被拒。
- 以上均为真实执行结果，安装自检完整转写见 `logs\install_verify_2026-11-29.txt`、模型调用见 `logs\hermes_zai_realcall_2026-11-30.txt`，并记录在《安装配置指南》第 6 节。

---

## 五、对照 rubric 的自评

| 维度 | 本包如何覆盖 |
|---|---|
| 驾驭程度(25) | 讲清架构、记忆/SOUL/技能/cron 机制、排错清单、可扩展点 |
| 集成质量(20) | 原生 Windows 官方 PowerShell 路径实测跑通，安装目录 / 命令路径 / 版本与自检结果明确 |
| 产物完整性(15) | 8 个文档 + 1 份真实验证日志齐全、非空、命名规范、互相引用 |
| AI 使用质量(20) | AI 日志 9 阶段多轮迭代、prompt 优化轨迹清晰 |
| 复盘质量(20) | AAR 含失败经验与具体改进方案 |

> 剩余风险项：模型链路已用智谱 zai 非交互问答跑通，工具集清单已由 `hermes tools list` 非交互导出；仍缺交互 TUI 实质对话截图（需本人在交互终端完成），已在第三节列出补做路径；安装运行本身已在本机实测成功。
