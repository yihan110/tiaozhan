# ruanyihan_C10H AI 日志

> 作者：阮依涵（ruanyihan）
> 说明：本日志记录我在完成 C10H 过程中，如何用 AI（本助手）分阶段、多轮迭代地调研与撰写。每条包含：阶段、我给的 prompt、AI 给的关键产出、我下一轮怎么改。**这不是一句话指令直接提交**，而是多轮打磨。

---

## 阶段 0：读懂任务，定边界

- **我给的 prompt**："先别动手，把挑战资料包里的 CHALLENGE.md、rubric.json、challenge.json、README.md、C10H.pdf 全部读完，告诉我：到底要交哪几个文件、满分标准卡哪几条红线、本机 Windows 能不能直接装 Hermes。"
- **AI 产出**：列出 8 个必交文件（安装配置指南/SOUL定制/自定义技能/cron示例/AI日志/拿来说明/AAR/提交说明），点出 rubric 五条维度（驾驭25/集成20/完整性15/AI使用20/复盘20），以及三条红 flag（缺产物、无AI日志、一句话AI）。并指出 Hermes 官方要求 Linux/macOS/WSL2，本机 Windows 原生不能直接装。
- **我下一轮怎么改**：决定不伪造"已安装成功"，而是把"文档+调研做到满分，真实安装环节如实标注需要用户在 WSL2 补"。（注：此为阶段 0 的判断；阶段 8 已在原生 Windows 实测安装成功，见下文。）

## 阶段 1：环境真实验证

- **我给的 prompt**："在本机真实跑一下 python --version 和 wsl --status，把结果原文给我，别猜。"
- **AI 产出**：`Python 3.13.16`；`wsl --status` 退出码 50，提示"未安装用于 Linux 的 Windows 子系统"。
- **我下一轮怎么改**：把这两个真结果写进安装指南第 6 节作为证据，并据此把"启用 WSL2+重启"列为需用户本人执行的环节，而不是我代做。

## 阶段 2：调研 Hermes 是什么（第一轮 prompt）

- **我给的 prompt**："去网上查 Hermes Agent：官方仓库、官方文档、它到底是什么、支持哪些平台、记忆和技能机制。要真实 URL，不要编。"
- **AI 产出**：仓库 github.com/NousResearch/hermes-agent；中文文档 hermes-agent.nousresearch.com/https://hermes-agent.nousresearch.com/docs/zh-Hans；MIT；核心是自我进化 Agent，记忆=SQLite+FTS5，技能兼容 agentskills.io，内置 cron。
- **我下一轮怎么改**：第一轮只拿到概览，不够写"可照做"的指南，于是要求抓具体安装命令和 Windows 说明。

## 阶段 3：调研安装方式（第二轮，发现关键新事实）

- **我给的 prompt**："把官方中文文档首页抓下来，重点看安装命令、Windows 到底支不支持、一键脚本具体装了什么。"
- **AI 产出**：Linux/macOS/WSL2 用 `curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash`；**新发现**官方已加原生 Windows PowerShell 早期测试版 `iex (irm https://hermes-agent.nousresearch.com/install.ps1)`；脚本自动装 uv+Python3.11、clone 仓库、无需 sudo。
- **我下一轮怎么改**：这里有个判断——CHALLENGE.md 说"不支持原生 Windows"，但文档新增了 PowerShell 入口。当时决定主路径仍走 WSL2、PowerShell 作为备注；（注：阶段 8 实测时 WSL 两路不通，最终改走原生 PowerShell 路径并跑通，见下文。）

## 阶段 4：调研 SOUL.md 机制

- **我给的 prompt**："抓官方 SOUL.md 文档，告诉我它放在哪、系统提示词里排第几、该写什么不该写什么、有哪些内置 personality。"
- **AI 产出**：路径 `~/.hermes/SOUL.md`；占系统提示词第 1 槽位（身份）；只从 HERMES_HOME 加载；写语气/风格，不写项目路径（那是 AGENTS.md）；内置 helpful/concise/technical/teacher/kawaii 等 14 种；可用 `/personality` 会话级切换。
- **我下一轮怎么改**：拿到"该写/不该写"清单后，我把 SOUL 定制从"通用助手"改成贴合我身份的"软件工程学生的学习+社团+竞赛搭档"，并加了"不编造事实、不替我做系统级/付费决定"的边界。

## 阶段 5：调研技能系统，定技能格式

- **我给的 prompt**："抓官方 skills 文档，给我 SKILL.md 的精确 frontmatter 格式、目录结构、怎么让它生效、和 memory 的区别。"
- **AI 产出**：目录 `~/.hermes/skills/<分类>/<技能名>/SKILL.md`；frontmatter 含 name/description/version/metadata.hermes.tags/category；放进去即生效、变斜杠命令；按需 `skill_view` 加载省 token。
- **我下一轮怎么改**：最初我想写个"万能学习助手"技能，但官方 best practice 说"技能要聚焦，别太宽"。于是改成只做我高频的一件事——"试卷 OCR 题目保真整理"，并把我长期的硬规矩（不改原文、存疑标注、题型分开）写进 Core Rules。

## 阶段 6：调研 cron 机制

- **我给的 prompt**："Hermes 的定时任务怎么配？是不是要手写 cron 表达式？任务重启后还在吗？"
- **AI 产出**：内置 cron，gateway daemon 每 60 秒 tick；任务跨重启存活；**支持自然语言调度**，你说"每天早 8 点提醒我"它自己转成表达式；投递到任意平台。
- **我下一轮怎么改**：据此把 cron 示例写成"主推自然语言一句话 + 附等价 cron 表达式讲解"两条路，而不是只丢一个 `0 8 * * *` 让用户懵。

## 阶段 7：组装文档 + 自检

- **我给的 prompt**："按拼音命名 ruanyihan_C10H_xxx，把 8 个文件写进提交文件夹，然后打包 zip，再用 python zipfile 列出包内容核对每个文件都在且非空。"
- **AI 产出**：建文件夹、写 8 个 md、压缩、自检清单。
- **我下一轮怎么改**：自检若发现有空文件或命名不符（必须 ruanyihan 拼音开头），就补写/改名，再压一次。

## 阶段 8：本机原生安装实测 + 证据回填（2026-11-29）

- **我给的 prompt**："能做的给权限，不能的模拟也行；我有 WSL 和 Ubuntu。先核实官方安装方式，在本机可用环境真实装 Hermes 并留证据，缺 Key/平台的环节如实标注，不伪造模型对话和后台数据。"
- **AI 排查过程**：
  1. 联网核实仓库 `github.com/NousResearch/hermes-agent` 真实可达，确认官方提供 POSIX `install.sh` 与 Windows `install.ps1`；关键事实订正——现版本要求 Python 3.14（旧资料写 3.11+）。
  2. 探测 WSL：`Ubuntu` 发行版磁盘挂载被拒（E_ACCESSDENIED，vhdx ACL 缺 Hyper-V 虚拟机账户 ACE，非提权会话无法改 DACL）；`ubuntu_nearlink` 可启动但为旧容器（Python 3.8 / Node 10），不满足 3.14。
  3. 改走原生 Windows PowerShell 脚本（`-NonInteractive -SkipBrowser -SkipComputerUse`，用户态装到 `%LOCALAPPDATA%\hermes`）。
- **AI 产出（真实执行）**：脚本依次装好便携 git、uv 0.13.5、Python 3.14.9、Python 依赖（venv）、Node 26.12.1 / pnpm / ripgrep / FFmpeg，构建 TUI 与 Web UI，发布 `hermes.exe` / `hermes-acp.exe`。收尾日志 `[OK] Hermes Agent install complete (pinned a428f5344f…)`。
- **真实验证输出**：`hermes --version` → v0.23.5 stable / Python 3.14.9 / OpenAI SDK 2.54.0 / Up to date；`hermes doctor` → 运行时、必需包、配置文件、目录结构、git/rg/Node、内置工具集均 ✓，唯一待办是 `hermes setup` 补 API Key。逐条转写存入 `logs\install_verify_2026-11-29.txt`。
- **如实标注的阻塞项**：无参 `hermes tools` 配置 UI / `hermes model` 需交互终端，非交互管道跑不了（注：`hermes tools list` 子命令可非交互导出清单，阶段 9 已用）；截至阶段 8 当时未配置任何模型凭证，未发真实请求、未编造回答；Chromium、image_gen/video/vision 等缺依赖或 Key，doctor 已逐项标 ⚠。（阶段 9 已补智谱凭证与真实调用，见下。）
- **我下一轮怎么改**：本人在终端注册并配 Key，跑通 `hermes setup`→`hermes model`→首次对话，补工具清单与对话截图；再把 SOUL/技能/cron 模板真正落地到 `~/AppData/Local/hermes/`。（注：阶段 9 工具清单已由 `hermes tools list` 非交互归档，对话截图仍待本人。）

## 阶段 9：接入智谱 GLM（zai）并真实调用（2026-11-30）

- **我给的 prompt**："用我给的智谱 Key，在本机 Hermes 上接好 zai provider，真实发一次请求验证链路；Key 只进本机 .env、不入库，错题和缺口如实标注。"
- **AI 排查过程**：
  1. 读 Hermes `.env` 模板与 `config.yaml`，确认原生 `zai` provider 读 `GLM_API_KEY`、可选 `GLM_BASE_URL`；兼容端点为 OpenAI 协议。
  2. 先以进程环境变量注入 Key + 国内端点 `https://open.bigmodel.cn/api/paas/v4`，用 `hermes -z` 非交互单次问答探测；返回正常。
  3. 把 `GLM_API_KEY` / `GLM_BASE_URL` 追加进本机 `%LOCALAPPDATA%\hermes\.env`（先备份 `.env.bak-20261130`），不改动默认 provider；再从 `.env` 读 Key 复测一次，确认持久配置生效。
- **AI 产出（真实执行）**：五条 zai 真实调用，模型 `glm-4-flash`，原始转写存 `logs\hermes_zai_realcall_2026-11-30.txt`：1+1 返回"1+1等于2。"；概念问答一条模型答错（已标注，正确定义以指南 1.3 为准）；从 `.env` 读 Key 复测返回"2"；中译英一条译文自然；课设四步清单一条切题（第 3 步字数略超，已标注小瑕疵）。
- **如实标注的边界**：以上均为 `hermes -z` 非交互单次问答；工具集清单已由非交互 `hermes tools list` 导出（`logs\hermes_tools_list_2026-11-30.txt`）；只剩交互 TUI 首次实质对话截图需本人在交互终端完成。未伪造后台数据、未去水印，概念错题未美化。
- **我下一轮怎么改**：本人进交互终端 `hermes model` 选 zai / glm-4-flash，跑一段有实质内容的对话并截图；工具清单已非交互归档。

---

## 迭代小结

| 阶段 | 轮次 | 关键改进 |
|---|---|---|
| 定边界 | 1 | 从"照做安装"改为"文档满分+真实环境环节如实标注" |
| 环境 | 1 | 真跑命令，不猜 |
| 调研 | 3 轮 | 概览 → 抓安装细节 → 发现 Windows 脚本入口并诚实备注 |
| SOUL | 2 轮 | 通用 → 贴合身份+加安全边界 |
| 技能 | 2 轮 | 宽泛"学习助手" → 聚焦"OCR 保真整理" |
| cron | 2 轮 | 只给表达式 → 自然语言+表达式双路径 |
| 实测 | 3 轮 | WSL 两路不通 → 原生 PowerShell 实测跑通 → 证据落盘、Key/对话阻塞项如实标注 |
| 接模型 | 2 轮 | 环境变量探测连通 → Key 落本机 .env 持久化复测；非交互问答留痕，交互 TUI 待本人 |
