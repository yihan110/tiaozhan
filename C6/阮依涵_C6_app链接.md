# 阮依涵 C6 App 链接

> 作品：**学无止境 ENDLESS · AI 面试陪练官**
> 源码：`https://github.com/yihan110/tiaozhan/tree/main/C6/xuewuzhijing`

## 一句话产品说明

打开浏览器就能练求职面试 / 考研复试 / 考公申论 / 考研英语的 AI 陪练工具：选赛道作答，本地规则引擎当场给五维诊断与复盘；配置自己的大模型 Key 后，由模型驱动追问、评分与整场报告。无需注册，离线可跑。

## 访问方式

### 公网地址（已上线，2026-11-30 实测可公开访问）

GitHub Pages 静态托管，免登录、无需注册即可体验核心功能：

- 编码后可直接点击的链接：
  https://yihan110.github.io/tiaozhan/C6/xuewuzhijing/%E5%AD%A6%E6%97%A0%E6%AD%A2%E5%A2%83-AI%E9%9D%A2%E8%AF%95%E9%99%AA%E7%BB%83%E5%AE%98.html
- 原始路径（浏览器会自动编码中文文件名）：
  `https://yihan110.github.io/tiaozhan/C6/xuewuzhijing/学无止境-AI面试陪练官.html`

> 实测记录：2026-11-30 经 GitHub Pages 构建完成（status=built），上述主程序 URL 返回 HTTP 200，页面标题「学无止境 ENDLESS · AI 面试陪练官」；站点根目录 `https://yihan110.github.io/tiaozhan/` 未放置 index 页，入口即上面的主程序子路径。

### 本地运行（已验证）

- 方式一：双击 `xuewuzhijing/学无止境-AI面试陪练官.html`，浏览器直接打开。
- 方式二（语音识别更稳）：运行 `xuewuzhijing/serve.ps1` 或双击 `启动-本地服务.bat`，访问 `http://localhost:8080/`。

## 安全口径

- 大模型 Key 只在页面设置页填入，存浏览器 `localStorage`，只在本机与模型服务商之间传递，不经任何中间服务器，**不写进代码仓库**。
- 仓库内只有 `.env.example` 模板，无明文 Key。

## 当前本机验证状态

- 公网主程序 URL 已上线并实测 200；本地静态服务 `localhost:8080` 可起。
- 三套自动化测试 407 项全过，记录见 `docs/xuewuzhijing_test_console_2026-11-30.txt`。
- Demo 视频：`阮依涵_C6_demo.mp4`，45.0 秒，H.264 + AAC 双声道，960×576，演示工作台入口 → 作答对话 → 能力雷达诊断链路。
- 浏览器配 Key 真实调用截图、群内真实试用反馈待补（见 AAR 缺口清单）。
