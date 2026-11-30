# ruanyihan_C10H 安装配置指南

> 作者：阮依涵（ruanyihan）｜郑州西亚斯学院 数字技术产业学院 软件工程专业 2025 级
> 挑战：C10H 安装并驾驭 Hermes Agent
> 文档性质：**可照做的安装配置记录 + 踩坑清单**
> 编写日期：2026-11-01

---

## 0. 状态标注（先看这里，诚实原则）

本指南在一台 **Windows 原生**电脑上编写并实测。Hermes Agent 现版本同时提供 Linux/macOS/WSL2 的 bash 脚本与原生 Windows 的 PowerShell 脚本；**本机最终走通的是原生 Windows PowerShell 安装路径**。

| 环节 | 在本机（当前 Windows）的真实状态 |
|---|---|
| 编写本文档、调研官方文档、核实命令与机制 | ✅ **已真实完成** |
| 安装 Hermes 本体（原生 Windows PowerShell 脚本） | ✅ **已真实完成**：v0.23.5 / pinned a428f5344f，Python 3.14.9，命令落 `%LOCALAPPDATA%\hermes\bin` |
| `hermes --version` / `hermes doctor` 自检 | ✅ **已真实执行**：版本号正常输出；doctor 运行时、依赖、目录结构、内置工具集均 ✓，仅缺 API Key 类警告 |
| 接入 LLM Provider（本机已接智谱 zai / GLM） | ✅ **已真实完成**：Key 写入本机 `%LOCALAPPDATA%\hermes\.env` 的 `GLM_API_KEY` / `GLM_BASE_URL`（仅本机、未提交 git）；provider 用 `zai`，模型 `glm-4-flash`，端点 `https://open.bigmodel.cn/api/paas/v4` |
| 非交互单次问答 `hermes -z` 真实调用 | ✅ **已真实跑通**：五条 zai 真实调用记录见 `logs\hermes_zai_realcall_2026-11-30.txt`，模型真实返回 |
| 导出工具集清单 | ✅ **已真实完成**：非交互子命令 `hermes tools list` 已导出 22 个内置/插件 toolset 清单，见 `logs\hermes_tools_list_2026-11-30.txt`；无参交互 UI（`hermes tools`）与 `--summary` 仍需交互终端 |
| 交互终端跑 `hermes setup` → `hermes model` → 首次 TUI 对话 | ⏳ **仍需用户本人在交互终端执行**；`hermes model` / `hermes setup` 为交互命令，非交互管道无法运行 |
| 截图/录屏安装过程、交互 TUI 首次对话 | ⏳ **需要用户在交互终端补截图**；非交互 `hermes -z` 问答与 `tools list` 清单记录已留存，交互 TUI 截图未编造 |

> ⚠️ 本文档**不伪造**模型对话与后台数据。第 6 节是本机真实执行记录；其余"预期输出"为依据官方文档与脚本行为写出的期望值。安装自检转写见 `logs\install_verify_2026-11-29.txt`，智谱 zai 真实调用转写见 `logs\hermes_zai_realcall_2026-11-30.txt`。

---

## 1. Hermes Agent 是什么 / 架构 / 为什么需要它

### 1.1 一句话定义

Hermes Agent 是 **Nous Research** 出品的开源（MIT 协议）"自我进化型" AI Agent 平台。它不是聊天机器人，而是一个会**跨会话记忆你、自动把重复任务沉淀成技能、能定时自动干活、能在多个消息平台上替你工作**的数字分身。

- 官方仓库：https://github.com/NousResearch/hermes-agent
- 官方文档（中文）：https://hermes-agent.nousresearch.com/docs/zh-Hans/
- 技能标准：https://agentskills.io （兼容开放标准，技能可移植可分享）

### 1.2 为什么 C10H 要"拿"它来用

从零自己搭一个 Agent，要同时解决：记忆管理、工具调用、多平台接入、技能系统、定时调度——这是一堆基础设施脏活。Nous Research 已经把这些做完了（社区星标高、MIT 协议、有活跃文档）。C10H 的核心是**拿来主义 + 系统驾驭**：先学会用、学会排错、学会定制，而不是重复造轮子。

### 1.3 架构（来自官方文档与 CHALLENGE.md）

```
你（用户）
  │  CLI(TUI) / Telegram / Discord / Slack / WhatsApp / Signal …（20+ 平台）
  ▼
Gateway（统一消息网关，常驻后台，每 60 秒 tick 一次）
  │
  ▼
HERMES AGENT CORE
  ├─ LLM Provider：OpenRouter / Nous Portal / OpenAI / 任意兼容端点（模型无关）
  ├─ Memory 记忆系统：SQLite + FTS5 全文搜索、MEMORY.md、USER.md、LLM 摘要回忆
  ├─ Skills 技能系统：自动沉淀技能 + 手动技能，兼容 agentskills.io
  ├─ Tools 工具集：70+ 内置工具（文件、网络、搜索、代码执行、图像、TTS…）
  ├─ Cron 定时调度：自然语言描述即可，任务跨重启存活，投递到任意平台
  ├─ Terminal Backend：Local / Docker / SSH / Modal / Daytona（可远程/无服务器）
  └─ SOUL.md：人格定义（系统提示词第 1 槽位，决定它是谁、怎么说话）
```

**三个必须记住的机制点（Level 1 必答题答案）：**

1. **记忆存在哪？** 持久记忆落在 HERMES_HOME 目录下的 SQLite 数据库（带 FTS5 全文索引），外加 `MEMORY.md`（关键事实便签）和 `USER.md`（它对你的用户建模）。WSL/Linux 为 `~/.hermes/`，原生 Windows 为 `%LOCALAPPDATA%\hermes\`。会话内容被 LLM 摘要后跨会话召回。
2. **`SOUL.md` 是干什么的？** 它是 Agent 的**主要身份文件**，占据系统提示词的第 1 个槽位。定义它的语气、风格、行为准则。路径是 `<HERMES_HOME>/SOUL.md`（Windows：`%LOCALAPPDATA%\hermes\SOUL.md`；自定义主目录则是 `$HERMES_HOME/SOUL.md`）。它**只从 HERMES_HOME 加载**，不会从你启动它的当前目录加载，保证人格稳定。
3. **`hermes tools` 有多少工具？** 官方文档口径为 **70+ 内置工具**（CHALLENGE.md 写作时是 40+）。本机已用非交互 `hermes tools list` 导出：共 **22 个 toolset**（21 个内置 + 1 个插件），其中 17 个启用、7 个禁用，逐项见 `logs\hermes_tools_list_2026-11-30.txt`；注意 toolset 是工具分组，一个 toolset 下可含多个具体工具，官方"70+"指具体工具数。

---

## 2. 安装前准备

### 2.1 环境要求（官方前置条件）

| 条件 | 要求 | 本机现状 |
|---|---|---|
| 操作系统 | Linux / macOS / WSL2，或 **原生 Windows（PowerShell）** | 本机为 Windows 原生，已用 PowerShell 脚本实测跑通 |
| Python | **3.14（>=3.14,<3.15）**；安装脚本经 uv 自举，不依赖系统全局 Python | 脚本自举安装了 Python 3.14.9（本机全局 Python 3.13.16 仅作参考） |
| Node.js / pnpm / ripgrep / FFmpeg | 需要，安装脚本自动下载到 `%LOCALAPPDATA%\hermes\tools` | 已由脚本自动就位 |
| LLM API Key | 至少一个 | 需自行申请，见 2.4 |
| 网络 | 能访问 GitHub 与脚本下载源 | 本机 GitHub 可达；国内网络若超时见 5.2 |

> 📌 **环境实测结论**：早期资料（CHALLENGE.md）写"不支持原生 Windows"，但 2026-11 核实官方已提供原生 Windows 的 `install.ps1`。本机 WSL 的 `Ubuntu` 发行版磁盘挂载被拒（ACL 缺虚拟机账户 ACE，非提权无法修复），另一可启动发行版为旧版容器（Python 3.8 / Node 10，不满足 3.14 要求），因此最终采用原生 Windows PowerShell 路径并实测成功。WSL2/bash 路径保留在 2.2 作为备选。

### 2.2 在 Windows 上启用 WSL2（备选路径，完整分步）

> 这是 **WSL2/bash 备选安装路径**；本机已走通原生 Windows PowerShell 路径（见第 3 节 Step 1-Win），不需要先做本节。仅当你想在 WSL 里跑 Hermes 时才按本节操作。
> 本节需要**管理员权限的 PowerShell**，且最后要**重启电脑**，属于系统级改动。

**第 1 步：以管理员身份打开 PowerShell**
- 开始菜单搜 "PowerShell" → 右键 → "以管理员身份运行"。

**第 2 步：一键安装 WSL + 默认 Ubuntu**
```powershell
wsl --install
```
- 这条命令会自动：启用"虚拟机平台"和"适用于 Linux 的 Windows 子系统"两个 Windows 功能 → 下载内核 → 把默认发行版设为 Ubuntu。

**第 3 步：重启电脑**（命令行会提示你重启）。

**第 4 步：重启后**会自动弹出 Ubuntu 窗口，让你设置一个 Linux 用户名和密码（这个密码是 sudo 用的，记牢）。

**第 5 步：验证 WSL2 就绪**（重启后再开一个普通 PowerShell）：
```powershell
wsl --status
wsl -l -v
```
- 预期：`wsl -l -v` 里能看到 `Ubuntu` 且 `STATE` 为 `Running`、`VERSION` 为 `2`。
- 如果你这一步之前的报错就是本文档第 6 节记录的"未安装 WSL"，跑完上面流程后它会变成正常状态。

**手动开关功能的兜底做法**（如果 `wsl --install` 因组策略/公司电脑失败）：
1. 控制面板 → 程序 → 启用或关闭 Windows 功能 → 勾选：
   - ☑ 适用于 Linux 的 Windows 子系统
   - ☑ 虚拟机平台
2. 确定后重启，再执行 `wsl --install -d Ubuntu`。

> 硬件要求：需要 CPU 支持虚拟化（Intel VT-x / AMD-V）。进 BIOS 确认虚拟化已开。若 `wsl --install` 报"虚拟化未启用"，就是这个问题。

### 2.3 进入 WSL 环境（备选路径）

> 仅走 WSL2/bash 备选安装时才需要本节；原生 Windows 路径可跳过。

装好后，在 PowerShell 里输入：
```powershell
wsl
```
就进入了 Ubuntu 的 bash 终端（提示符变成 `你的用户名@机器名:~$`）。备选 bash 安装命令在这个 WSL 的 bash 里跑；原生 Windows 路径则在 PowerShell 里跑 Step 1-Win。

### 2.4 获取 LLM API Key（推荐 OpenRouter）

1. 打开 https://openrouter.ai → 注册/登录。
2. 右上角 → Keys → Create Key，复制那串 `sk-or-v1-...`。
3. OpenRouter 一个 Key 可调用 200+ 模型，有免费额度模型（如 `:free` 后缀的），学生起步零成本。
4. （备选）Nous Portal：https://portal.nousresearch.com ，Hermes 原生兼容；OpenAI：https://platform.openai.com 。
5. （本机已采用）智谱 GLM（zai provider，国内直连）：在 https://open.bigmodel.cn 申请 API Key，写入本机 `%LOCALAPPDATA%\hermes\.env`：
   ```
   GLM_API_KEY=<你的智谱 Key>
   GLM_BASE_URL=https://open.bigmodel.cn/api/paas/v4
   ```
   单次调用用 `hermes -z "提问" --provider zai -m glm-4-flash --cli`；交互终端里 `hermes model` 选 zai / glm-4-flash 即可。
6. 把 Key 存好（不要提交进 git，不要写进本文档；`.env` 已被主仓库 `.gitignore` 排除）。

---

## 3. 完整安装配置分步记录

> 本机实测走的是 **Step 1-Win（原生 Windows PowerShell）**；Step 1-WSL 为备选 bash 路径。带"预期"字样的输出为依据官方文档的期望值，本机真实结果见第 6 节。

### Step 1-Win：原生 Windows 一键安装（本机实测路径）

在普通 PowerShell（无需管理员）里执行官方脚本：
```powershell
iex (irm https://hermes-agent.nousresearch.com/install.ps1)
```
非交互 / 跳过浏览器与电脑操作驱动的等价参数（本机实测所用）：
```powershell
& "$env:TEMP\hermes_install.ps1" -NonInteractive -SkipBrowser -SkipComputerUse
```

**它会自动做的事**：下载便携 git → 用 uv 自举 Python 3.14 → 克隆仓库到 `%LOCALAPPDATA%\hermes\hermes-agent` → 按 `uv.lock` 装 Python 依赖 → 下载 Node/pnpm/ripgrep/FFmpeg → 构建 TUI 与 Web UI → 把 `hermes.exe` / `hermes-acp.exe` 发布到 `%LOCALAPPDATA%\hermes\bin`，并把该目录加入用户 PATH。

**本机真实收尾**（转写自日志，详见 `logs\install_verify_2026-11-29.txt`）：
```
[OK] dependencies installed
[OK] config prepared in C:\Users\lucky\AppData\Local\hermes
[OK] app products and hermes command ready
[OK] hermes command installed at C:\Users\lucky\AppData\Local\hermes\bin
[OK] Hermes Agent install complete (pinned a428f5344f777ccafe389c79d5b09384abef1437). Run: hermes
```

### Step 1-WSL：备选 bash 路径（WSL2 / Linux / macOS）
```bash
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
```
（等价的 GitHub 原始脚本：`curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash`）

**它会自动做的事**：安装 uv 包管理器 → 自举 Python 3.14 → 克隆仓库到 `~/.hermes/hermes-agent` → 装依赖，不需要 sudo。

**预期**：脚本跑完打印一行 installation complete，并提示把某行 `export PATH=...` 加到 shell 配置。

### Step 2：让 hermes 命令生效

Windows：脚本已把 `%LOCALAPPDATA%\hermes\bin` 写入用户 PATH，**新开一个终端**即可直接用 `hermes`；当前已打开的会话可手动刷新：
```powershell
$env:Path = [Environment]::GetEnvironmentVariable('Path','User') + ';' + [Environment]::GetEnvironmentVariable('Path','Machine')
```

WSL/bash 备选：
```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

### Step 3：验证安装
```bash
hermes --version
```
**预期**：打印版本号。打不出版本号 = PATH 没配对（见 5.1）。

### Step 4：初始配置向导（需交互终端）
```
hermes setup
```
向导会问你：选 LLM provider、填 API Key、选 Terminal Backend（学生起步选 **Local**）、是否接入消息平台（可先跳过，后面 `hermes gateway setup` 再配）。

### Step 5：配置 LLM（需交互终端）
```
hermes model
```
- 选 OpenRouter → 粘贴 Step 2.4 的 `sk-or-v1-...` → 选一个起步模型（如某个 `:free` 模型或便宜的中档模型）。

### Step 6：看一眼装了多少工具

非交互导出清单（本机已跑通）：
```
hermes tools list
```
**预期**：逐行列出内置/插件 toolset 及其启用状态。本机导出 22 个 toolset（17 启用 / 7 禁用），见 `logs\hermes_tools_list_2026-11-30.txt`。

交互配置 UI（需交互终端）：
```
hermes tools
```
无参 `hermes tools` 打开交互配置界面，`--summary` 也需交互终端；非交互管道/子进程会报"requires an interactive terminal"。`tools list` 子命令不受此限。

### Step 7：第一次 CLI 对话
```bash
hermes
```
进入交互界面后，别只说 hello，给它一个真任务，例如：
```
帮我把这学期软件工程专业课的待办列成一个清单，并设一个每天晚上 9 点的复习提醒。
```
常用斜杠命令：
- `/new` 开新对话
- `/model` 切模型
- `/skills` 看已装技能
- `/personality` 切人格
- `/usage` 看用量

**Level 1 验收**：能和 Hermes 完成一段有实质内容的对话 = Bronze 到手。截图留存。

---

## 4. 验证是否装好（验收清单）

| 命令 | 本机状态（2026-11-29） |
|---|---|
| `hermes --version` | ✅ 已通过：v0.23.5 / Python 3.14.9（见 6.3） |
| `hermes doctor` | ✅ 已通过：运行时/依赖/目录/内置工具集 ✓（见 6.4） |
| `hermes -z "<提问>" --provider zai -m glm-4-flash --cli` | ✅ 已通过：非交互单次问答真实连通（见 `logs\hermes_zai_realcall_2026-11-30.txt`） |
| `hermes tools list` | ✅ 已通过：非交互导出 22 个 toolset 清单（见 `logs\hermes_tools_list_2026-11-30.txt`）；无参交互 UI 仍需终端 |
| `hermes` 交互 TUI 对话 | ⏳ 待本人在交互终端跑通并截图 |

补三个 Level 1 必答题的答案：
1. 记忆存哪：HERMES_HOME 下 SQLite(+FTS5) 数据库 + MEMORY.md + USER.md。WSL/Linux 为 `~/.hermes/`，原生 Windows 为 `%LOCALAPPDATA%\hermes\`。
2. SOUL.md 作用：Agent 身份/人格文件，系统提示词第 1 槽位，路径 `<HERMES_HOME>/SOUL.md`（Windows：`%LOCALAPPDATA%\hermes\SOUL.md`）。
3. 工具数量：本机 `hermes tools list` 实导 22 个 toolset（17 启用 / 7 禁用，见 `logs\hermes_tools_list_2026-11-30.txt`）；官方"70+"指 toolset 下的具体工具数。

---

## 5. 常见报错与解决办法（踩坑清单）

### 5.1 `hermes: command not found` / 找不到命令
- 原因：安装脚本加的 PATH 没生效。
- Windows 解决：新开一个终端让用户 PATH 生效；或当前会话刷新 `$env:Path = [Environment]::GetEnvironmentVariable('Path','User') + ';' + [Environment]::GetEnvironmentVariable('Path','Machine')`；也可直接用全路径 `%LOCALAPPDATA%\hermes\bin\hermes.exe --version` 验证。
- WSL/bash 解决：确认 `~/.bashrc` 里有 `export PATH="$HOME/.local/bin:$PATH"`，然后 `source ~/.bashrc`；或全路径 `~/.local/bin/hermes --version`。

### 5.2 国内网络：curl 下载 GitHub 超时 / clone 失败
- 原因：GitHub raw、clone 在国内直连不稳。
- 解决（任选）：
  - 给终端挂代理：`export https_proxy=http://127.0.0.1:7890 http_proxy=http://127.0.0.1:7890`（端口按你本机代理改），再重跑安装脚本。
  - 或用 GitHub 镜像 / 手动 clone 后在本地跑脚本。
- 注意：WSL2 里的网络默认和 Windows 宿主机分离，Windows 上开的代理要在 WSL 里用宿主机 IP 才通。

### 5.3 `wsl --install` 报"虚拟化未启用"
- 进 BIOS 打开 CPU 虚拟化（Intel VT-x / AMD-V）。
- 或在 Windows 功能里确认"虚拟机平台"已勾选并重启。

### 5.4 WSL 里 sudo / apt 慢
- 换 Ubuntu 国内镜像源（清华/阿里），这是常规 Linux 操作，与 Hermes 无关。

### 5.5 API Key 填了但模型报 401/402
- 401 = Key 错或没复制全（OpenRouter Key 以 `sk-or-v1-` 开头）。
- 402 = 余额不足，换 `:free` 后缀的免费模型先跑通。

### 5.6 想接 Telegram 但连不上 bot
- Telegram 国内需代理；`hermes gateway setup` 里填 BotFather 给的 token，网关要保持运行（gateway daemon）。

---

## 6. 本机真实验证记录（证据，非伪造）

以下命令是**在当前这台 Windows 上真实执行**的结果；完整逐条转写见 `logs\install_verify_2026-11-29.txt`。

**6.1 早期环境探测：全局 Python 版本**
```powershell
PS> python --version
Python 3.13.16
```
结论：本机 Windows 侧全局 Python 为 3.13.16，仅作参考；Hermes 由安装脚本经 uv 自举了独立的 Python 3.14.9，不依赖这个全局版本。

**6.2 早期环境探测：WSL 状态**
```powershell
PS> wsl --status
```
返回退出码 **50**，提示"未安装用于 Linux 的 Windows 子系统"。现有 `Ubuntu` 发行版磁盘挂载被拒（E_ACCESSDENIED，ACL 缺 Hyper-V 虚拟机账户 ACE，非提权无法修复）；可启动的 `ubuntu_nearlink` 为旧版容器（Python 3.8 / Node 10，不满足 3.14 要求）。结论：WSL 路线在当前会话不可用，故采用原生 Windows PowerShell 路径。

**6.3 原生安装结果：`hermes --version`（真实输出）**
```
Hermes Agent v0.23.5 (2026.9.24) · stable · local a428f5344f77
Install directory: C:\Users\lucky\AppData\Local\hermes\hermes-agent
Install method: git
Python: 3.14.9
OpenAI SDK: 2.54.0
Up to date
```

**6.4 环境自检：`hermes doctor`（真实输出摘要）**
- Python 环境：✓ Python 3.14.9、✓ SQLite 3.53.1、✓ 运行 venv 已就位并在本进程激活。
- 必需包：✓ OpenAI SDK、✓ Rich、✓ python-dotenv、✓ ruamel.yaml、✓ HTTPX、✓ Croniter；python-telegram-bot / discord.py 为可选未装。
- 配置：✓ `.env`、✓ `config.yaml`(v54)、✓ `SOUL.md`；无废弃配置键。
- 目录：✓ cron / sessions / logs / skills / memories 目录均在且 cron 可写。
- 外部工具：✓ git、✓ ripgrep、✓ Node.js；⚠ Docker/Podman、⚠ Chromium 未装（可选）。
- 内置工具：✓ browser、browser-use、catalog、clarify、code_execution、connections、cronjob、delegation、desktop_ui、file、memory、onboarding、project、session_search、skills、terminal、todo、tts、kanban、web search、web extract。
- 待办（doctor 当时结论，2026-11-29）：跑 `hermes setup` 配置缺失的 API Key 以解锁全工具；OpenRouter 未配置，DeepSeek 连通性 ✓。（2026-11-30 阶段 9 已补智谱 zai Key 并真实调用，见 6.5。）
- 非交互可完成：`hermes tools list` 已导出工具集清单（见 6.6）；仍需交互终端：无参 `hermes tools` 配置 UI、`hermes model`、`hermes setup`，管道调用会报错。

**6.5 智谱 GLM（zai）真实调用：`hermes -z` 非交互问答（2026-11-30）**

本机在 Hermes 原生 `zai` provider 上接入智谱 GLM，端点 `https://open.bigmodel.cn/api/paas/v4`，模型 `glm-4-flash`；Key 存本机 `.env`（不入库）。五条真实调用原始转写见 `logs\hermes_zai_realcall_2026-11-30.txt`，摘要：

| # | 提问 | 真实返回 | 说明 |
|---|---|---|---|
| 1 | 1+1等于几 | 1+1等于2。 | 进程环境变量注入 Key，链路首次连通 |
| 2 | SOUL.md 是做什么的 | （模型答成"定义技能行为结构"） | 概念回答有误，正确定义见 1.3；本条仅证明链路可返回内容 |
| 3 | 1+1等于几，只回数字 | 2 | 从本机 `.env` 读 Key，验证持久配置生效 |
| 4 | 一句中译英 | First, read the entire text and mark the difficult points… | 翻译任务链路真实跑通，译文自然 |
| 5 | 课设四步清单 | 设计页面布局 / 编写HTML结构 / 添加CSS样式 / 测试与调试 | 规划类任务跑通；第 3 步字数略超约束，小瑕疵未美化 |

口径：以上为 `hermes -z` 非交互单次问答的真实记录；第 2 条概念错题、第 5 条字数瑕疵已如实标注，未美化。交互 TUI 首次实质对话仍待本人在交互终端完成。

**6.6 工具集清单：`hermes tools list`（2026-11-30，非交互导出）**

本机用非交互子命令 `hermes tools list` 导出全部 toolset：共 **22 个**（21 内置 + 1 插件），**17 个启用**、7 个禁用。启用项含 web、browser、terminal、file、code_execution、vision、image_gen、tts、skills、todo、memory、session_search、connections、clarify、delegation、cronjob、computer_use；禁用项含 video、video_gen、x_search、stt、kanban、context_engine、a2a。逐项原始输出见 `logs\hermes_tools_list_2026-11-30.txt`。

---

## 7. 接下来需要你（阮依涵）在真实环境补的东西

1. 智谱 zai Key 已在本机 `.env` 配好（见 2.4 / 6.5）；如需换 OpenRouter / DeepSeek，再按 2.4 申请。
2. 在**自己的交互终端**跑 `hermes model` 选 zai / glm-4-flash → 进入 `hermes` 完成首次有实质内容的对话，**截图/录屏**（CHALLENGE.md 要求的安装记录 + demo）。
3. 工具集清单已由 `hermes tools list` 非交互导出（见 6.6）；剩余只需把首次 TUI 对话截图补进本目录，命名 `ruanyihan_C10H_安装记录.md` / demo 截图。
4. 按需 `hermes pm install chromium` 补浏览器工具；再接 Telegram/Discord、配双模型对比（进阶）。
5. 把 SOUL.md（见《SOUL定制》）、自定义技能（见《自定义技能》）、cron（见《cron示例》）真正写进 `~/AppData/Local/hermes/` 对应位置并跑一周。
