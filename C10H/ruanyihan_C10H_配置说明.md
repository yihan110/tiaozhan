# 阮依涵_C10H_配置说明（本机 Hermes 实际配置口径）

> 对应安装记录：`ruanyihan_C10H_安装记录.md`
> 本文件只讲**我本机真实生效的配置项与取值**；更长的原理/教程式说明见 `ruanyihan_C10H_安装配置指南.md`。
> 安全口径：**API Key 只存在本机 `.env`，不进 git、不写进任何交付文档**（本文只写变量名与端点）。

---

## 1. 配置根目录与目录职责

根目录：`C:\Users\lucky\AppData\Local\hermes\`

| 路径 | 作用 | 本机状态 |
|---|---|---|
| `.env` | 密钥与端点（模型凭证） | ✓ 已建，仅本机 |
| `config.yaml` | 主配置（provider/模型/工具集/策略） | ✓ 存在，**config v54** |
| `SOUL.md` | 身份/人格定义（系统提示词第 1 槽位） | ✓ 已定制 |
| `skills\` | 技能目录 | ✓ 38 个技能可见 |
| `memories\` | 长期记忆存储 | ✓ 可读写 |
| `sessions\` | 会话历史 | ✓ 有本次会话 |
| `cron\` | 定时任务存储 | ✓ 可写 |
| `logs\` | 运行日志 | ✓ |
| `bin\` | `hermes.exe` / `hermes-acp.exe` | ✓ |

---

## 2. 模型接入：provider `zai` + `glm-4-flash`

本机没有走需要浏览器 OAuth 的官方 Provider，直接用**国产 OpenAI 兼容端点**，理由是：免浏览器登录、额度低门槛、链路可自查。

`.env` 中的键（值不落文档）：

```
GLM_API_KEY=<本机智谱 Key，未提交 git>
GLM_BASE_URL=https://open.bigmodel.cn/api/paas/v4
```

调用口径：

```powershell
hermes -z "<问题>" --provider zai -m glm-4-flash --cli
```

| 配置项 | 取值 |
|---|---|
| provider | `zai` |
| model | `glm-4-flash` |
| 端点 | `https://open.bigmodel.cn/api/paas/v4`（OpenAI 兼容） |
| 凭证读取方式 | 从 `%LOCALAPPDATA%\hermes\.env` 自动加载（无需每次注入环境变量） |

`hermes doctor` 对应条目真实状态：`✓ API key or custom endpoint configured`、`✓ .env file exists`、`✓ Config version up to date (v54)`、`✓ No deprecated config keys or env vars`。

---

## 3. 工具集：默认开关是我自己调的

`hermes tools list` 导出（原文 `logs\hermes_tools_list_2026-11-30.txt`），**共 18 项**：

| 状态 | 工具集 | 我的取舍理由 |
|---|---|---|
| ✓ enabled | web / browser / terminal / file / code_execution | 干活主链路，全开 |
| ✓ enabled | vision / image_gen / tts | 读图、出图、朗读，低成本高收益 |
| ✓ enabled | skills / todo / memory / session_search / connections / clarify | 记忆与自我检索，是本挑战「驾驭」的核心 |
| ✗ disabled | video / video_gen / stt / x_search / kanban / context_engine | 本机无对应额度或暂时用不上，**关掉省上下文与误调用** |

一句判断：**工具不是越多越好，开着的每一个都要能说出用途**；关闭项写清原因，避免「全开但不会用」。

---

## 4. 人格与技能

- **SOUL.md**：改写为本次挑战需要的口径（学生身份 + 中文优先 + 先给结论）。定制内容见 `ruanyihan_C10H_SOUL定制.md`。
- **skills**：运行期可见 38 个；我自己落了一个示例技能 `skills\study\exam-ocr-cleanup\SKILL.md`（考卷 OCR 清洗），用于验证「技能可被识别并加载」。设计见 `ruanyihan_C10H_自定义技能.md`。
- **cron**：示例见 `ruanyihan_C10H_cron示例.md`；`doctor` 显示 `✓ cron store is writable`，尚未长期挂起（如实说明）。

---

## 5. 已知项与处置（不粉饰）

| 项 | 状态 | 处置 |
|---|---|---|
| Telegram / Discord 集成 | ⚠ 未装（可选依赖） | 本挑战不需要，保持不装 |
| Nous Portal / Codex / MiniMax / xAI OAuth | ⚠ 未登录 | 不需要，不折腾 |
| `cache\pnpm\` 占 3.2 GB 且不在清理器范围 | ⚠ 已记录 | 后续手动清理，防长期占盘 |
| `hermes tools` 无参交互 UI / `--summary` | 需交互终端，自动化管道不可用 | 改用 `hermes tools list` 子命令导出（可脚本化） |

---

## 6. 复现这份配置的最短路径

```powershell
# 1) 装（见安装记录）
install.ps1 -NonInteractive -SkipBrowser -SkipComputerUse
# 2) 写 .env：GLM_API_KEY / GLM_BASE_URL
# 3) 自检
hermes --version ; hermes doctor
# 4) 验真：非交互问答 + 工具清单
hermes -z "1+1等于几？只回数字。" --provider zai -m glm-4-flash --cli
hermes tools list
```
