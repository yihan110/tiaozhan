# ruanyihan_C10H AAR 复盘

> Author After Action Review｜阮依涵（ruanyihan）
> 诚实复盘：做成了什么、卡在哪、下次怎么改。

---

## 1. 预期 vs 实际

| 预期 | 实际 |
|---|---|
| 在本机装好 Hermes、CLI 可运行、通过环境自检 | **做到了**。走原生 Windows 官方 PowerShell 路径实测安装成功：v0.23.5 / pinned a428f5344f，Python 3.14.9，`hermes --version` 正常输出，`hermes doctor` 运行时/依赖/目录/内置工具集均 ✓ |
| 跑出首次真实 LLM 对话并截图 | **做到了**。已接智谱 zai / glm-4-flash：`hermes -z` 非交互问答真实连通并留痕（`logs\hermes_zai_realcall_2026-11-30.txt`）；`hermes tools list` 导出 18 tools / 38 skills（`logs\hermes_tools_list_2026-11-30.txt`）；`hermes chat --tui` 交互会话（Session 4841f172）完成首轮真实问答并截图留证（`logs\hermes_tui_session_2026-11-30.txt` + `output_screenshots\C10H_Hermes_TUI_对话_glm4flash_2026-11-30.png`）。所有应答原文照录，未润色 |
| 写出可照做的安装指南 + 定制 SOUL/技能/cron | **做到了**，且每条命令、每个机制都查了官方真实文档，附来源 URL |
| 全程 AI 辅助、多轮迭代 | **做到了**，见 AI 日志 8 个阶段的 prompt 与改进 |

---

## 2. 做成的部分（保留）

- **调研扎实**：没有凭 CHALLENGE.md 空想，而是真去抓了官方中文文档、SOUL 页、skills 页，拿到了准确的路径（`~/.hermes/SOUL.md`）、格式（SKILL.md frontmatter）、机制（cron 每 60s tick、自然语言调度）。
- **诚实不伪造**：严格区分"本机真实验证过的"（原生安装成功、版本号、doctor 自检条目）和"需本人补的"（SOUL/skill/cron 的长期落地、记忆系统 Level 2/3）。没有编模型对话或后台数据；doctor 里的 ⚠ 项逐条如实保留。
- **定制贴合本人**：SOUL、技能、cron 都锚定我真实的身份和高频痛点（四级、社团、竞赛、OCR 整理、Windows 环境），不是通用模板。

---

## 3. 卡壳与失败经验（重点写）

1. **环境错配排查**：先跑 `wsl --status` 发现 WSL 未完整安装；进一步诊断 `Ubuntu` 发行版磁盘挂载被拒（ACL 缺虚拟机账户 ACE，非提权无法修复），另一可启动发行版又是旧 Python/Node。教训：**先验证环境再写步骤**，且把"为什么这条路线不通"的证据留下来，而不是一句话带过。
2. **信息差点过时**：CHALLENGE.md 说"不支持原生 Windows"，但核实官方现状已提供原生 PowerShell 安装脚本。没有照抄"Windows 不行"，而是实测原生路径跑通。教训：**挑战资料可能滞后，以官方文档现状为准并实测验证**。
3. **技能写宽了**：第一版技能我想写"万能学习助手"，对照官方 best practice（技能要聚焦）才改成"OCR 保真整理"。教训：**拿官方规范反过来约束自己的设计**，而不是自嗨。
4. **TUI 取证卡过一次，靠换入口解决**：最初想用 `hermes model` 交互选择器 + 无参 `hermes tools` 取证，两者都要求 TTY，在非交互环境直接卡住。后来分清"哪些入口必须人工"（`hermes model`）、"哪些可非交互"（`hermes tools list` / `hermes -z`）、"哪些可脚本化但仍是真交互"（`hermes chat --tui`），才把证据一次性补齐。教训：**取证失败先判入口类型（TTY / 非交互 / 脚本可驱动），不要在一个入口上反复重试**——这次改进后，安装、模型链路、工具清单、交互对话四类证据都有了实物文件，不再有"待本人补"的空缺项。

---

## 4. 改进方案（具体、可执行）

1. **下一步第一件事**：把 SOUL.md 再收敛到“结论先行 + 不粉饰失败”，并把示例技能真正挂到一次作业流程里跑通（当前只验证了它可被加载）。
2. **补记忆与定时闭环**：`memories\` 目前只验证可读写，尚未沉淀真实长期记忆；cron 只有示例、没有长期挂起。下一步用一道真实作业（考卷 OCR 清洗）跑成 memory + cron 的闭环，第三方 OAuth 暂无必要。
3. **把模板落地**：把《SOUL定制》《自定义技能》《cron示例》里写好的内容，真的写进 `~/AppData/Local/hermes/` 对应文件，跑一周让它积累 USER.md 记忆，再补一段"它真的记得我"的演示。
4. **升级 Level**：按需 `hermes pm install chromium` 补浏览器工具，再做 Level 2（接 Telegram/Discord）+ Level 3（配两个模型对比），向 Gold/Platinum 走。
5. **方法论沉淀**：遇到"本机跑不起来"的挑战，先做环境探测、留不通路线的证据，再决定代做还是写指南让用户执行，并在文档里把两者边界划清——这次原生实测 + Key/对话如实标注就是模板。

---

## 5. 一句话总结

这次 C10H 我拿到的不是"装了一个软件"，而是**一套在受限环境下把开源系统读懂、写透、定制好、并诚实标注执行边界的方法论**。轮子是 Hermes 的，怎么站上去、怎么不装成假的，是我这次真正学会的事。
