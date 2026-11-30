# 阮依涵_C4D_教学说明（如何复现）

## 1. 环境准备

- Windows 11，Python 3.13（建议建独立虚拟环境，避免污染全局）；
- 本机为集显 + 纯 CPU，无需 CUDA；
- 本地权重放入 `runtime/models/`（`.gguf`，大于 100MB 才会被识别；该目录已被 `.gitignore` 排除，需自行下载）。

## 2. 安装本地推理后端

2026-11-30 已按**方案 B（Ollama）**在本机跑通 `gemma4:e2b`（纯 CPU，约 19.7–23.6 tok/s）；`llama-cpp-python` 方案 A 仍受 Windows 轮子/编译工具链限制。两种后端按下面二选一：

**方案 A：llama.cpp Python 绑定（代码默认后端）**
```bash
# 建议先建虚拟环境
python -m venv .venv
.venv\Scripts\activate
# Windows 纯 CPU 轮子（abetlen 托管索引）；若走源码编译，需先装好 Visual Studio Build Tools + CMake
pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu
```

**方案 B：Ollama（代码已接入 `ollama` 后端，更省事）**
- 安装 Ollama 后拉取题目模型：`ollama pull gemma4:e2b`（本机 24GB 内存、集显，优先 E2B；内存富余可试 `gemma4:e4b`）。
- 代码已在 `detect_backend` 探测 `http://127.0.0.1:11434`，走原生 `/api/generate`；`doctor` 探测到服务后自动选中 `selected=ollama`。默认模型标签由环境变量 `OLLAMA_MODEL` 覆盖，服务地址由 `OLLAMA_HOST` 覆盖。
- LM Studio 走 OpenAI 兼容本地端口时，可仿照 `OllamaBackend` 再加一个后端类，统一 `complete(prompt)` 接口。

## 3. 运行

```bash
cd agent
python local_agent.py doctor    # 探测后端、模型、记忆统计
python local_agent.py demo      # 四轮演示，结果写入 ../logs/turns.jsonl
python local_agent.py chat "帮我分拣今天的笔记：明天交作业；熵是信息量；好累"
python local_agent.py skill note_triage --text "明天交作业；熵是信息量；好累"
```

## 4. 目录与产物对应

- 代码：`agent/local_agent.py`、`agent/memory_store.py`、`agent/skills/`
- 日志：`logs/turns.jsonl`（逐轮）、`logs/demo_run_*.txt`（控制台）
- 记忆：`memory/L1_raw`、`L2_episodes`、`L3_skills`、`L4_identity`
- 权重：`runtime/models/`（不入库）

## 5. 常见问题

- **`selected=rule_based` / `backend_error: no gguf model found`**：权重没放对目录，或文件小于 100MB（未下载完）。
- **`ModuleNotFoundError: llama_cpp`**：后端绑定未安装，回到第 2 步；未装前程序仍可用规则后端跑通技能链路。
- **模型输出逗号/字符循环**：代码已加 `repeat_penalty=1.18` 与重复截断；若仍崩，换更大参数量模型或降低温度。
- **Ollama 后端未选中**：确认 `127.0.0.1:11434` 可访问、`ollama list` 里有 `gemma4:e2b`；`doctor` 探测到服务后 `selected=ollama`。型号、设备、速度见 `logs/ollama_evidence_2026-11-30.txt` 与 `output_screenshots/`。
