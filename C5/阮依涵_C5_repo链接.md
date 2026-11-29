# 阮依涵_C5_repo 链接说明

> 版本：v2（2026-11-07）。本文档描述**已经交付并验证过**的仓库事实，不含待办步骤。

---

## 1. 仓库在哪

| 项 | 值 |
|---|---|
| 仓库地址 | https://github.com/yihan110/tiaozhan |
| 项目目录 | https://github.com/yihan110/tiaozhan/tree/main/C5/md-sorter |
| 可见性 | Public（公开，任何人可访问） |
| 默认分支 | `main` |
| 许可证 | MIT |
| 语言 | Python 3.10+，零第三方依赖 |

> 说明：C5 位于 tiaozhan 统一交付仓库的 `C5/md-sorter` 目录下。用目录而非独立仓库，
> 是因为本课程多个挑战的交付物需要集中对照；项目本身自成一体，目录内具备独立仓库该有的一切：
> `README.md` / `LICENSE` / `CONTRIBUTING.md` / `CHANGELOG.md` / `.github/ISSUE_TEMPLATE/` / `tests/`。

---

## 2. 一句话项目说明

**md-sorter** —— 输入一个装满 Markdown 笔记的目录，输出一份按 7 个主题（课程 / 考试 / AI / 项目 / 活动 / 心情 / 读书）自动分类的 `INDEX.md` 索引 + `manifest.json` 元数据。零第三方依赖，Python 3.10+ 直接跑。

**为什么做它**：我的笔记散在四五个文件夹里，找「去年十一月写过的那篇 AI 笔记」要靠肉眼翻。写索引工具比换笔记软件便宜——不用搬家，只加一层生成器。

---

## 3. 仓库结构

```
C5/md-sorter/
├── README.md                     ← 项目说明（用法、安装、设计取舍）
├── LICENSE                       ← MIT
├── CONTRIBUTING.md               ← 贡献指南（Issue 怎么写、PR 什么标准）
├── CHANGELOG.md                  ← 版本变更记录
├── ATTRIBUTION.md                ← 参考来源与第三方致谢
├── requirements.txt              ← 零运行时依赖，仅测试用
├── .github/
│   └── ISSUE_TEMPLATE/
│       ├── bug_report.md         ← 缺陷模板
│       └── feature_request.md    ← 功能建议模板
├── src/md_sorter/
│   ├── __main__.py               ← `python -m md_sorter` 入口
│   ├── cli.py                    ← 参数解析与主流程
│   ├── scanner.py                ← 目录遍历，跳过 .git / __pycache__
│   ├── parser.py                 ← 解析 YAML front-matter 与标题
│   ├── classifier.py             ← 7 分类主题判定规则
│   └── indexer.py                ← 生成 INDEX.md 与 manifest.json
├── tests/
│   ├── conftest.py
│   ├── test_classifier.py        ← 分类规则单测
│   └── run_tests_log.txt         ← 真实测试输出留档
└── examples/
    ├── sample_notes/             ← 5 篇示例笔记
    └── terminal_run.png          ← 真实终端运行截图
```

---

## 4. 怎么跑

```bash
git clone https://github.com/yihan110/tiaozhan.git
cd tiaozhan/C5/md-sorter
python -m md_sorter examples/sample_notes -o examples/sample_output
```

输出：`examples/sample_output/INDEX.md`（按主题分组的索引）+ `manifest.json`（路径、标题、字数、主题的机器可读清单）。

跑测试：

```bash
python -m pytest tests/ -v
```

---

## 5. 已验证证据（可复核）

| 证据 | 结果 | 留档位置 |
|---|---|---|
| 单元测试 | **13 passed** | `tests/run_tests_log.txt` |
| 示例目录端到端 | 5 篇笔记 → 5 个主题桶，无错分 | `examples/terminal_run.png` |
| README 在 GitHub 上的渲染 | 正常，表格与代码块均正确显示 | `阮依涵_C5_readme截图.png` |

---

## 6. 协作设计（为什么这个仓库不只是代码）

| 文件 | 解决什么问题 |
|---|---|
| `LICENSE`（MIT） | 别人想用、想改、想拿走都不用问我，降低使用门槛 |
| `CONTRIBUTING.md` | 把「怎么提 Issue / PR 要满足什么」写死，避免无效往返 |
| `ISSUE_TEMPLATE/bug_report.md` | 强制报告者给出复现步骤、环境、期望 vs 实际，省掉第一轮追问 |
| `ISSUE_TEMPLATE/feature_request.md` | 强制说清「解决谁的什么场景」，挡掉拍脑袋需求 |
| `CHANGELOG.md` | 让人一眼看出 v0.1.0 到底有什么，不翻 commit |
| `ATTRIBUTION.md` | 明确哪些思路来自公开资料，不把别人的东西说成自己的 |

---

## 7. 已知局限（主动写出来）

1. **分类靠关键词规则，不靠模型。** 好处是零依赖、可预测、结果稳定；坏处是对中英混杂或隐喻标题会判错，需要人工在 `INDEX.md` 上调。
2. **不做增量索引。** 每次全量重建，笔记量过千会变慢；正确做法是加 mtime 缓存，但 v0.1.0 故意不做，先保证结果对。
3. **7 个主题是硬编码的。** 换一个人用，主题大概率不合适；未来应把主题表外置成 `taxonomy.yaml`。

这三条都已经写进 `README.md` 的「Known limitations」小节——一个不写局限的 README，通常意味着作者没试过边界情况。
