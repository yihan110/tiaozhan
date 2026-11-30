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

- 挑战要求运行 **Gemma 4 家族**模型；本机成功跑通时使用的是同量级开源模型 **qwen2.5-0.5b-instruct-q4_k_m.gguf（Q4_K_M 量化，纯 CPU 推理）**，**未使用 Gemma 4**，这是与题目要求的明确偏差。
- 后端做成可插拔：`llama_cpp`（llama.cpp Python 绑定，纯 CPU）→ `ollama`（本地 Ollama 服务，原生 `/api/generate`，纯标准库，默认标签 `gemma4:e2b`，可用 `OLLAMA_MODEL` / `OLLAMA_HOST` 覆盖）→ 都不可用时退化为 `rule_based`（关键词规则路由），程序不崩、日志记录退化原因。
- **当前阻塞**：2026-11-29 在本机复测：GGUF 权重在位（468.6MB），但未装 `llama-cpp-python` 绑定，`doctor` 探测退化为 `rule_based`（日志见 `logs/doctor_2026-11-29.txt`）；2026-11-30 复测本机未安装 Ollama、11434 端口不可达，`ollama` 后端代码已写入但无服务可探测。
  - 尝试记录：Python 3.13.18 与 3.10.11 各建隔离 venv，华为镜像与官方 PyPI 均未提供 Windows 预编译 wheel；该包官方不在 PyPI 发布 Windows 轮子，需源码编译，而本机无 `cmake` 与 MSVC `cl` 工具链，源码编译不可行。
  - 解除路径：装 Ollama 后 `ollama pull gemma4:e2b`，`doctor` 会自动探测 `127.0.0.1:11434` 切到 `ollama` 后端；或在装有 Visual Studio Build Tools / CMake 的环境装好 `llama-cpp-python`，再复跑本地推理并补运行截图。

## 四、对照题目交付物的缺口

| 题目要求 | 状态 |
|----------|------|
| 本地跑通模型并完成对话 | ⚠️ 曾在另一环境跑通并留日志；当前环境依赖未复装 |
| 函数调用 / 结构化输出 | ✅ 已实现 JSON 工具调用解析（花括号配平 + 字符串感知）+ 规则兜底 |
| 交互式地图 HTML（西亚斯周边 ≥5 标记点） | ⚠️ 静态地图骨架已落（`阮依涵_C4D_map.html`，6 点 Leaflet，可缩放/点击）；坐标为人工预置示例数据，待本地模型后端接通后由模型结构化输出替换（脚本钩子已预留） |
| 运行截图（模型名 + 设备信息 + 推理速度 tok/s） | ❌ 未拍 |
| 方案设计 / 验证报告 / 教学说明 / AI 日志 / 拿来说明 | ✅ 本目录已补齐 |

## 五、复现入口

```bash
cd agent
python local_agent.py doctor    # 探测后端与模型
python local_agent.py demo      # 四轮演示并写日志
python local_agent.py chat "帮我分拣今天的笔记"
```
