# 阮依涵_C4D_拿来说明

## 参考来源与借鉴点

1. **题目 CHALLENGE.md（C4D 本地大模型 Agent）**
   - 借鉴：本地推理、函数调用/结构化输出、Agent 多步能力、本地数据主权的目标框架；Level 1–4 分级。
   - 改动：题目指定 Gemma 4 家族，2026-11-30 已在本机用 Ollama 跑通 `gemma4:e2b`（纯 CPU，约 19.7–23.6 tok/s）；早期流程验证曾用 qwen2.5-0.5b 0.5B 量化模型跑通链路。技能方向由题目示例的"地图生成"调整为本机可跑通的"笔记分拣 / 记忆卡片"。

2. **llama.cpp 本地推理思路**
   - 借鉴：CPU 纯本地加载 `.gguf`、`n_ctx`/线程数/`repeat_penalty`/stop 等推理参数的用法。
   - 改动：封装成统一 `complete(prompt)` 接口，`LocalLlamaBackend` / `OllamaBackend` / `RuleBackend` 都实现同一签名，上层不感知具体后端；逐级探测，任一后端不可用即回落，全部不可用退规则后端。

3. **四层记忆（L1 原始 / L2 事件 / L3 技能 / L4 身份）的常见 Agent 设计**
   - 借鉴：分层长期记忆的概念。
   - 改动：不引入向量库与 embedding，用关键词 + 时间衰减做本地可解释检索；持久化纯 jsonl/json，零额外依赖。

4. **函数调用参数校验的通用做法**
   - 借鉴：按函数签名白名单过滤入参，避免多余字段导致 `TypeError`。
   - 改动：用 `inspect.signature` 取真实形参名，丢弃多余 key 并写入 `_dropped_args`，缺必填参数才报错。

## 原创部分

- 本地 Agent 的目录结构、记忆读写与检索排序、两个内置技能的规则实现、JSON 提取与退化清洗逻辑、CLI（doctor/chat/demo/skill）均为本机实现；
- 16 轮日志为真实运行记录，未回填或编造模型输出。

## 依赖与工具

- Python 标准库（json/os/re/sys/inspect/datetime）；
- 本地推理后端：Ollama 0.40.19（本机 `127.0.0.1:11434`，模型 `gemma4:e2b`，临时复现环境，不入库）；`llama-cpp-python` 为可选 GGUF 后端，当前环境未装；
- 本地权重：`runtime/models/*.gguf`（体积大，已 `.gitignore`，不入库）。
