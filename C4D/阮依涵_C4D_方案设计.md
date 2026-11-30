# 阮依涵_C4D_方案设计

## 1. 设备信息（实测）

| 项 | 值 |
|----|----|
| 机型/CPU | 13th Gen Intel Core i5-13420H |
| 内存 | 23.7 GB |
| 显卡 | Intel UHD Graphics（集显，无 CUDA/独立 GPU） |
| 系统 | Windows 11 家庭版 中文版 |
| 推理方式 | 纯 CPU、本地离线，无云端 API |

## 2. 模型选型与偏差说明

- **题目要求：** Gemma 4 家族（E2B / E4B / 26B MoE / 31B Dense），需标注型号、量化方式、设备。
- **实际跑通（2026-11-30）：** Ollama 0.40.19 本地服务，模型 `gemma4:e2b`（4.6GB，ID `b37049369adf`），纯 CPU（i5-13420H / UHD 集显），生成约 **19.7–23.6 tok/s**；`doctor` 探测 `selected=ollama`。
- **早期样例：** 流程验证阶段用过 qwen2.5-0.5b-instruct-q4_k_m.gguf（0.5B，Q4_K_M，`n_ctx=2048`）跑通链路；当前以 Gemma4 e2b 为准。
- **说明：** Ollama 安装包、模型权重与本机缓存不入库，属临时复现环境；取证后按要求清理。

## 3. 架构分层

```
local_agent.py（入口/CLI）
  ├─ 后端层  LocalLlamaBackend(llama_cpp) / OllamaBackend(ollama) / RuleBackend(规则兜底)
  │            detect_backend() 逐级探测可用后端并记录退化原因
  ├─ 记忆层  MemoryStore：L1_raw 逐字记录 / L2_episodes 事件摘要
  │            / L3_skills 技能索引 / L4_identity 身份偏好
  ├─ 技能层  SKILLS 注册表：note_triage、study_card（纯 Python 函数）
  └─ 解析层  工具调用 JSON 提取（花括号配平）→ 校验技能名 → 参数白名单过滤
             未命中合法调用：规则路由兜底；仍无：直接回答 + 退化清洗
```

## 4. 关键设计取舍

- **后端可插拔**：本地部署不确定性高，任何一层后端可用即可工作；全部不可用退规则，程序不崩。
- **技能脱离模型**：模型只决定"调哪个技能、传什么参"，技能本身是确定性纯函数，可独立单测。
- **零向量依赖**：记忆检索量小，关键词 + 时间衰减比 embedding 更可解释、零安装。
- **失败显式化**：模型格式崩坏、多余参数、重复退化都在日志里留痕，不静默吞掉。

## 5. 未覆盖题目部分

- 交互式地图（Leaflet，西亚斯周边 ≥5 标记点）：静态骨架已落（`阮依涵_C4D_map.html`，6 点可缩放/点击），坐标为人工预置示例，模型结构化地点数据待补；
- 多工具调用 / 多轮改图 / 视觉理解 / 多语言等 Level 3 扩展：未涉及；
- 模型对比、多设备适配等 Level 4 报告：未涉及。
