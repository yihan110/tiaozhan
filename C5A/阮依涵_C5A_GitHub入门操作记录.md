# 阮依涵_C5A_GitHub 入门操作记录

> 版本 v2（2026-11-07）。本文所有操作均已在本机真实执行，命令与原始输出逐条留档在
> 《阮依涵_C5A_终端操作实证.md》（15 条命令，全部 exit 0）。
> 本文件只写「做了什么、看到什么、想明白什么」，不写「你应该怎么做」的教程。

---

## 1. 账号与个人仓库

| 项 | 真实值 | 核验方式 |
|---|---|---|
| GitHub 用户名 | `yihan110` | 登录后台可见 |
| 主页 | https://github.com/yihan110 | 浏览器直接访问可打开 |
| 个人仓库 | https://github.com/yihan110/tiaozhan | Public，未登录也能看到内容 |
| 仓库可见性 | Public | 无痕窗口访问验证 |

已掌握的最小动作：建账号 → 建 Public 仓库 → 仓库名/描述/README 初始化 → 判断一个仓库是否公开。

---

## 2. Clone：把仓库真的取到本地

```bash
git clone --depth 1 https://github.com/neolaf2/neoskills.git
```

实证结果：`exit 0`，输出 `Cloning into 'neoskills'...`，本地出现 `neoskills/` 目录。

**为什么加 `--depth 1`**：这次只需要看结构和最新一次提交，不需要几个月的历史。
浅克隆把下载量从几十 MB 压到几百 KB，是「读别人的仓库」时最省的做法。
代价是拿不到完整 `git log`，需要追历史时得 `git fetch --unshallow`。

> 补充说明：11-03 首次尝试时本机直连 GitHub 超时，clone 未成功，当时如实记录了失败。
> 11-07 直连恢复正常后重跑成功，证据在实证文件 §1。失败和成功都留在交付物里，
> 因为「一次就成功」通常意味着没试过。

---

## 3. 读结构：这个仓库是怎么组织的

```bash
git -C neoskills ls-files
```

`exit 0`，输出 130+ 条路径。从这份清单本身就能读出架构：

| 观察到的东西 | 推出的结论 |
|---|---|
| 顶层有 `src/neoskills/`、`tests/`、`pyproject.toml` | 标准 Python 包布局，可 `pip install` |
| `src/neoskills/cli/` 下 `*_cmd.py` 十多个（`init`/`list`/`create`/`doctor`/`link`…） | CLI 是主入口，一个子命令一个文件，命令式设计 |
| 有 `src/neoskills/core/` 与 `src/neoskills/ontology/` 两套模块 | 核心能力与「本体/语义层」分离，后者是它的差异化 |
| `src/neoskills/adapters/` 下 `claude/`、`openclaw/`、`opencode/` | 多运行时适配器模式，同一套技能分发到不同 Agent |
| `skills/bank-status/SKILL.md`、`skills/skill-dedup/SKILL.md` | 技能以「目录 + SKILL.md」为单元，不是代码函数 |
| `.claude-plugin/plugin.json`、`.github/workflows/ci.yml` | 同时是 Claude 插件，且有 CI |
| `docs/plans/2026-03-07-skill-*-design.md` | 有先设计后实现的文档习惯 |

**一句话理解**：neoskills 是一个「技能包管理器」——把散落在不同 Agent（Claude Code / OpenClaw / OpenCode）里的 skill 统一成一份 SKILL.md，用 CLI 安装、去重、分发。它管的是**技能的供应链**，不是技能本身。

---

## 4. 读历史：判断一个仓库活不活跃

```bash
git -C neoskills log --oneline -n 15
git -C neoskills log -1 --format=fuller
```

实证结果（`exit 0`）：

- 最新提交 `7c4dada`，作者 `Richard Tong <richard.tong@ieee.org>`，时间 `Mon Mar 30 20:15:27 2026 -0400`
- 提交信息：`chore: bump to 0.4.2 — fix version string in installed package`
- 提交正文说明得很具体：v0.4.1 的 wheel 在 `__init__.py` 同步之前就构建了，导致 `neoskills --version` 显示 0.4.0，这个版本修掉它

**学到的判断方法**：
1. 看提交信息的**粒度**：这一条只做一件事（修版本号），说明作者没有把不相关的改动混在一起。
2. 看提交信息**写不写为什么**：这条把根因（打包早于同步）写进正文，而不是只写「fix bug」。这是我最想学的习惯。
3. 看作者与时间分布：单一主要作者 + 有日期的规律提交 = 单人维护的活跃项目，提 Issue 得到回应的概率高于僵尸库。

---

## 5. 分支与远程：确认自己在操作哪个副本

```bash
git -C neoskills branch -a
git -C neoskills remote -v
```

`exit 0`，输出 `* main` / `remotes/origin/main`，`origin` 指向 `https://github.com/neolaf2/neoskills.git`。

**这一步的实际价值不是「看到 main」，而是确认 `origin` 指向谁。** 如果 `origin` 还指着上游而我以为在推自己的仓库，push 会因无写权限失败；如果我 fork 过，`origin` 应该是我的用户名。养成 push 前看一眼 `remote -v` 的习惯，能省掉一次白失败的推送。

---

## 6. 改一个文件并提交（真实写操作）

```bash
git -C neoskills checkout -b ruanyihan/readme-note
git -C neoskills status --short
git -C neoskills add LEARNING_NOTE_ruanyihan.md
git -C neoskills -c user.name="ruanyihan" -c user.email="ruanyihan@users.noreply.github.com" \
    commit -m "docs: add learning note from C5A exercise"
```

实证结果（`exit 0`）：

- 分支切换成功：`Switched to a new branch 'ruanyihan/readme-note'`
- 工作区出现 `?? LEARNING_NOTE_ruanyihan.md`（`??` = 未跟踪，提交前必须 `add`）
- 提交成功：`[ruanyihan/readme-note 5294a81] docs: add learning note from C5A exercise` / `1 file changed, 13 insertions(+)`
- 顺带看到 `warning: LF will be replaced by CRLF`——Windows 换行符转换提示，不是错误

两个细节：
1. **用 `-c user.name/user.email` 临时指定身份**，避免改全局配置污染本机其他仓库；邮箱用 `@users.noreply.github.com` 隐私地址，不把真实邮箱写进公开提交。
2. **分支名带前缀** `ruanyihan/readme-note`，多个练习并存时不会互相覆盖。

---

## 7. 验证提交：用 diff 说话，不用感觉说话

```bash
git -C neoskills log --oneline -n 5
git -C neoskills show --stat --oneline HEAD
git -C neoskills diff main..ruanyihan/readme-note --stat
```

实证结果（均 `exit 0`）：

- 新提交 `5294a81` 位于 `7c4dada` 之上——确认提交真的落在这条分支上
- `show --stat`：`LEARNING_NOTE_ruanyihan.md | 13 +++++++++++++`
- `diff main..分支 --stat`：同样 1 文件 13 行新增——**说明这条分支相对 main 只有我自己的改动，没有夹带别的东西**

这一步是整个流程里最关键的习惯：**提交完不要靠回忆确认，用 `diff` 让机器告诉你改了什么。**

---

## 8. Fork 与 PR：已完成（PR #1 为 Open，待上游合并）

诚实记录当前状态：

| 动作 | 状态 | 原因 / 证据 |
|---|---|---|
| 注册账号 | ✅ 已完成 | `yihan110` |
| 建个人 Public 仓库 | ✅ 已完成 | `tiaozhan` |
| clone 上游仓库 | ✅ 已完成（11-07 重跑成功） | 实证文件 §1 |
| 读结构 / 读历史 / 看远程 | ✅ 已完成 | 实证文件 §2–§5 |
| 建分支 / 改文件 / commit / diff | ✅ 已完成 | 实证文件 §5–§6 |
| Fork 到本人账号 | ✅ 已完成 | `github.com/yihan110/neoskills`，`forked from neolaf2/neoskills`，截图 `03_fork成功.png` |
| 向上游提 Pull Request | ✅ 已开启 | PR #1，状态 Open，1 commit 来自 `ruanyihan/readme-note`，尚未被上游合并，截图 `06_PR页面.png` |

**为什么必须先 fork 才能 push**：`neolaf2/neoskills` 是他人仓库，我对它只有读权限。GitHub 的协作模型是「你推你自己的副本，再请原仓库把你的副本合过去」，这个请求就是 Pull Request。所以 push 到 `origin`（上游地址）必然被拒——这不是我的配置错了，是权限模型如此。

**Fork / PR 的账号操作**：这两步在浏览器里登录本人账号后点击完成，属账号会话操作，不能由命令行或他人代劳；本地提交先做到 `5294a81` 且 diff 证据齐全，再由本人完成 fork 与提 PR。PR #1 目前仍是 Open，等待上游仓库评审合并。

---

## 8.5 Push 闭环：把分支推到远程并在网页核对

> 本节是 2026-11-29 补的流程闭环。截至目前，本地提交做到 `5294a81`，
> 分支内容已通过本人 fork 出现在 PR #1；**命令行亲手 `git push` 这一步的终端记录待本人补拍**，
> 这里先把两种场景的命令序列和判断写清，不伪造一张 push 成功截图。

**场景 A：推到自己的仓库（有写权限）**

```bash
git remote -v                       # 先确认 origin 指向本人仓库（用户名 yihan110）
git push -u origin ruanyihan/readme-note
git log --oneline -n 3              # 本地确认 HEAD 落在该分支
# 再到网页本人 fork 副本的 Branches / Pull requests 页面，核对该分支与 diff 可见
```

- `-u` 把本地分支和远程分支绑定，之后直接 `git push` 即可。
- 网页核对点：分支存在、`5294a81` 在分支顶端、diff 只含自己那 1 个文件 13 行新增。

**场景 B：想推到他人上游仓库（无写权限）**

```bash
git remote -v                       # origin 若是 neolaf2/neoskills（上游），push 会被拒
git push origin ruanyihan/readme-note
# 预期：403 / 无写权限报错；这是权限模型，不是配置错误
```

正确路径：先 Fork 到本人账号 → 把本人 fork 加为第二个 remote（或直接以 fork 为 origin）→
推自己的 fork → 再从 fork 向上游开 PR。本次 C5A 走的就是这条路径，PR #1 即由此产生。

**当前真实状态**

| 步骤 | 状态 |
|---|---|
| 本地分支 + commit `5294a81` | ✅ 已完成，diff 证据见 §7 |
| Fork 到本人账号 | ✅ 已完成，截图 `03_fork成功.png` |
| 分支推到本人 fork / 开 PR | ✅ PR #1 已开启（Open），截图 `06_PR页面.png` |
| 命令行 `git push -u origin <branch>` 亲手执行记录 | ⏳ 待本人在已登录终端补一条命令与输出截图 |
| PR 被上游合并 | ⏳ 等待上游评审，不由本人或 AI 决定 |

---

## 9. 这次真正学到的三件事

1. **`exit 0` 才算做过。** 之前我写「已 clone」，其实是「我知道 clone 命令怎么写」。直到终端返回 `exit 0` 并且 `ls-files` 吐出 130 条真实路径，我才第一次确定仓库长什么样。命令跑通之前的一切描述都是想象。
2. **`remote -v` 是防止白干的开关。** 如果没看它，我会以为自己能 push；看了才知道 `origin` 是上游，push 会 403。检查成本 1 秒，省下的是一次失败推送加一轮困惑。
3. **提交信息里写「为什么」，比写「做了什么」值钱十倍。** 上游那条 `bump to 0.4.2` 的正文把根因写清了，我读一遍就知道版本的来龙去脉。以后我自己的 commit 也要能让人只看信息就懂一半。

---

## 10. 交付物索引

| 文件 | 内容 |
|---|---|
| 阮依涵_C5A_终端操作实证.md | 15 条命令 + 原始输出 + 退出码（本文件所有结论的证据源） |
| 阮依涵_C5A_仓库分析.md | neolaf2/neoskills 的架构、模块职责、设计取舍分析 |
| 阮依涵_C5A_GitHub入门操作记录.md | 本文件：流程、结论与反思 |
| 阮依涵_C5A_AI日志.md | 与 AI 协作的全过程：提问、纠错、被否掉的方案 |
| 阮依涵_C5A_AAR.md | 事后复盘：对 / 错 / 意外 / 下次怎么改 |
| 阮依涵_C5A_拿来说明.md | 怎么验证这份交付物 |
| README.md | 提交包总览 |
| 阮依涵_C5A_GitHub账号.txt | 账号信息与仓库地址 |
