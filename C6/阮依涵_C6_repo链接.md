# 阮依涵 C6 Repo 链接

## 源码仓库

```
GitHub 仓库：https://github.com/yihan110/tiaozhan
作品目录：  https://github.com/yihan110/tiaozhan/tree/main/C6/xuewuzhijing
公网站点：  https://yihan110.github.io/tiaozhan/C6/xuewuzhijing/%E5%AD%A6%E6%97%A0%E6%AD%A2%E5%A2%83-AI%E9%9D%A2%E8%AF%95%E9%99%AA%E7%BB%83%E5%AE%98.html
```

> 站点由 GitHub Pages 以 main 分支 / 根目录静态托管，2026-11-30 构建完成并实测可公开访问。

## 目录内容

| 路径 | 说明 |
|---|---|
| `C6/xuewuzhijing/学无止境-AI面试陪练官.html` | 作品主程序（单文件，零依赖） |
| `C6/xuewuzhijing/mcp-server.js` | stdio MCP 服务，复用同一套引擎 |
| `C6/xuewuzhijing/tests/` | 三套 Node 测试：smoke / feature / ai |
| `C6/xuewuzhijing/docs/` | 技术文档、评分对照、版本改造记录 |
| `C6/docs/xuewuzhijing_test_console_2026-11-30.txt` | 407 项测试复跑控制台记录 |

## 提交与历史说明（如实）

- 作品源码随 Elite20 主仓库 `tiaozhan` 一并提交到 `main` 分支。
- 作品在开发期另有本地 Git 提交史（6 次分段提交：脚手架 → 引擎 → 测试 → 文档 → AI 层 → MCP），位于原开发目录；未单独推送到新的远端仓库。评审可见的提交以本主仓库为准。
- 若赛项要求"独立公开仓库 + 完整 Git 历史"，可后续把 `xuewuzhijing/` 拆为独立仓库并保留本地提交史，再回填本文件链接。

## 安全口径

- 🔐 仓库内不含任何真实 API Key；`.env` / `*.key` / `*.pem` 已被 `.gitignore` 排除，仅保留 `.env.example` 模板。
- 大模型 Key 在浏览器本地填入，不入库、不进代码。
