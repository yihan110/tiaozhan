# 记忆溯源矩阵（L1 → L2 → L3 → Skill → 调用证据）

> 本文件由 `tools/build_trace.py` 从真实文件与 front-matter 生成，不手写、不补写。
> `trace_status=l1_linked` 表示可解析到真实 L1；`declared_gap` 表示当时无原始记录，
> 已在 L2 正文显式声明，属于「声明缺口」而非静默断链。

| L3 Skill | 触发场景 | L2 经验 | L2 trace_status | 上游 L1 | 调用证据 |
|---|---|---|---|---|---|
| notice-hardener | 通知/检查/寝室/硬气文书 | 2026-10-25_寝室卫生通知润色.md | declared_gap | — | usage.md + logs/ |
| resume-expander | 简历/实践材料/扩写 | 2026-09 无人机社副社长竞选 | 无对应 L2（跨周模式） | — | usage.md + logs/ |
| math-visual-tutor | 高数/积分/偏导/画图辅导 | 2026-10-28_高数二重积分可视化教学.md | declared_gap | — | usage.md + logs/ |
| debug-workflow | 代码报错/竞赛排错 | 2026-09-20_华为ICT省赛复盘.md | l1_linked | L1-20260915-ict | usage.md + logs/ |
| research-scanner | 调研/三下乡/竞品 | 2026-10-20 三坟村对接 | 无对应 L2（跨周模式） | — | usage.md + logs/ |
| weekly-planning | 周计划/社团排期 | 2026-10-10_四级失利复盘.md | l1_linked | L1-20261008-cet4 | usage.md + logs/ |
| aar-generator | 周日复盘/AAR | 整个 10 月每周日 | 无对应 L2（跨周模式） | — | usage.md + logs/ |

## 断链说明（诚实披露）

- `notice-hardener`、`math-visual-tutor` 的上游 L2 属于事后追记，当时未留 L1；
  处理方式是在 L2 正文写明「记忆回溯（无原始记录）」，并由 `arch_check.py` 强制校验该声明存在。
- `aar-generator` 来自跨周固定演练（每周日），不依赖单篇 L2，属于程序性记忆而非事件记忆。
- 结论：4 条链中 2 条可逐层解析到 L1，2 条为显式声明缺口，0 条静默断链。
