# C4D Agent 技能说明（本地大模型驱动的 Agent 技能）

> 提交人：阮依涵（2025140020206）｜更新日期：2026-12-01
> 一句话：在本机用 Ollama 跑 Gemma 4（`gemma4:e2b`）作为推理后端，驱动一个带四层记忆、可插拔技能、可离线降级的个人 Agent；技能以 `SKILL.md` + Python 实现两层落地。

## 一、Agent 主体

| 组件 | 文件 | 作用 |
|------|------|------|
| Agent 主循环 | `agent/local_agent.py` | 读取用户输入 → 检索记忆 → 路由技能 → 调用后端（Ollama / 规则降级）→ 写回记忆 |
| 记忆存储 | `agent/memory_store.py` | L1 原始轮次、L2 情景、L3 技能使用、L4 身份画像四层读写与召回 |
| 技能注册 | `agent/skills/builtin_skills.py` | 技能发现、参数校验、调用与使用计数 |
| 地图生成钩子 | `agent/gen_map.py` | 把结构化地点数据渲染为交互地图（当前待接入模型输出） |
| 环境自检 | `agent/doctor_short.py` | 检查后端可达性、模型名、设备与吞吐 |
| 证据采集 | `agent/capture_evidence.ps1`、`agent/show_evidence_console.ps1` | 运行留痕与终端证据展示 |

## 二、已落地技能（2 个）

### 1. `note_triage`（笔记分诊）
- 技能文件：`agent/skills/note_triage/SKILL.md`
- 能力：把杂乱的待办/随手记按"今天必做 / 本周 / 归档 / 丢弃"四档归类，输出带理由的分组结果。
- 触发方式：用户输入含"整理笔记""分诊""这些待办"等意图时由路由器命中。

### 2. `study_card`（学习卡片生成）
- 技能文件：`agent/skills/study_card/SKILL.md`
- 能力：把一段材料压缩成"问题—答案—易错点"三行的复习卡片，可直接进 Anki 或纸质卡片。
- 触发方式：输入含"做卡片""复习""考点"等意图时命中。

两个技能都遵循同一契约：`SKILL.md` 写触发条件、输入输出与失败处理；Python 侧提供可调用函数；调用记录写入 `memory/L3_skills/skill_usage.jsonl`，供后续统计技能使用频次。

## 三、推理后端与真机取证

- 后端：Ollama `0.40.19`，模型 `gemma4:e2b`（ID `b37049369adf`，4.6 GB），接口 `http://127.0.0.1:11434`。
- 设备：13th Gen Intel Core i5-13420H / Intel UHD Graphics / 23.7 GB 内存。
- 实测吞吐：19.7–23.6 tok/s（CPU 推理）。
- 证据文件：`logs/ollama_evidence_2026-11-30.txt`、`output_screenshots/C4D_本地Ollama运行证据_gemma4e2b.png`、`output_screenshots/device_ollama.txt`。
- 运行日志：`logs/demo_run_final_console.txt`、`logs/turns.jsonl`（累计 16 轮真实交互）。

## 四、当前边界（如实声明）

1. 模型为题目指定系列内的 Gemma 4 小参数版本（`e2b`），在本机 CPU 上跑通，速度与质量受硬件限制。
2. 交互地图 `阮依涵_C4D_map.html` 目前为静态骨架，6 个标记点为人工预置示例；"模型生成结构化地点 JSON"这一环尚未接通，`gen_map.py` 为预留钩子。
3. 早期尝试的 `llama-cpp-python` 在本机 Python 3.13/3.10 下无 Windows 预编译 wheel，且缺 cmake/MSVC，故改用 Ollama 后端；该结论记录于 `阮依涵_C4D_AAR.md`。
4. 模型权重、Ollama 安装包与缓存均未入库（已在 `.gitignore` 排除），仓库只保留代码、日志与截图证据。
