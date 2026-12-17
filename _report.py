# -*- coding: utf-8 -*-
# 生成 report.md（和页面同一份数据）
import os
from _content import *
from _content2 import *
from _content3 import *
from _content4 import *
BT = chr(96)
def T(head, rows):
    s = "| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n"
    for r in rows: s += "| " + " | ".join(str(x).replace("|", "/").replace("\n", " ") for x in r) + " |\n"
    return s + "\n"
def write(ROOT, RANKED, t2, jl, sh, total):
    L = ["# %s — 完整报告\n" % TITLE, "在线页面：%s  \n仓库：%s\n" % (URL, REPO), "> 示例人物、案例、邮箱全部虚构；价格为建议值，判断标推断；时间为上海时间。三张配图为 AI 生成。\n",
         "## 01 需求重写与 ①–⑤\n", "**结论：** %s\n" % CONCLUSION, "### 先问 4 个问题\n"]
    for q, a in EXPERT_Q: L.append("- **%s** %s" % (q, a))
    L += ["", "### 重写后的需求\n", REWRITE + "\n", "### 和 02、03 的分工\n", T(["方向", "做什么", "和 23 的边界"], SPLIT),
          "### ① 三类客户与付费触发点\n", T(["客户", "要展示什么", "怎么接预约", "付费触发点（推断）", "结论"], AUDIENCE),
          "### ② MVP 与不做清单\n", T(["模块", "内容"], MVP_MODULES), T(["版式", "适合谁"], MVP_LAYOUTS), T(["部署方式", "说明"], MVP_DEPLOY), "不做：\n", "\n".join("- " + x for x in NOT_DO) + "\n",
          "### ③ 定价阶梯（建议值）\n", T(["档位", "价格（建议值）", "包含", "修改与售后边界"], PRICING), PRICING_NOTE + "\n",
          "### ④ 7 天验证\n", T(["天", "做什么", "完成标准"], PLAN), "- " + SUCCESS, "- " + STOP + "\n",
          "### ⑤ 标题、演示结构、风险\n", "\n".join("%d. %s" % (i, t) for i, t in enumerate(TITLES, 1)) + "\n", "演示 6 张图：\n", "\n".join("- " + x for x in DEMO) + "\n", T(["风险", "怎么处理"], RISKS_SHORT),
          "### 需要你本人确认\n", "\n".join("- " + x for x in CONFIRM) + "\n",
          "## 02 四档年薪的 AI 思维（推断）\n", T(["档位", "怎么看这件事", "评估闭环", "对抗检查", "目标函数"], SALARY), SALARY_HMI + "\n",
          "## 03 GitHub 上的 20 个仓库\n", "评分：业务适配 40 / 本地远程协同 30 / 运行追踪恢复 20 / 维护许可 10（规则打分，推断）。许可、最新提交、star 为 2026-12-17 GitHub API 读数。\n",
          T(["#", "仓库", "许可", "最新提交（上海时间）", "★", "标签", "业务", "协同", "追踪", "维护", "总分", "用法", "注意"], [(i, r[0], r[1], r[2] + " " + sh(r[3]), r[4], r[5], r[6], r[7], r[8], r[9], total(r), r[11], r[12]) for i, r in enumerate(RANKED, 1)]),
          "每个仓库一张评分卡：diagrams/repo-01.svg … repo-20.svg；三分支图：media/branch.svg；总分图：media/scores.svg。\n"]
    if t2:
        ll = t2["tests"]["littlelink"]["w375"]; q = t2["tests"]["qr"]; vc = t2["tests"]["vcard"]; ours = t2["tests"]["ours"]
        L += ["### Top 3 实测\n", T(["仓库", "结果"], [
            ("sethcottle/littlelink @" + t2["versions"]["littlelink"], "375px：axe serious %d（颜色对比度），溢出 %d px，约 %d KB；本工具导出 3 套版式：serious %d，溢出 %s px" % (ll["axe"]["c"]["serious"], ll["overflowPx"], round(ll["approxBytes"] / 1024), sum(v["axe"]["c"]["serious"] for v in ours.values()), "/".join(str(v["overflowPx"]) for v in ours.values()))),
            ("kazuhikoarase/qrcode-generator " + t2["versions"]["qrcode-generator"], "; ".join("%d 字节→v%d %s" % (x["bytes"], x["version"], "解码一致" if x["decoded"] else "解码失败") for x in q) + "；2400 字节：" + t2["tests"]["qrOverflow"]),
            ("enesser/vCards-js " + t2["versions"]["vcards-js"], "ical.js 读回：自写 FN=%s，vCards-js FN=%s" % (vc["ours"].get("fn"), vc["theirs"].get("fn")))]),
            "复现：" + BT + "cd trials && git clone https://github.com/sethcottle/littlelink && npm i && node t2_top3.mjs" + BT + "\n",
            "### 首轮失败与修复\n", "- ical.js 读回自写 vCard 的 FN 带着反斜杠：单值字段不该转义分号，改成只在 N 里转义。\n- 导出页底部小字对比度 4.32 < 4.5，axe 报 serious；改深色后为 0。\n"]
    L += ["### 交付流程三分支\n", T(["分支", "流程"], BRANCH), "### 最值得移植的机制\n", PORT + "\n", "### 没有纳入\n", T(["仓库", "原因"], EXCLUDED),
          "## 04 第一性原理 7 问\n"] + ["%d. **%s** %s" % (i, q, a) for i, (q, a) in enumerate(PRINCIPLES, 1)] + ["", ACTION + "\n",
          "## 05 全球坐标：同类产品与设计参考\n", BENCH_NOTE + "\n",
          "### A 全球同类产品\n", T(["产品", "类别", "关键读数", "对我们的意义", "数据说明"], [(p[0], p[1], p[2], p[4], p[3]) for p in PRODUCTS]),
          "### B 设计规范与组件参考\n", T(["参考", "类型", "借了什么", "链接"], [(d[0], d[1], d[2], d[3]) for d in DESIGN_REFS]), "还参考：" + "、".join(MORE_REFS) + "\n",
          "### C 这次包装的规则\n", T(["#", "维度", "规则"], [(a, b, c) for a, b, c in PACK_RULES]), "动效 token：\n", T(["时长", "用在哪", "缓动"], MOTION_ROWS),
          "## 06 规模放大 100 倍（只分析，不改代码）\n", T(["放大什么", "先坏在哪", "以后怎么改"], SCALE),
          "## 07 20 项风险，对照 HMI 求职主线\n", T(["#", "风险", "后果", "对 HMI 主线", "处理"], [(i, r[0], r[1], HMI_LINK[i - 1], r[2]) for i, r in enumerate(RISKS20, 1)]),
          "## 08 20 个思维模型\n", T(["#", "模型", "怎么用"], [(i, a, b) for i, (a, b) in enumerate(MODELS, 1)]), "补充模型：\n", T(["模型", "怎么用"], EXTRA_MODELS),
          "## 09 去 AI 味\n", "见 iterations/ROUND_LOG.md。\n",
          "## 10 验证\n", "见页面 #verify；原始数据在 trials/t1_out.json、t2_out.json、t5_out.json。\n",
          "## AI 生成图片\n", "- media/hero-ai.jpg、media/layouts-ai.jpg、media/booking-ai.jpg（页面用压缩版 assets/*-sm.jpg，内嵌在 assets-data-*.js）。booking 图里的方块图案是 AI 画的，不是能扫的二维码。\n"]
    open(os.path.join(ROOT, "report.md"), "w", encoding="utf-8").write("\n".join(L))
