# 阮依涵_C4D_提交说明

> 提交人：阮依涵（郑州西亚斯学院 软件工程 2025 级）
> 挑战：C4D 本地大模型 Agent 技能（Local LLM Agent）
> 状态：**部分完成 / 有阻塞**——本地 Agent 骨架、记忆分层、两个内置技能与真实推理日志已落地；交互式地图、运行截图、当前环境依赖未补齐（详见《阮依涵_C4D_AAR.md》欠账表）。

## 一、本机环境（实测）

| 项 | 实测值 |
|----|--------|
| CPU | 13th Gen Intel Core i5-13420H |
| 内存 | 23.7 GB |
| 显卡 | Intel UHD Graphics 集显（无独立 GPU） |
| 系统 | Windows 11 家庭版 中文版 |
| Python | 3.13.18（当前解释器） |

## 二、已落地产物

| 路径 | 作用 |
|------|------|
| `agent/local_agent.py` | 主程序：后端探测、提示词组装、工具调用解析、退化兜底、CLI（doctor/chat/demo/skill） |
| `agent/memory_store.py` | 四层记忆存储 L1_raw / L2_episodes / L3_skills / L4_identity，关键词 + 时间衰减检索，零向量依赖 |
| `agent/skills/builtin_skills.py` | 两个纯 Python 技能：`note_triage`（笔记分拣）、`study_card`（记忆卡片），可脱离模型单测 |
| `agent/skills/note_triage/SKILL.md`、`study_card/SKILL.md` | 技能说明 |
| `logs/turns.jsonl` | 16 轮真实对话/调用记录（含模型原始输出、路由、最终回答） |
| `logs/demo_run_final_console.txt` | 四轮演示控制台输出 |
| `memory/` | 各层记忆持久化 jsonl / json |
| `agent/gen_map.py` | 地图生成脚本：读 `map_data.json` 渲染 Leaflet 交互式 HTML，预留本地模型结构化输出钩子 `build_locations_from_model()` |
| `agent/map_data.json` | 预置示例地点数据（6 个标记点，含数据来源与口径说明） |
| `阮依涵_C4D_map.html` | 交互式地图（可缩放、可点击标记）；当前坐标为人工预置示例，待模型后端接通后替换 |
| `runtime/models/` | 本地权重目录（`.gguf` 已被 `.gitignore` 排除，不纳入版本库） |

### 本轮代码补强（2026-11-30 复跑）

- **记忆召回合并 L1**：`recall()` 此前只检索 L2 事件摘要，现合并 L1 原始轮次，统一返回 `{ts, summary, source, score}`，"刚才/之前做了什么"类问句可命中原始记录。
- **告别语专门路由**：`rule_route()` 与规则后端前置识别"再见/先到这里/结束对话"等告别意图，走 `goodbye` 分支，不再误调分拣/卡片技能。
- **stats 指标增强**：`memory_store.stats()` 新增技能调用分布 `skill_distribution` 与最后活跃时间 `last_active`。
- **回忆问句防误路由**：规则后端同样前置排除"刚才/之前/我让你"等回忆问句，避免在模型未出合法 JSON 时把回忆问题当成技能请求。

## 三、模型与后端说明（如实标注）

- **2026-11-30 已在本机用 Ollama 跑通题目指定的 Gemma 4 家族**：Ollama 0.40.19 监听 `127.0.0.1:11434`，拉取 `gemma4:e2b`（4.6GB，ID `b37049369adf`）；`doctor` 探测 `selected=ollama`、`model=gemma4:e2b`；纯 CPU（i5-13420H 集显）本地推理，生成速度约 **19.7–23.6 tok/s**，多轮切题中文回答已落日志。证据：`logs/ollama_evidence_2026-11-30.txt`、`output_screenshots/`。
- 后端做成可插拔：`llama_cpp`（llama.cpp Python 绑定，纯 CPU）→ `ollama`（本地 Ollama 服务，原生 `/api/generate`，纯标准库，默认标签 `gemma4:e2b`，可用 `OLLAMA_MODEL` / `OLLAMA_HOST` 覆盖）→ 都不可用时退化为 `rule_based`（关键词规则路由），程序不崩、日志记录退化原因。
- 历史记录：早先流程验证用过 `qwen2.5-0.5b-instruct-q4_k_m.gguf`（0.5B）作流程跑通样例；当前以 Gemma4 e2b 为准。`llama-cpp-python` 在 Python 3.13/3.10 无 Windows 预编译 wheel、本机缺 cmake/MSVC 工具链，源码编译不可行，因此本地推理由 Ollama 后端承接。
- Ollama 安装包、模型权重与本机缓存**不纳入版本库**，属临时复现环境；取证完成后按要求清理。

## 四、对照题目交付物的缺口

| 题目要求 | 状态 |
|----------|------|
| 本地跑通模型并完成对话 | ✅ 本机 Ollama 跑通 `gemma4:e2b`，多轮中文问答落日志（`logs/ollama_evidence_2026-11-30.txt`、`logs/turns.jsonl`） |
| 函数调用 / 结构化输出 | ✅ 已实现 JSON 工具调用解析（花括号配平 + 字符串感知）+ 规则兜底 |
| 交互式地图 HTML（西亚斯周边 ≥5 标记点） | ⚠️ 静态地图骨架已落（`阮依涵_C4D_map.html`，6 点 Leaflet，可缩放/点击）；坐标为人工预置示例数据，待模型结构化输出替换（脚本钩子已预留） |
| 运行截图（模型名 + 设备信息 + 推理速度 tok/s） | ✅ 见 `output_screenshots/`（模型 `gemma4:e2b`、i5-13420H、UHD 集显、19.7–23.6 tok/s）；设备信息见同目录 `device_ollama.txt` |
| 方案设计 / 验证报告 / 教学说明 / AI 日志 / 拿来说明 | ✅ 本目录已补齐 |

## 五、复现入口

```bash
cd agent
python local_agent.py doctor    # 探测后端与模型
python local_agent.py demo      # 四轮演示并写日志
python local_agent.py chat "帮我分拣今天的笔记"
```
