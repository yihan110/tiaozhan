# 阮依涵_C10H_安装记录（Hemes Agent 本机真实安装与验证）

> 执行人：阮依涵（ruanyihan） / 学号 2025140020206
> 日期：2026-11-29 安装 → 2026-11-30 接入模型并取证
> 环境：Windows 11 原生终端（非 WSL）、非提权用户 lucky
> 一句话：不是照抄教程，而是**先探测环境、留下失败路线的证据，再走官方原生 PowerShell 路径实测跑通**。

---

## 1. 先探测：为什么没走 WSL 路线

| 探测命令 | 真实结果 | 判断 |
|---|---|---|
| `wsl --status` | WSL 未完整安装 | WSL 路线先挂 |
| `wsl -d Ubuntu` | 发行版磁盘挂载被拒，ACL 缺虚拟机账户 ACE | 非提权无法修复，放弃 |
| 另一可启动发行版 | Python / Node 版本过旧 | 即使装上也不满足 Hermes 依赖 |

结论：**不要在一条走不通的路线上反复重试**。把「为什么不通」写进记录，然后换成原生 Windows 路径。

同时核实到：CHALLENGE.md 里「不支持原生 Windows」的说法已过时——官方现状提供原生 PowerShell 安装脚本。以官方文档现状为准，并实测验证。

---

## 2. 安装命令与真实输出

```powershell
# 官方原生 Windows 安装脚本（非交互、跳过浏览器与 computer-use）
install.ps1 -NonInteractive -SkipBrowser -SkipComputerUse
```

安装脚本收尾日志（自 `hermes_install_win2.log` 转写，原文见 `logs\install_verify_2026-11-29.txt`）：

```
[OK] prerequisites ok (git)
-> Installing the latest stable release (v0.23.5); -Channel main follows every commit
-> Cloning https://github.com/NousResearch/hermes-agent.git (main)
-> Fetching v0.23.5
-> Checking out v0.23.5
[OK] Hermes Agent cloned
-> downloading uv 0.13.5 (win32-x64)
-> Downloading Python 3.14
Installed Python 3.14.9 in 1m 39s
-> Installing dependencies (hash-verified via uv.lock)
✓ venv
[OK] dependencies installed
[OK] config prepared in C:\Users\lucky\AppData\Local\hermes
-> Building the hermes command and apps
[OK] app products and hermes command ready
-> Publishing the hermes command
C:\Users\lucky\AppData\Local\hermes\bin\hermes.exe
C:\Users\lucky\AppData\Local\hermes\bin\hermes-acp.exe
[OK] Hermes Agent install complete (pinned a428f5344f777ccafe389c79d5b09384abef1437). Run: hermes
```

### 版本与目录（真实）

| 项 | 值 |
|---|---|
| 版本 | `v0.23.5`，pinned `a428f5344f` |
| Python | 3.14.9（uv 0.13.5 自带） |
| 安装根目录 | `C:\Users\lucky\AppData\Local\hermes\` |
| 代码目录 | `...\hermes-agent` |
| 命令目录 | `...\bin\`（`hermes.exe` / `hermes-acp.exe`） |

---

## 3. 自检：`hermes --version` 与 `hermes doctor`

`hermes --version` 正常输出 v0.23.5。`hermes doctor` 逐条自检（✓ 通过 / ⚠ 待本人补，原文照录 37 条中的关键项）：

```
✓ No active security advisories
✓ No suspicious MCP stdio commands
✓ Python 3.14.9
✓ SQLite 3.53.1
✓ Runtime venv staged
✓ TLS platform trust store configured; default SSL context available
✓ OpenAI SDK / Rich / python-dotenv / ruamel.yaml / HTTPX / Croniter
⚠ python-telegram-bot (optional, not installed)
⚠ discord.py (optional, not installed)
✓ Dashboard web surface (imports cleanly)
✓ ~/AppData/Local/hermes/.env file exists
✓ API key or custom endpoint configured
✓ config.yaml exists
✓ Config version up to date (v54)
✓ No deprecated config keys or env vars
✓ SOUL.md exists (persona configured)
✓ cron/ sessions/ logs/ skills/ memories/ 目录齐全
⚠ Nous Portal / OpenAI Codex / MiniMax / xAI 未登录（非本挑战必需）
⚠ cache/pnpm/ 3.2 GB 且不在清理器范围内（已记录，后续清理）
```

**口径**：⚠ 项一条都没有删、没有粉饰。未登录的第三方 OAuth 与本次「装好 + 用起来」无关，如实标注为「非必需」。

---

## 4. 装完之后还差什么（当天就补上了）

安装只解决「能跑」。当天还缺两件事，都在 2026-11-30 补完：

1. **接上一个真实模型**：本机 `.env` 配 `GLM_API_KEY` / `GLM_BASE_URL`，provider `zai`、模型 `glm-4-flash`，见 `ruanyihan_C10H_配置说明.md`。
2. **跑出真实对话**：`hermes -z` 非交互真实问答、`hermes tools list` 工具集导出、`hermes chat --tui` 交互会话（Session 4841f172）三类证据，见 `ruanyihan_C10H_demo.md` 与 `logs\`。

---

## 5. 证据文件索引

| 证据 | 文件 |
|---|---|
| 安装与 doctor 全文 | `logs\install_verify_2026-11-29.txt` |
| 非交互真实问答（zai/glm-4-flash） | `logs\hermes_zai_realcall_2026-11-30.txt` |
| 工具集清单（18 tools / 38 skills） | `logs\hermes_tools_list_2026-11-30.txt` |
| 交互 TUI 会话 | `logs\hermes_tui_session_2026-11-30.txt` |
| TUI 截图 | `output_screenshots\C10H_Hermes_TUI_对话_glm4flash_2026-11-30.png` |

## 6. 一句话复盘

这次安装真正的收获不是「敲对了命令」，而是**环境适配的判断力**：先探测、留证据、判入口类型，再动手。移动作业（换机器/换系统）时这套顺序可以直接复用。
