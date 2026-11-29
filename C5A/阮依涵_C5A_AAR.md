# 阮依涵_C5A_AAR 复盘（After-Action Review）

> 复盘对象：挑战 C5A「GitHub 入门与仓库理解」
> 复盘人：阮依涵 ｜ 首次：2026-11-01 ｜ 重做与复盘补充：2026-11-07（v2）

---

## 一、做了什么（What happened）

1. 通读了挑战资料：CHALLENGE.md、rubric.json、challenge.json、README.md、materials/C5A.pdf。
2. 确认本机环境：Python 3.12.13、Git 2.56.0.windows.2 均已就绪（v1 记录为 3.13.16 / 2.53.0，重做时按实际输出更新）。
3. **11-01（v1）**：`git clone https://github.com/neolaf2/neoskills.git` 失败——本机直连 GitHub 超时，
   `raw.githubusercontent.com` 20s 无响应。改用 jsDelivr 公开 CDN 镜像拿到 README 全文、文件树（112 个文件）
   与两个 SKILL.md 原文，完成 v1 交付。
4. **11-07（v2）**：重跑同一条 `git clone --depth 1` **一次成功**（exit 0），`ls-files` 输出 130+ 条真实路径；
   随后建分支 `ruanyihan/readme-note`、改文件、`git commit` 得 `5294a81`，15 条命令全部 exit 0。
   同一台机器、同一条命令，两天结果相反——这件事本身就是这次复盘最值钱的部分。
4. 改用 jsDelivr 公开 CDN 镜像，真实抓取了：仓库 README 全文、完整文件树（112 个文件）、
   `skills/bank-status/SKILL.md`、`skills/skill-dedup/SKILL.md` 原文。
5. 基于真实材料完成《仓库分析.md》（回答四个问题）、《GitHub 入门操作记录.md》（分步+状态标注）。
6. 产出 AI 日志、拿来说明、AAR、提交说明 README。

## 二、目标 vs 实际（Did we hit it?）

| 目标 | 结果 |
|---|---|
| 读懂 neoskills 并讲清四问 | ✅ 达成，且有真实来源 URL 可复核 |
| 本机完成 clone | ✅ 11-01 未达成（直连超时）→ **11-07 重跑成功**（exit 0，130+ 真实路径） |
| 本机完成分支与 commit | ✅ 达成，分支 `ruanyihan/readme-note`、commit `5294a81` |
| 用本人账号 fork 并提 PR | ✅ 已完成：fork 到 `yihan110/neoskills`，PR #1 已开启（Open，待上游合并），截图见 `03_fork成功.png`、`06_PR页面.png` |
| 不伪造截图、不编造内容 | ✅ 达成，全程如实标注 |

## 三、做得好的（What went well）

- **没有因为 clone 失败就编一个目录结构交差。** 第一反应是换通道（CDN 镜像）去拿真实材料，
  而不是凭 README 猜目录。
- **证据意识**：每个结论都挂了可复核的 URL，老师/评审可以自己点开核对。
- **诚实分级**：把"AI 已做"和"必须本人账号做"分得清清楚楚，没有越权代办。

## 四、问题与原因（Why did it go off track）

1. **网络直连 GitHub 超时** —— 这是环境问题，不是命令写错。我一开始没先测连通性就直接 clone，
   导致白白等了几轮。教训：**网络类任务先做最小连通性测试，再上重操作。**
2. **第一次 PowerShell 抓 README 用了 20s 超时偏短**，第二次 jsDelivr 拉 SKILL.md 也偶发超时，
   后来加了"重试 3 次"才稳定拿到。教训：**不稳定的外部请求要带重试和更长超时。**
3. **截图缺口**：账号/仓库类截图必须本人拍，AI 代不了。本次已实拍 5 张入包并逐张核验；仅剩账号主页、个人仓库 README 两张可选项未拍，未用 P 图补位。

## 五、下一轮具体改进方案（Action items）

1. **账号动作已收尾**：注册、建仓、clone、分支、commit、fork、PR 都已完成（11-07）；PR #1 为 Open 状态，等待上游评审合并。剩余仅账号主页、个人仓库 README 两张可选截图，不影响必答四问，不需要再动分析文档。
2. **把 Git 手感补到 push 这一段**：`branch/add/commit` 已亲手做过（`5294a81`），但 push 尚未练过。
   下一步在自己的 `tiaozhan` 仓库上走一遍「改一行 → commit → push → 在网页看到 diff」，
   再回到 fork 的副本上试一次，把"推自己仓库"和"推他人仓库被拒"的差别亲手撞一次。
3. **做一个自己的小技能练手**：参考 neoskills 的 SKILL.md 写法，把我常做的"试卷照片→结构化文字
   整理"写成一个个人 SKILL.md，放到自己的仓库里——这是把"读懂别人仓库"变成"我也能产出"。
4. **排错能力清单化**：把这次遇到的"clone 超时/直连不通"记进自己的排错手册：
   ① 先 `ping`/小请求测连通；② 换镜像源（jsDelivr / gitee 镜像）；③ 检查代理；④ 再决定是否换网络。

## 六、一句话收获

> C5A 让我明白：GitHub 的门槛不是"会不会点按钮"，而是"我能不能读懂一个陌生仓库、
> 并诚实地说清楚哪些我做到了、哪些还没做"。工程素养，先从诚实和证据开始。

---

## 证据更新（2026-11-07 18:10）

本节是对上文的时效更正：上文「截图待本人补拍」「fork 与 PR 未做」的表述，已被实际执行取代。

2026-11-07 17:47–17:55，本人（GitHub 账号 `yihan110`）在本机真实操作并截图，五张已放入
`阮依涵_C5A_screenshots/`，逐张画面已核验：

| 文件 | 画面内容（已核验） |
|---|---|
| `01_neoskills仓库页.png` | `github.com/neolaf2/neoskills`，MIT License、19 forks、40 Commits、目录树 |
| `02_git提交历史与分支.png` | 终端 `git log -2 --oneline` / `git branch -vv` / `git status -sb`，可见本人 commit `5294a81` 位于 `ruanyihan/readme-note` 分支 |
| `03_fork成功.png` | `github.com/yihan110/neoskills`，顶部 `forked from neolaf2/neoskills`，含 Sync fork / Contribute |
| `06_PR页面.png` | `github.com/yihan110/neoskills/pull/1`，标题 `Add Learning Note section for C5A challenge`，状态 Open，`1 commit from ruanyihan/readme-note` |
| `06_分支与PR对比.png` | 分支与 PR 的对比视图 |

仍未拍摄（可选项，不影响必答四问）：`01_账号主页.png`、`02_个人仓库README.png`。
以上图片未做任何合成、拼接或挪用。
