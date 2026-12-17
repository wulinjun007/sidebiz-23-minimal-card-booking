# -*- coding: utf-8 -*-
# 第 4 部分：全球同类产品、设计规范参考与本次包装规则（No.05）
BENCH_NOTE = "这一节回答两个问题：同类产品在全球做到哪一步？这次改版的视觉与动效参考了哪些公开规范？产品数据来自公开报道、第三方统计与 GitHub，未独立复核，只作定位参考。"

PRODUCTS = [
    ("Linktree", "链接聚合", "约 80% link-in-bio 份额 · 7000 万+ 用户",
     "第三方统计与公开报道，未独立复核",
     "免费链接列表的默认答案。23 不抢入口，收费放在「服务 + 报价 + 预约」的结构化与代部署。",
     "neutral", "https://linktr.ee"),
    ("Bento", "Bento 网格个人页", "2024 被 Linktree 收购 · 2026-02-13 关停",
     "关停后页面与数据被删除",
     "平台依赖是真实风险。导出单文件 HTML 可以搬走，是可迁移性卖点。",
     "danger", ""),
    ("Carrd", "一页式建站", "Pro 约 $9–49 / 年 · 0.7% 份额",
     "公开定价与第三方统计，未独立复核",
     "低价一页建站的天花板明显：模板单独卖很难溢价，代部署和文案才是收费点。",
     "info", "https://carrd.co"),
    ("Cal.com", "开源预约排期", "GitHub 5 万+ star（见 No.03）",
     "GitHub API 读数 2026-12-17",
     "需要完整排期就用它；23 只做「发起预约」，用外部链接接过去。",
     "neutral", "https://github.com/calcom/cal.com"),
    ("Beacons", "创作者商业主页", "链接 + 商店 + 邮件打包",
     "公开产品信息",
     "个人主页在往「经营入口」走；个人阶段不做支付与交易，守住边界。",
     "neutral", "https://beacons.ai"),
    ("Notion Sites", "文档转公开页", "非技术用户留在熟悉工具里",
     "公开产品信息",
     "代部署的价值高于模板文件本身：帮买家把内容填好、发布好。",
     "neutral", "https://www.notion.com/product/sites"),
]

DESIGN_REFS = [
    ("Apple HIG", "规范", "清晰、克制、留白；44px 最小点击区；层级靠字号与间距，不靠堆装饰。",
     "https://developer.apple.com/design/human-interface-guidelines/", "Apple HIG"),
    ("GitHub Primer", "设计系统", "语义化 token、焦点环和状态色；深色主题先定对比度再定色相。",
     "https://github.com/primer", "github.com/primer"),
    ("shadcn/ui", "组件", "可组合、可读源码的组件写法；hover / active / disabled 状态写全。",
     "https://github.com/shadcn-ui/ui", "github.com/shadcn-ui/ui"),
    ("Radix Primitives", "无样式组件", "键盘、焦点与 ARIA 先于样式；分段控件与开关用原生输入承载。",
     "https://github.com/radix-ui/primitives", "github.com/radix-ui/primitives"),
    ("Motion", "动效", "只动 transform / opacity；入场快、收尾慢；退出比进入更快。",
     "https://github.com/motiondivision/motion", "github.com/motiondivision/motion"),
    ("Vercel Geist", "字体与系统", "等宽数字、紧凑标题字距、低饱和中性色；细节靠 1px 边线和小字。",
     "https://github.com/vercel/geist-font", "github.com/vercel/geist-font"),
    ("Material 3", "规范", "动效时长与缓动分级（短 / 中 / 长），滚动驱动用线性。",
     "https://github.com/material-components", "github.com/material-components"),
    ("Shopify Polaris", "设计系统", "内容优先的卡片密度、清晰的操作主次、可访问性写进组件默认值。",
     "https://github.com/Shopify/polaris", "github.com/Shopify/polaris"),
]
MORE_REFS = ["Fluent 2", "Carbon", "Spectrum", "Atlassian Design System", "Chakra UI", "MUI Base UI",
             "Headless UI", "Tailwind CSS", "Storybook", "Style Dictionary"]

PACK_RULES = [
    ("01", "视觉", "深色 Keynote 舞台 + 24px 圆角 Bento 卡 + 系统字体（SF Pro / PingFang SC，零外链字体）+ 大标题紧字距 + 等宽数字。"),
    ("02", "信息", "一屏一事；数字先行；表格改成可扫的卡片、条形图、时间线与流程；推断与建议值显式标注。"),
    ("03", "动效", "只做反馈与入场，不做装饰；悬停 ≤ 180ms，按压 120ms；入场 420–700ms 且只播一次；尊重 prefers-reduced-motion。"),
    ("04", "去 AI 味", "无外链字体、无 emoji、无紫色渐变堆叠、无装饰大图替代真实界面、不写无法验证的断言、组件的每个状态都写全。"),
]

MOTION_ROWS = [
    ("120ms", "按钮按压、开关切换", "cubic-bezier(0.4, 0, 0.2, 1)"),
    ("180ms", "悬停抬升、分段控件", "cubic-bezier(0.4, 0, 0.2, 1)"),
    ("280ms", "卡片边框、状态切换", "cubic-bezier(0.4, 0, 0.2, 1)"),
    ("420–700ms", "滚动入场（一次性，位移 12px）", "cubic-bezier(0.16, 1, 0.3, 1)"),
]

FAIL_FIX = [
    ("vCard 转义",
     "ical.js 读回自写 vCard 的 FN 是「王\\;小,明」：单值字段不该转义分号。改成只在复合字段 N 里转义，t1 加 1 项检查。"),
    ("页脚对比度",
     "导出页底部小字对比度 4.32，低于 4.5：axe 报 serious。改深颜色后 3 套版式都是 0。"),
    ("空链接报错",
     "t5 里主页面 axe 报 1 个 link-name：下载时临时插入的空链接。改成不挂到页面上。"),
]
