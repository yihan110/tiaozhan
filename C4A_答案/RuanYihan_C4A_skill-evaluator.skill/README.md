# RuanYihan_C4A_skill-evaluator.skill

C4A 挑战「技能提交自动评审」的可安装技能包：把一个本地文件夹里的 C4 提交
扫描 → 作者识别 → 完整性检查 → 四条件质量评审 → 生成报告（Markdown / Excel / HTML）。

## 结构

```
RuanYihan_C4A_skill-evaluator.skill/
├── SKILL.md                 # 主技能文档（触发描述 + 四步流水线 + 边界情况）
├── requirements.txt         # Python 依赖
├── README.md                # 本文件
├── references/
│   ├── c4_rubric.yaml       # 机器可读评审规则（单一事实来源，改它即改评审）
│   └── wechat_doc_mapper_notes.md  # 拿来主义分析（对 wechat-doc-mapper 的改造说明）
├── src/
│   ├── config.py            # 常量/命名规范/信号加载
│   ├── scanner.py           # L1 扫描与作者识别
│   ├── completeness.py      # L2 完整性检查
│   ├── quality.py           # L3 四条件质量评审（规则+可选LLM）
│   ├── report.py            # L4 报告生成（MD/Excel/HTML）
│   └── evaluator.py         # 编排器
├── scripts/
│   └── run_c4_evaluator.py  # 命令行入口
└── tests/
    ├── test_c4_evaluator.py # 单元测试（含误判率回归）
    └── fixtures/            # 样例 C4 提交语料（同时作为测试用例）
```

## 快速开始

```bash
pip install -r requirements.txt
python scripts/run_c4_evaluator.py "C:/path/to/群文件" --out ./report
```

产物：`评审报告.md`、`评审数据.xlsx`、`评审仪表板.html`。

## 复用与扩展
- 改评审规则：编辑 `references/c4_rubric.yaml`，无需改代码。
- 接 LLM 深审：继承 `src/quality.LLMReviewer`。
- 改排名权重：`run_evaluation(weights=...)`。

## 可靠性基准（真实运行结果，可复跑）

`scripts/bench_reliability.py` 用同一份 `tests/fixtures/群文件`（6 位作者、30 个交付物判定单元）
做确定性基准，**不使用随机数**，退出码 0 = 全部断言通过。

复跑：

```bash
python scripts/bench_reliability.py --json tests/bench_reliability.json
```

最近一次实测（2026-12-02，脚本输出原文）：

```
PASS 重复性：30 个交付物判定单元两遍完全一致 | 30/30
PASS 重复性：6 位作者综合分两遍零漂移 | max|Δ|=0.0
PASS 准确性：交付物判定准确率 = 100%（30 单元） | acc=1.0 FP=0 FN=0
PASS P1 文件名加后缀：判定不变 | 30/30 一致
PASS P2 加入无关文件：判定不变且被归入 non_c4 | 一致=True
PASS P3 删除教学说明：对应单元翻转为「无」 | 删除 5 个文件；翻转 5 个；未翻转 []
PASS P3 删除教学说明：作者总分不上升 | {'ChenYu': 8.0, 'SunQi': 0.0, 'TomZhang': 8.0, 'WangXia': 8.0, 'ZhaoLei': 8.0, '阮依涵': 8.0}
单元 30：TP=22 FP=0 FN=0 TN=8 准确率=1.0
断言 7/7 通过 → tests/bench_reliability.json
```

| 维度 | 指标 | 实测值 |
|---|---|---|
| 重复性 | 判定单元一致率 | 30/30（100%） |
| 重复性 | 6 位作者总分最大漂移 | 0.0 |
| 准确性 | 混淆矩阵 | TP=22 FP=0 FN=0 TN=8，准确率 1.0 |
| 稳健性 P1 | 文件名加后缀后判定不变 | 30/30 |
| 稳健性 P2 | 加无关文件后判定不变且归入 non_c4 | 通过 |
| 稳健性 P3 | 删必需交付物后对应单元翻转 | 5/5，且每位作者总分下降 8.0 |

### 基准暴露并修复的两个真实缺陷

第一轮基准是**先失败**的（`acc=0.9667`，断言 5/7），失败本身就是证据：

1. **假阳性**：`ZhaoLei/executable_content` 被误判为「有」。原因是他只有
   `ZhaoLei_C4_skill说明.md`（说明文档）和含代码块的 `ZhaoLei_C4_notes.md`，
   文件名里的 "skill" 与代码片段被当成了可执行内容。
   修复（v1.2）：`c4_rubric.yaml` 给 `executable_content` 增加 `carrier_extensions: [".py", ".skill", ".zip"]`，
   `completeness.py` 第一遍判定只认白名单载体扩展名，说明文档不再代偿。
2. **删了文件判定不翻转**：P3 删除教学说明后 5 个单元全部仍是「有」。
   原因是他人的「AI 日志」内容被复用去满足「教学说明」。
   修复（v1.1）：① 一文件一用途（已被其它必需项占用的文件不参与回退）；
   ② 内容信号命中数下限 2；③ 回退受 `fallback_extensions` 载体约束。
   另修基准自身缺陷：`TomZhang` 的教学说明在子目录里，删除用 `iterdir()` 漏掉，
   改 `rglob()` 后 5 个文件全部删除、5/5 翻转。

修复后同一基准 7/7 通过，因此上表数字是**回归后的结果**，不是设计目标值。
`tests/bench_reliability.json` 保存了完整机器可读结果（含 `errors`、`p3_flipped`、`p3_total_drop`）。
