# 阮依涵 C6 App 链接

> 作品：**学无止境 ENDLESS · AI 面试陪练官**
> 源码：`https://github.com/yihan110/tiaozhan/tree/main/C6/xuewuzhijing`

## 一句话产品说明

打开浏览器就能练求职面试 / 考研复试 / 考公申论 / 考研英语的 AI 陪练工具：选赛道作答，本地规则引擎当场给五维诊断与复盘；配置自己的大模型 Key 后，由模型驱动追问、评分与整场报告。无需注册，离线可跑。

## 访问方式

### 本地运行（已验证）

- 方式一：双击 `xuewuzhijing/学无止境-AI面试陪练官.html`，浏览器直接打开。
- 方式二（语音识别更稳）：运行 `xuewuzhijing/serve.ps1` 或双击 `启动-本地服务.bat`，访问 `http://localhost:8080/`。

### 公网托管（待开通，尚未产生真实公网 URL）

本作品是零依赖纯静态站点，可直接用 GitHub Pages 托管。仓库已是公开仓库 `yihan110/tiaozhan`，在仓库 **Settings → Pages → Source 选 main 分支 / root 目录** 开启后，主程序可通过以下规则访问（路径含中文文件名，浏览器会自动编码）：

```
https://yihan110.github.io/tiaozhan/C6/xuewuzhijing/学无止境-AI面试陪练官.html
```

> ⚠️ 说明：截至 2026-11-30，Pages 尚未在仓库 Settings 开启，**上面是开通后的 URL 规则，不是已生效的公网地址**；开通并确认可公开访问后，把实测可打开的链接回填到本文件。也可改用 Vercel / Netlify 拖拽静态文件托管。

## 安全口径

- 大模型 Key 只在页面设置页填入，存浏览器 `localStorage`，只在本机与模型服务商之间传递，不经任何中间服务器，**不写进代码仓库**。
- 仓库内只有 `.env.example` 模板，无明文 Key。

## 当前本机验证状态

- 主程序单文件 HTML 可直接打开；本地静态服务 `localhost:8080` 可起。
- 三套自动化测试 407 项全过，记录见 `docs/xuewuzhijing_test_console_2026-11-30.txt`。
- 浏览器端完整页面实拍与 30–60 秒 demo 视频待补（见 AAR 缺口清单）。
