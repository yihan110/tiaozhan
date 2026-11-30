# tiaozhan — AI4Math 挑战交付物仓库

本仓库是 **阮依涵（GitHub: yihan110）** 在 AI4Math 课程挑战中的交付物集合。每个挑战一个独立目录，均包含挑战要求的产物、AI 协作日志与复盘（AAR），可按目录单独阅读。

> 说明：仓库为个人学习记录，所有内容均由本人完成，AI 协作过程在各自的 `*AI日志*.md` 中如实记录（含失败与返工），未做美化。
> **逐项状态、阻塞项与待补动作见 [`交付总览.md`](交付总览.md)。**

## 目录索引

| 目录 | 挑战 | 核心产出 |
|------|------|---------|
| [`C4_algo-solver_答案/`](C4_algo-solver_答案/) | C4 算法解题技能 | 算法求解技能包、题解与验证脚本、AI 日志、教学说明 |
| [`C4A_答案/`](C4A_答案/) | C4A 技能提交自动评审 | evaluator 技能包、评审报告/数据/仪表板、两轮一致性测试、AI 日志 |
| [`C4B_答案/`](C4B_答案/) | C4B 公众号文章生成技能 | wechat-publisher-pro 技能包（五段流水线 + 自检断言）、文章源文件、传播方案、AAR、AI 日志 |
| [`C4C_答案/`](C4C_答案/) | C4C 作业自动求解与排版 | homework-solver 技能包、tex/pdf 输出、验证报告、AI 日志 |
| [`C4D/`](C4D/) | C4D 本地大模型 Agent | 可插拔后端本地 Agent、四层记忆、2 个内置技能、真实推理日志（部分完成，阻塞项见总览） |
| [`C5/`](C5/) | C5 GitHub Repository | md-sorter 工具、pytest 测试、CI 工作流、实跑截图 |
| [`C5A/`](C5A/) | C5A GitHub 入门与仓库理解 | 仓库四问分析、命令实证、真实 commit 留档、截图 |
| [`C6/`](C6/) | C6 Web Application | 学无止境 ENDLESS · AI 面试陪练官：四赛道一套引擎、Agent 工作流 + 五工具 + 本地 RAG + 双引擎比对 + MCP 服务、407 项 Node 测试全过；GitHub Pages 已上线免登录可访问，45 秒 demo 已裁剪；待浏览器真实调用截图与真实反馈回收 |
| [`C6A/`](C6A/) | C6A 提交数据仪表盘 | 仪表盘 HTML、数据 csv/json、Excel 报表、4 张截图、AAR、AI 日志 |
| [`C7/`](C7/) | C7 内容传播 | 2 篇长文、公众号/知乎/CSDN 三平台真实发布、后台截图 + 本地实拍配图、数据说明、选题池储备、AAR、AI 日志 |
| [`C8/`](C8/) | C8 真实项目落地 | proposal、demo 脚本、运行记录、实跑截图、AAR、AI 日志 |
| [`C9/`](C9/) | C9 自驱项目 | MVP 记忆卡片程序、6 份运行记录、截图、AAR、AI 日志 |
| [`C10/`](C10/) | C10 Build Your Own Agent | 第二大脑文档包、7 个 Skill、14 条使用日志、轻量执行引擎原型与干跑/真实调用日志、架构说明、AAR、AI 日志 |
| [`C10H/`](C10H/) | C10H 安装并驾驭 Hermes | 原生 Windows 安装指南、SOUL/技能/cron 模板、智谱 zai 非交互真实调用记录、AI 日志、AAR（交互 TUI 对话待本人补，见总览） |

> C2G 参数高尔夫为独立仓库：https://github.com/yihan110/c2g-parameter-golf ，不在本仓库内重复跟踪。

## 怎么读这个仓库

1. **先看交付总览**：[`交付总览.md`](交付总览.md) 给出每个挑战的状态、核心产物与待补动作。
2. **再看 AAR**：各目录下的 `*复盘AAR*.md` / `*AAR*.md` 是最短入口，写的是「做了什么、错在哪、怎么修的」。
3. **然后看 AI 日志**：`*AI日志*.md` 记录真实对话轮次、失败输出与 prompt 迭代。
4. **最后看成品**：技能入口为各目录下的 `SKILL.md`，可执行脚本在 `scripts/`、`src/` 内。

## 最值得看的一个：C4B `wechat-publisher-pro`

```bash
cd C4B_答案/wechat-publisher-pro
python scripts/convert_to_wechat_pro.py --selftest                 # 自检断言
python scripts/convert_to_wechat_pro.py ../ruanyihan_C4B_文章源文件.md \
       --theme blue --preview --validate ../ruanyihan_C4B_output_body.html
```

- 五段流水线：解析前预处理 → AST 解析 → DOM 后处理 → 中文排版清洗 → 标签白名单校验
- 产物三形态：完整预览页 / 可直接粘贴的正文片段（不含 `<html>/<body>` 外壳）/ 纯文本备份
- 样式与内容解耦：主题为字典数据，代码中没有按主题名分支的逻辑

## 环境

- Python 3.10+（`markdown`、`beautifulsoup4`、`Pillow` 等按需安装）
- 多数技能包零第三方运行依赖；本地模型权重、虚拟环境、缓存均已在 `.gitignore` 排除
- Windows 控制台需 UTF-8（相关脚本已内置强制设置，规避 GBK 下的 `UnicodeEncodeError`）

## 许可与使用

仅供课程评审与个人学习参考。如需引用，请注明来源仓库。
