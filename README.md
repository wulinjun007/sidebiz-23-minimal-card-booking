# 方向 23｜极简个人名片 / 服务预约页模板

在线页面：https://wulinjun007.github.io/sidebiz-23-minimal-card-booking/

- 页面上的生成器：填表 → 实时预览 → 导出单文件 HTML / vCard / 二维码 SVG。3 套版式（居中名片、左右分栏、账簿清单），3 种油墨色。
- 预约只做发起：邮件链接、你自己的外部预约链接、或不提交数据的表单示例。不接支付，不收集访客数据。
- 示例人物「林知夏」、案例、example.com 邮箱全部虚构。价格为建议值，判断标推断。
- 完整报告：report.md；去 AI 味记录：iterations/ROUND_LOG.md。

## 页面包装（2026-12-18 改版）

Apple Keynote / appleslides.com 风格的深色 Bento 包装：系统字体（SF Pro / PingFang SC，零外链字体）、24px 圆角卡片、手机实时预览、排行榜条形图、定价卡、7 天时间线、三分支流程、风险筛选、验证 KPI 与动效 token 表。

- 新增 No.05「全球坐标：同类产品与设计参考」：Linktree / Bento / Carrd / Cal.com / Beacons / Notion Sites 定位；Apple HIG、GitHub Primer、shadcn/ui、Radix Primitives、Motion、Geist、Material 3、Polaris 的参考点；以及这次包装的视觉 / 信息 / 动效 / 去 AI 味规则。
- 动效：120ms 按压、180ms 悬停、280ms 状态、420–700ms 一次性入场（位移 12px，60ms 阶梯），只动 opacity / transform；`prefers-reduced-motion` 直接显示终态。
- 无外部请求：字体、样式、图标、二维码、vCard、图片全部内联；主页面 axe critical / serious / moderate / minor 均为 0，375px 横向溢出 0px。

## 文件

- lib/cardkit-core.js：生成核心（MIT），浏览器和 Node 通用
- lib/qrcode.js：kazuhikoarase/qrcode-generator 2.0.4（MIT，原版权头保留）
- app.js、site.js、tpl/tool.html：页面生成器 + 页面交互（滚动入场、目录高亮、进度条、风险筛选、复制）
- styles.css：深色 Apple Keynote / Bento 样式与动效 token
- _gen_site.py、_report.py、_content*.py：生成 index.html、report.md（_content4.py 为 No.05 内容）
- trials/：t1_core.js（单测）、t2_top3.mjs（Top 3 仓库实测）、t5_tool.mjs（页面端到端 + axe + 375px），结果在 *_out.json
- 配图三张为 AI 生成，压缩后以 base64 放在 assets-data-*.js，全部标注「AI 生成 · 氛围示意」；diagrams/ 与 media/ 为旧版 SVG 图表，页面已改用 HTML/CSS 直接渲染

## 复现

```
cd trials && npm i playwright-core@1.66 axe-core jsqr qrcode-generator vcards-js ical.js
git clone https://github.com/sethcottle/littlelink
node t1_core.js && node t2_top3.mjs && node t5_tool.mjs
python3 _gen_site.py
```
