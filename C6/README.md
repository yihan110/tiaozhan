# 学无止境 ENDLESS · AI 面试陪练官 —— Elite20 挑战 C6 Web Application

> 提交人：阮依涵（队长）｜团队成员：王琬涵｜指导教师：刘艺玲、商少茹
> 院校：郑州西亚斯学院 数字技术产业学院（软件工程）
> 仓库：https://github.com/yihan110/tiaozhan ｜本目录：`C6/xuewuzhijing/`

## 一、产品一句话

打开浏览器就能练的 **AI 陪练工具**：覆盖**求职面试 / 考研复试 / 考公申论 / 考研英语**四条练习线；不配 Key 时由本地规则引擎完整跑通一场，配置自己的大模型 Key 后，由模型驱动追问、五维评分与整场复盘。

## 二、核心链路（输入 → 处理 → 输出）

1. 选赛道（求职 / 复试 / 申论 / 英语）→ 选岗位或学科；
2. 作答（文字 / 语音）→ 系统观察结构、量化证据、表达与节奏；
3. 决策出题 / 追问（Agent 六步工作流，模型可选）；
4. 五维评分 + 双引擎比对（规则分 ⟷ AI 分）；
5. 输出复盘报告：逐题对照、失分点、重答建议、待攻克清单，可导出 Markdown / HTML。

## 三、AI 在哪里（产品核心，不是点缀）

- **大模型集成**：一套 OpenAI 兼容客户端，通吃 DeepSeek / 智谱 GLM / 通义千问 / Kimi / 本地 Ollama；SSE 手写流式解析、超时 AbortController、六类错误分类。
- **Agent 工作流**：规划 → 取材料（工具循环 ≤3 轮）→ 出题 → 观察 → 评分 → 复盘；每步在界面逐步上屏。
- **工具调用**：五个 Function Calling 工具（`rag_retrieve` / `search_bank` / `read_context` / `score_answer` / `get_weak_history`）；另附一份 stdio MCP 服务 `mcp-server.js`，复用同一套引擎。
- **本地 RAG**：中文单字 + 二元组切分，BM25 检索简历 / JD / 题库，检索依据上屏可追溯。
- **安全与可控**：送模型前 PII 脱敏；输出 schema 校验与重复题拦截；模型不可用自动回落规则引擎，答题不中断。

## 四、技术与工程

- **零依赖纯前端**：主程序单文件 HTML，不引 CDN、不引 npm 包、无构建步骤；另含 `mcp-server.js`（Node 零依赖，stdio JSON-RPC）。
- **自动化测试**：Node 环境无第三方依赖，三套共 **407 项**用例，2026-11-30 在仓库副本复跑 **267 冒烟 + 39 专项 + 101 AI 层，全部通过 / 0 失败**，控制台记录见 `docs/xuewuzhijing_test_console_2026-11-30.txt`。
- **双引擎设计**：离线引擎保证"打开就能用、断网也能跑"；AI 引擎是增量，两者不一致时把判断权交还给人。

## 五、目录结构

```
C6/
├── README.md                          本文件
├── 阮依涵_C6_app链接.md               访问地址与公网托管现状
├── 阮依涵_C6_repo链接.md              源码仓库链接
├── 阮依涵_C6_AI日志.md                开发全过程 AI 使用记录
├── 阮依涵_C6_拿来说明.md              借鉴来源与技术取舍
├── 阮依涵_C6_AAR.md                   复盘（目标对照 / 问题 / 改进 / 自评）
├── docs/
│   └── xuewuzhijing_test_console_2026-11-30.txt   407 项测试真实控制台记录
├── xuewuzhijing/                      作品源码本体
│   ├── 学无止境-AI面试陪练官.html      主程序（单文件）
│   ├── mcp-server.js                  MCP 服务（stdio，复用同一引擎）
│   ├── mcp.example.json               MCP 客户端配置样例
│   ├── serve.ps1 / 启动-本地服务.bat   本地静态服务
│   ├── .env.example / .gitignore
│   ├── tests/                         smoke / feature / ai 三套测试
│   └── docs/                          技术文档、评分对照、版本改造记录
└── _legacy_wenshu/                    早期另一原型「文枢 AI」归档（不计入本次 C6 主交付）
```

## 六、本机已验证

- 三套测试在仓库副本复跑全过（见上）。
- 双击 HTML 或 `serve.ps1` 起本地服务可进入工作台；语音识别依赖浏览器 Web Speech API。
- 详细运行方式、AI 配置与边界见 `xuewuzhijing/README.md` 与 `xuewuzhijing/docs/`。

## 七、诚实边界（未做到的部分，见 AAR）

- **公网托管**：已通过 GitHub Pages 静态托管，主程序 URL 实测 200、免登录可访问，链接见 `阮依涵_C6_app链接.md`。
- **真实用户反馈闭环**：尚未在群内分享并回收试用人数 / 停留 / 回访数据。
- **后端与持久化**：无独立后端，练习记录存浏览器 localStorage，刷新不跨设备；无目标模板库。
- **demo 视频**：`阮依涵_C6_demo.mp4`，45.0 秒，H.264 + AAC，960×576，演示工作台 → 作答 → 雷达诊断链路。
