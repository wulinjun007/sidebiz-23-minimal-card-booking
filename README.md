# 方向 23｜极简个人名片 / 服务预约页模板

在线页面：https://wulinjun007.github.io/sidebiz-23-minimal-card-booking/

- 页面上的生成器：填表 → 实时预览 → 导出单文件 HTML / vCard / 二维码 SVG。3 套版式（居中名片、左右分栏、账簿清单），3 种油墨色。
- 预约只做发起：邮件链接、你自己的外部预约链接、或不提交数据的表单示例。不接支付，不收集访客数据。
- 示例人物「林知夏」、案例、example.com 邮箱全部虚构。价格为建议值，判断标推断。
- 完整报告：report.md；去 AI 味记录：iterations/ROUND_LOG.md。

## 文件

- lib/cardkit-core.js：生成核心（MIT），浏览器和 Node 通用
- lib/qrcode.js：kazuhikoarase/qrcode-generator 2.0.4（MIT，原版权头保留）
- app.js、tpl/tool.html：页面生成器
- _gen_site.py、_report.py、_content*.py：生成 index.html、report.md、diagrams/*.svg
- trials/：t1_core.js（单测）、t2_top3.mjs（Top 3 仓库实测）、t5_tool.mjs（页面端到端 + axe + 375px），结果在 *_out.json
- 配图三张为 AI 生成，压缩后以 base64 放在 assets-data-*.js；原图和截图只保存在本地工作目录（推送工具只支持文本文件）

## 复现

```
cd trials && npm i playwright-core@1.66 axe-core jsqr qrcode-generator vcards-js ical.js
git clone https://github.com/sethcottle/littlelink
node t1_core.js && node t2_top3.mjs && node t5_tool.mjs
```
