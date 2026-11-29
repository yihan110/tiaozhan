# 阮依涵_C4D_教学说明（如何复现）

## 1. 环境准备

- Windows 11，Python 3.13（建议建独立虚拟环境，避免污染全局）；
- 本机为集显 + 纯 CPU，无需 CUDA；
- 本地权重放入 `runtime/models/`（`.gguf`，大于 100MB 才会被识别；该目录已被 `.gitignore` 排除，需自行下载）。

## 2. 安装本地推理后端（当前阻塞点）

当前解释器未装 `llama-cpp-python`，直接运行会落到规则后端。2026-11-29 本机复测：Python 3.13.18 与 3.10.11 各建隔离 venv，华为镜像与官方 PyPI 均未提供 Windows 预编译 wheel；源码编译需本机有 CMake 与 MSVC `cl` 工具链，当前机器两者都缺。按后端类型二选一：

**方案 A：llama.cpp Python 绑定（代码默认后端）**
```bash
# 建议先建虚拟环境
python -m venv .venv
.venv\Scripts\activate
# Windows 纯 CPU 轮子（abetlen 托管索引）；若走源码编译，需先装好 Visual Studio Build Tools + CMake
pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu
```

**方案 B：Ollama / LM Studio（更省事，后续可在 `detect_backend` 里加对应后端类）**
- 安装 Ollama 后 `ollama run <模型>`，代码侧把后端换成请求 `http://localhost:11434/v1/chat/completions` 即可。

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
- **想换 Gemma 4**：下载对应 `.gguf` 放入 `runtime/models/`，`detect_backend` 会自动识别；型号、量化、设备、速度需补进《验证报告》。
