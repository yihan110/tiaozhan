# ruanyihan_C10H 拿来说明

> 作者：阮依涵（ruanyihan）
> 原则：拿来主义——说清"拿了什么、参考了哪个来源、改了哪里"。

---

## 一、我"拿"了什么

整个 **Hermes Agent 平台**（Nous Research 开源，MIT 协议）。它不是我自己造的，我是直接拿这个成熟的 Agent 操作系统来用，并在上面做个人化配置。

---

## 二、参考来源清单（真实 URL + 参考了什么 + 改了哪里）

| # | 来源 URL | 我参考了什么 | 我改了/加了什么 |
|---|---|---|---|
| 1 | https://github.com/NousResearch/hermes-agent | 项目本体、源码、README、安装脚本入口 | 没改源码；安装脚本已在本机把仓库真实 clone 到 `%LOCALAPPDATA%\hermes\hermes-agent`，文档层面整理了原生 Windows 安装指引（WSL2 为备选） |
| 2 | https://hermes-agent.nousresearch.com/docs/zh-Hans/ | 官方中文文档首页：安装命令、功能列表、架构 | 把官方条目翻成针对"软件工程学生"的落地步骤；补充原生 Windows PowerShell 安装流程，WSL2/bash 作为备选路径 |
| 3 | https://hermes-agent.nousresearch.com/docs/zh-Hans/user-guide/features/personality | SOUL.md 的作用、路径、该写/不该写、内置 personality | 把默认通用人格，换成贴合我身份的 `~/.hermes/SOUL.md`（见《SOUL定制》），加了"不编造、不替我做系统级决定"的边界 |
| 4 | https://hermes-agent.nousresearch.com/docs/zh-Hans/guides/work-with-skills | SKILL.md frontmatter 格式、目录结构、生效方式、与 memory 区别 | 照其规范手写了 `exam-ocr-cleanup` 技能（见《自定义技能》），把我长期的 OCR 保真规矩固化进去 |
| 5 | 社区/文档关于内置 cron 的说明（hermesbible.com、官方"定时自动化"条目） | gateway daemon 每 60 秒 tick、任务跨重启存活、支持自然语言调度 | 据此写了《cron示例》：主推自然语言一句话 + 附 `分 时 日 月 周` 表达式速查，做四级每日提醒 |
| 6 | https://openrouter.ai | LLM provider 选择（200+ 模型、有免费额度、一个 Key 通用） | 作为备选 provider 记录；本机实际采用第 8 项智谱 zai |
| 8 | https://open.bigmodel.cn | 智谱 GLM 开放平台（zai provider，国内直连，OpenAI 兼容端点） | 本机接入 zai / glm-4-flash，Key 写入本机 `.env`（GLM_API_KEY / GLM_BASE_URL），未入库 |
| 7 | https://agentskills.io | 技能开放标准（保证我的自定义技能可移植、日后可发布） | 我的 SKILL.md 按该标准写，便于将来发布到 Skills Hub |

---

## 三、哪些是"原版照抄"，哪些是"我的改动"

- **照抄（不创造，直接用）**：一键安装命令（bash：`curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash`；Windows：`iex (irm https://hermes-agent.nousresearch.com/install.ps1)`）、`hermes setup` / `hermes model` / `hermes tools` 等命令、HERMES_HOME 目录布局、SOUL.md 与 SKILL.md 的官方格式。
- **我的改动/再创作**：
  1. 把官方多平台说明，**展开成本机可照做的原生 Windows 安装步骤**（用户态目录、自举 Python 3.14、PATH 刷新、全路径验证），并把 WSL2 启用流程（功能开关、`wsl --install`、重启、`wsl -l -v`）作为备选保留。
  2. 把**已知坑**（PATH 不生效、国内网络代理、虚拟化未开、401/402 Key 问题）写成排错清单。
  3. SOUL.md 全部内容按我的身份重写。
  4. 自定义技能 `exam-ocr-cleanup` 是我针对自己高频需求写的，官方没有。
  5. cron 用"四级每日词汇+待办摘要"这个具体场景落地，不是泛泛例子。

---

## 四、诚实标注：本机还没完成的部分

- **已在本机真实完成**：仓库由官方安装脚本 clone 到 `%LOCALAPPDATA%\hermes\hermes-agent`，原生 Windows `install.ps1` 跑通，`hermes --version` 输出版本号，`hermes doctor` 运行时/依赖/目录/内置工具集自检通过（见《安装配置指南》6.3/6.4 与 `logs\install_verify_2026-11-29.txt`）。
- **本机已完成**：已配置智谱 zai Key（本机 `.env`，未入库），经 `hermes -z` 非交互单次问答真实连上 glm-4-flash 并留痕（见 `logs\hermes_zai_realcall_2026-11-30.txt`）；未编造模型回答，概念错题已如实标注。
- **本机已完成（本次补证）**：在交互终端拉起 Hermes TUI 会话（Session 4841f172），接入 glm-4-flash，完成首轮真实问答（问"用一句话介绍你自己。"，答"我是一个能够帮助用户完成各种任务的智能助手。"），见 `logs/hermes_tui_session_2026-11-30.txt`；落盘截图为 TUI 启动界面（版本/模型/18 工具/38 技能/Session）。
- **本机尚未完成**：无参 `hermes tools` 配置 UI / `hermes model` 仍需交互终端；受桌面前台锁定与桌面接管暂停限制，含首轮问答文字的完整对话画面未能落盘，问答原文以上述日志为准，未伪造对话截图。工具集清单已由非交互 `hermes tools list` 导出归档。
- 剩余动作：交互终端跑 `hermes model` 复核 provider/model；再把 SOUL/技能/cron 模板真正落地到 HERMES_HOME。
