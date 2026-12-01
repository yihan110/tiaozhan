# 阮依涵_C10H_demo（Hermes 实际跑起来的三段真实演示）

> 本文件是 **demo 记录 + 复现脚本说明**，所有输出均为本机真实执行结果（原文见 `logs\`，截图见 `output_screenshots\`）。
> 环境：Windows 原生 · Hermes v0.23.5 · Python 3.14.9 · provider `zai` · model `glm-4-flash`

---

## 演示 0：进入 Hermes（交互 TUI）

```powershell
hermes chat --tui
```

- 会话 ID：`4841f172`
- 启动后可见：**18 个工具集 / 38 个技能**已加载，SOUL.md 人格生效
- 截图：`output_screenshots\C10H_Hermes_TUI_对话_glm4flash_2026-11-30.png`
- 会话转录：`logs\hermes_tui_session_2026-11-30.txt`

TUI 截图里能直接看到的三件事：① 人格问候用的是我 SOUL.md 的口径；② 工具栏列出已启用工具；③ 我提问后模型在终端内流式作答。

---

## 演示 1：非交互单轮问答（证明链路 + 模型真实应答）

```powershell
hermes -z "1+1等于几？只回数字。" --provider zai -m glm-4-flash --cli
```

真实返回：

```
2
```

再看一个真实任务型调用（翻译）：

```powershell
hermes -z "把这句中文译成自然的英文：先通读全文标出难点，再分段交给 AI 初译。" --provider zai -m glm-4-flash --cli
```

真实返回：

```
First, read the entire text and mark the difficult points, then divide it into sections for AI initial translation.
```

**口径**：这一条能证明「端点通、Key 生效、模型在干活」，但不能证明「模型答得对」。所以下面这条失败的也照样留着。

### 反例（真实存在，不删）

```powershell
hermes -z "用中文一句话回答：Hermes 里的 SOUL.md 是用来做什么的？" ...
```

真实返回：「SOUL.md 用于定义技能（skill）的行为和结构。」——**答错了**。正确作用是身份/人格定义（系统提示词第 1 槽位）。
这条留在 `logs\hermes_zai_realcall_2026-11-30.txt` 里并标注口径，用途是说明：**小模型链路通了 ≠ 结论可信，关键概念要自己核**。

---

## 演示 2：工具集与技能清点（证明「驾驭」，不是「装上」）

```powershell
hermes tools list
```

真实输出（节选，全文见 `logs\hermes_tools_list_2026-11-30.txt`）：

```
✓ enabled  web            🔍 Web Search & Scraping
✓ enabled  browser        🌐 Browser Automation
✓ enabled  terminal       💻 Terminal & Processes
✓ enabled  file           📁 File Operations
✓ enabled  code_execution ⚡ Code Execution
✓ enabled  vision         👁️ Vision / Image Analysis
✓ enabled  memory         💾 Memory
✓ enabled  skills         📚 Skills
✓ enabled  todo           📋 Task Planning
✓ enabled  session_search 🔎 Session Search
✗ disabled video / video_gen / stt / x_search / kanban / context_engine
```

判断过程写在这里：**开着的 12 项都能说出用途；关掉的 6 项都能说出为什么关**（无额度 / 用不上 / 省上下文）。这才是「驾驭」的可检验形态。

---

## 演示 3：自定义技能被加载（自己写的一个）

| 项 | 内容 |
|---|---|
| 技能 | `skills\study\exam-ocr-cleanup\SKILL.md` |
| 作用 | 考卷/作业扫描件 OCR 后的文本清洗（去页眉页脚、合并断行、规范题号） |
| 验证 | 启动后在 38 个技能中可见并可被调用 |
| 设计说明 | `ruanyihan_C10H_自定义技能.md` |

---

## 复现脚本（可直接跑）

保存为 `demo_c10h.ps1`，在装好并配好 `.env` 的机器上执行：

```powershell
$ErrorActionPreference = "Continue"
Write-Host "== 1. 版本 ==" ; hermes --version
Write-Host "== 2. 自检 ==" ; hermes doctor
Write-Host "== 3. 真实单轮问答 ==" ; hermes -z "1+1等于几？只回数字。" --provider zai -m glm-4-flash --cli
Write-Host "== 4. 工具集清点 ==" ; hermes tools list
Write-Host "== 5. 交互 TUI（人工观察，退出 Ctrl+C） ==" ; hermes chat --tui
```

预期：1) 打印 v0.23.5；2) doctor 全 ✓ 为主，可选依赖 ⚠；3) 返回 `2`；4) 列出 18 项工具集；5) 进入对话界面。

---

## 证据清单

| 演示 | 证据文件 |
|---|---|
| TUI 会话 | `logs\hermes_tui_session_2026-11-30.txt` + `output_screenshots\C10H_Hermes_TUI_对话_glm4flash_2026-11-30.png` |
| 非交互真实调用（含反例） | `logs\hermes_zai_realcall_2026-11-30.txt` |
| 工具集导出 | `logs\hermes_tools_list_2026-11-30.txt` |
| 安装与 doctor | `logs\install_verify_2026-11-29.txt` |
