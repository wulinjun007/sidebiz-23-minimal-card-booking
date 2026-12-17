# -*- coding: utf-8 -*-
# 生成 index.html、report.md、diagrams/*.svg、media/branch.svg、media/scores.svg
import json, os, html, datetime
from _content import *
from _content2 import *
from _content3 import *
ROOT = os.path.dirname(os.path.abspath(__file__))
E = html.escape
INK, PAPER, RULE, MUTE, RED = "#3f4f22", "#f4f0e4", "#c9c2aa", "#5a574b", "#8a3b2a"
def sh(ts):
    t = datetime.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ") + datetime.timedelta(hours=8)
    return t.strftime("%Y-%m-%d %H:%M")
def total(r): return r[6] + r[7] + r[8] + r[9]
RANKED = sorted(REPOS, key=lambda r: -total(r))
def jl(p):
    p = os.path.join(ROOT, p)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None
def tw(s): return sum(13 if ord(c) > 127 else 7 for c in s)
def wrap(s, w):
    out, cur = [], ""
    for ch in s:
        if tw(cur + ch) > w: out.append(cur); cur = ch
        else: cur += ch
    if cur: out.append(cur)
    return out
# ---------- SVG ----------
def svg_repo(i, r):
    W, H = 560, 300
    name, lic, sha, ts, star, tag = r[0], r[1], r[2], r[3], r[4], r[5]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-label="%s 评分卡">' % (W, H, E(name)),
         '<rect width="%d" height="%d" fill="%s"/>' % (W, H, PAPER),
         '<rect x="10" y="10" width="%d" height="%d" fill="none" stroke="%s" stroke-width="1"/>' % (W - 20, H - 20, RULE),
         '<rect x="14" y="14" width="%d" height="%d" fill="none" stroke="%s" stroke-width="0.6"/>' % (W - 28, H - 28, INK),
         '<g font-family="Noto Serif SC, Songti SC, serif" fill="%s">' % INK,
         '<text x="32" y="48" font-size="13" fill="%s">No.%02d · 总分 %d</text>' % (MUTE, i, total(r)),
         '<text x="32" y="76" font-size="20" font-weight="700">%s</text>' % E(name.split("（")[0]),
         '</g><g font-family="Noto Sans SC, PingFang SC, sans-serif" font-size="13" fill="#2b2a24">',
         '<text x="32" y="100">%s · %s · 最新提交 %s（上海时间）</text>' % (E(lic.split("（")[0]), sha, sh(ts)),
         '<text x="32" y="120" fill="%s">★ %s（2026-12-17 API 读数）</text>' % (MUTE, format(star, ",")),
         '<rect x="%d" y="34" width="%d" height="22" fill="none" stroke="%s"/>' % (W - 42 - tw(tag), tw(tag) + 14, RED if tag == "实测通过" else INK),
         '<text x="%d" y="50" fill="%s">%s</text>' % (W - 35 - tw(tag), RED if tag == "实测通过" else INK, tag)]
    y = 146
    for lab, v, m in (("业务适配", r[6], 40), ("本地远程协同", r[7], 30), ("运行追踪恢复", r[8], 20), ("维护许可", r[9], 10)):
        o.append('<text x="32" y="%d">%s</text>' % (y + 11, lab))
        o.append('<rect x="140" y="%d" width="260" height="12" fill="none" stroke="%s" stroke-width="0.8"/>' % (y, RULE))
        o.append('<rect x="140" y="%d" width="%d" height="12" fill="%s"/>' % (y, round(260 * v / m), INK))
        o.append('<text x="410" y="%d">%d / %d</text>' % (y + 11, v, m)); y += 22
    y += 8
    for ln in wrap("用法：" + r[11], 490)[:2]: o.append('<text x="32" y="%d">%s</text>' % (y, E(ln))); y += 18
    for ln in wrap("注意：" + r[12], 490)[:2]: o.append('<text x="32" y="%d" fill="%s">%s</text>' % (y, RED, E(ln))); y += 18
    o.append("</g></svg>")
    return "".join(o)
def svg_branch():
    W, H = 760, 330
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-label="交付流程三分支：正常、超时、人工退回">' % (W, H),
         '<rect width="%d" height="%d" fill="%s"/>' % (W, H, PAPER),
         '<g font-family="Noto Sans SC, PingFang SC, sans-serif" font-size="13" fill="#2b2a24">',
         '<rect x="24" y="135" width="130" height="56" fill="#fffdf7" stroke="%s"/><text x="40" y="160">买家下单</text><text x="40" y="180" fill="%s">选档位</text>' % (INK, MUTE)]
    cols = [INK, "#9a7b1f", RED]
    for k, (lab, txt) in enumerate(BRANCH):
        y = 40 + k * 100
        o.append('<path d="M154,163 C190,163 190,%d 226,%d" fill="none" stroke="%s" stroke-width="1.6"/>' % (y + 34, y + 34, cols[k]))
        o.append('<rect x="226" y="%d" width="510" height="70" fill="#fffdf7" stroke="%s"/>' % (y, cols[k]))
        o.append('<text x="240" y="%d" font-family="Noto Serif SC, serif" font-size="15" font-weight="700" fill="%s">%s</text>' % (y + 22, cols[k], lab))
        for j, ln in enumerate(wrap(txt, 480)[:2]): o.append('<text x="240" y="%d">%s</text>' % (y + 42 + j * 18, E(ln)))
    o.append("</g></svg>"); return "".join(o)
def svg_scores():
    W, H = 760, 40 + 24 * len(RANKED)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-label="20 个仓库总分排序">' % (W, H), '<rect width="%d" height="%d" fill="%s"/>' % (W, H, PAPER),
         '<g font-family="Noto Sans SC, PingFang SC, sans-serif" font-size="12" fill="#2b2a24">']
    for i, r in enumerate(RANKED):
        y = 24 + i * 24; x = 300
        o.append('<text x="16" y="%d">%02d %s</text>' % (y + 12, i + 1, E(r[0].split("（")[0])))
        for v, m, c in ((r[6], 40, INK), (r[7], 30, "#6b7a45"), (r[8], 20, "#9a7b1f"), (r[9], 10, RED)):
            o.append('<rect x="%d" y="%d" width="%d" height="14" fill="%s"/>' % (x, y, v * 4, c)); x += v * 4
        o.append('<text x="%d" y="%d">%d</text>' % (x + 8, y + 12, total(r)))
    o.append("</g></svg>"); return "".join(o)
# ---------- HTML ----------
def table(head, rows, cls=""):
    h = '<div class="tw"><table class="%s"><thead><tr>%s</tr></thead><tbody>' % (cls, "".join("<th>%s</th>" % E(x) for x in head))
    for r in rows: h += "<tr>%s</tr>" % "".join("<td>%s</td>" % E(str(x)) for x in r)
    return h + "</tbody></table></div>"
def sec(id_, no, title, body):
    return '<section id="%s"><p class="no">No. %s</p><h2>%s</h2>%s</section>' % (id_, no, E(title), body)
def ul(items): return "<ul>%s</ul>" % "".join("<li>%s</li>" % E(x) for x in items)
def tool_html():
    return open(os.path.join(ROOT, "tpl/tool.html"), encoding="utf-8").read()
def verify_html():
    t1, t2, t5 = jl("trials/t1_out.json"), jl("trials/t2_out.json"), jl("trials/t5_out.json")
    rows = []
    if t1: rows.append(("t1 核心单测（Node）", "%d/%d 通过，其中负样本 %d 项" % (t1["pass"], t1["total"], t1["negatives"]), "trials/t1_out.json"))
    if t2:
        ll = t2["tests"]["littlelink"]["w375"]; ours = t2["tests"]["ours"]
        ser = sum(v["axe"]["c"]["serious"] + v["axe"]["c"]["critical"] for v in ours.values())
        rows.append(("t2 导出页 axe（3 套版式，375px）", "critical + serious 合计 %d；横向溢出 %s px；体积约 %s KB" % (ser, "/".join(str(v["overflowPx"]) for v in ours.values()), "/".join(str(round(v["approxBytes"] / 1024, 1)) for v in ours.values())), "trials/t2_out.json"))
        rows.append(("t2 对照 LittleLink（375px）", "axe serious %d（全部是颜色对比度）；横向溢出 %d px；页面加资源约 %d KB" % (ll["axe"]["c"]["serious"], ll["overflowPx"], round(ll["approxBytes"] / 1024)), "trials/t2_out.json"))
        q = t2["tests"]["qr"]
        rows.append(("t2 二维码容量（M 纠错）", "%d 种长度全部解码一致，最长 %d 字节为版本 %d；%s" % (sum(1 for x in q if x["decoded"]), q[-1]["bytes"], q[-1]["version"], "2400 字节超出容量，库会报错" if "throws" in t2["tests"]["qrOverflow"] else t2["tests"]["qrOverflow"]), "trials/t2_out.json"))
        vc = t2["tests"]["vcard"]
        rows.append(("t2 vCard 互读（ical.js 裁判）", "自写版读回 FN「%s」；vCards-js 版读回「%s」" % (vc["ours"].get("fn"), vc["theirs"].get("fn")), "trials/t2_out.json"))
    if t5:
        s = t5["summary"]
        rows.append(("t5 页面生成器（Chromium）", "%d/%d 项通过" % (s["passed"], s["checks"]), "trials/t5_out.json"))
        rows.append(("t5 axe 主页面", "critical %d，serious %d" % (s["axe"]["critical"], s["axe"]["serious"]), "trials/t5_out.json"))
        rows.append(("t5 手机宽度 375px", "主页面横向溢出 %d px" % s["overflow375"], "trials/t5_out.json"))
        rows.append(("t5 外部请求", "主页面只请求本站 %d 个来源" % s["origins"], "trials/t5_out.json"))
    h = "<p>只列能复现的检查。命令：<code>cd trials &amp;&amp; node t1_core.js &amp;&amp; node t2_top3.mjs &amp;&amp; node t5_tool.mjs</code></p>" + table(["检查", "结果", "原始数据"], rows)
    h += "<h3>没验证的</h3>" + ul(["真实成交、咨询量：没有任何样本，所有价格是建议值", "iOS / 安卓真机扫码和导入 vCard：未测，只用 jsQR 和 ical.js 验证", "国内网络访问 GitHub Pages 的速度：未测", "买家能否自部署：要靠 7 天验证"])
    return h
def rounds_html():
    rj = jl("iterations/rounds.json")
    if not rj: return "<p>见 iterations/ROUND_LOG.md。</p>"
    return "".join('<div class="round"><h3>%s</h3><p><b>发现：</b>%s</p><p><b>改动：</b>%s</p><p><b>结果：</b>%s</p></div>' % (E(r["title"]), E(r["found"]), E(r["fix"]), E(r["result"])) for r in rj)
def build():
    os.makedirs(os.path.join(ROOT, "diagrams"), exist_ok=True)
    for i, r in enumerate(RANKED, 1): open(os.path.join(ROOT, "diagrams/repo-%02d.svg" % i), "w", encoding="utf-8").write(svg_repo(i, r))
    open(os.path.join(ROOT, "media/branch.svg"), "w", encoding="utf-8").write(svg_branch())
    open(os.path.join(ROOT, "media/scores.svg"), "w", encoding="utf-8").write(svg_scores())
    t2 = jl("trials/t2_out.json")
    B = []
    B.append(sec("brief", "01", "需求重写与 ①–⑤", "<p class='lead'><b>结论：</b>%s</p>" % E(CONCLUSION) +
        "<h3>先问 4 个问题</h3>" + "".join("<div class='qa'><p class='q'>%s</p><p>%s</p></div>" % (E(q), E(a)) for q, a in EXPERT_Q) +
        "<h3>重写后的需求</h3><p>%s</p>" % E(REWRITE) + "<h3>和 02、03 的分工</h3>" + table(["方向", "做什么", "和 23 的边界"], SPLIT) +
        "<h3>① 三类客户与付费触发点</h3>" + table(["客户", "要展示什么", "怎么接预约", "付费触发点（推断）", "结论"], AUDIENCE) +
        "<h3>② MVP 与不做清单</h3>" + table(["模块", "内容"], MVP_MODULES) + table(["版式", "适合谁"], MVP_LAYOUTS) + table(["部署方式", "说明"], MVP_DEPLOY) +
        "<p><b>不做：</b></p>" + ul(NOT_DO) +
        "<h3>③ 定价阶梯（建议值）</h3>" + table(["档位", "价格（建议值）", "包含", "修改与售后边界"], PRICING) + "<p class='note'>%s</p>" % E(PRICING_NOTE) +
        "<h3>④ 7 天验证</h3>" + table(["天", "做什么", "完成标准"], PLAN) + "<p class='line ok'>%s</p><p class='line stop'>%s</p>" % (E(SUCCESS), E(STOP)) +
        "<h3>⑤ 标题、演示结构、风险</h3><ol>%s</ol>" % "".join("<li>%s</li>" % E(t) for t in TITLES) + "<p><b>演示 6 张图：</b></p>" + ul(DEMO) + table(["风险", "怎么处理"], RISKS_SHORT) +
        "<h3>需要你本人确认</h3>" + ul(CONFIRM) +
        "<div class='aiimgs'><figure><img id='layoutsImg' alt='示意图：三张不同版式的凸版校样（AI 生成）' width='900' height='675'><figcaption>示意图（AI 生成）：三套版式的氛围图，不是真实页面截图</figcaption></figure><figure><img id='bookingImg' alt='示意图：印着空白时段格子的预约单（AI 生成）' width='900' height='675'><figcaption>示意图（AI 生成）：图中的方块图案是 AI 画的，不是能扫的二维码</figcaption></figure></div>"))
    B.append(sec("salary", "02", "四档年薪的 AI 思维（推断）", table(["档位", "怎么看这件事", "评估闭环", "对抗检查", "目标函数"], SALARY) + "<p>%s</p>" % E(SALARY_HMI)))
    cards = "".join("<figure class='repo'><img src='diagrams/repo-%02d.svg' alt='%s 评分卡' loading='lazy' width='560' height='300'><figcaption><a href='https://github.com/%s' rel='noopener'>%s</a> — %s</figcaption></figure>" % (i, E(r[0]), E(r[0].split("（")[0]), E(r[0].split("（")[0]), E(r[10])) for i, r in enumerate(RANKED, 1))
    top = ""
    if t2:
        ll = t2["tests"]["littlelink"]["w375"]; q = t2["tests"]["qr"]; vc = t2["tests"]["vcard"]; ours = t2["tests"]["ours"]
        top = table(["仓库", "实测做了什么", "结果", "结论"], [
            ("sethcottle/littlelink @%s" % t2["versions"]["littlelink"], "本机克隆，Chromium 375px 打开，跑 axe，和本工具导出的 3 套版式对照", "LittleLink：axe serious %d（颜色对比度），溢出 %d px，约 %d KB；本工具导出页：serious 0，溢出 0，约 %s KB" % (ll["axe"]["c"]["serious"], ll["overflowPx"], round(ll["approxBytes"] / 1024), round(list(ours.values())[0]["approxBytes"] / 1024, 1)), "实测通过；学它的单文件思路，不学它的品牌配色"),
            ("kazuhikoarase/qrcode-generator %s" % t2["versions"]["qrcode-generator"], "6 种长度（%d–%d 字节）生成后用 jsQR 解码" % (q[0]["bytes"], q[-1]["bytes"]), "全部一致；1504 字节到版本 %d；2400 字节报错「%s」" % (q[-1]["version"], t2["tests"]["qrOverflow"].replace("throws: ", "")), "实测通过；二维码默认只放网址"),
            ("enesser/vCards-js %s" % t2["versions"]["vcards-js"], "同一份数据生成 vCard，用 ical.js %s 读回" % t2["versions"]["ical.js"], "两边 FN、邮箱、头衔、换行都读回原值；vCards-js 额外写入 REV 时间戳和 TYPE=HOME", "实测通过；保留自写版（浏览器可用、无时间戳）"),
        ])
    B.append(sec("github", "03", "GitHub 上的 20 个仓库", "<p>评分规则：业务适配 40 / 本地远程协同 30 / 运行追踪恢复 20 / 维护许可 10。分数是按规则打的主观分（推断）；许可、最新提交、star 都是 2026-12-17 通过 GitHub API 读取，时间换算为上海时间。</p>" +
        "<figure class='wide'><img src='media/scores.svg' alt='20 个仓库总分排序条形图' width='760' height='520'><figcaption>总分排序（四段颜色依次为四项分数）</figcaption></figure>" +
        "<h3>Top 3 实测</h3>" + top + "<p>复现：<code>cd trials &amp;&amp; git clone https://github.com/sethcottle/littlelink &amp;&amp; npm i &amp;&amp; node t2_top3.mjs</code></p>" +
        "<h3>首轮失败与修复</h3>" + ul(["ical.js 读回自写 vCard 的 FN 是「王\\;小,明」：单值字段不该转义分号。改成只在复合字段 N 里转义，t1 加 1 项检查。", "导出页底部小字对比度 4.32，低于 4.5：axe 报 serious。改深颜色后 3 套版式都是 0。", "t5 里主页面 axe 报 1 个 link-name：下载时临时插入的空链接。改成不挂到页面上。"]) +
        "<h3>交付流程三分支</h3><figure class='wide'><img src='media/branch.svg' alt='交付流程三分支：正常、超时、人工退回' width='760' height='330'></figure>" +
        "<h3>最值得移植的机制</h3><p>%s</p>" % E(PORT) +
        "<h3>20 张评分卡</h3><div class='repos'>%s</div>" % cards + "<h3>没有纳入</h3>" + table(["仓库", "原因"], EXCLUDED)))
    B.append(sec("principles", "04", "第一性原理 7 问", "".join("<div class='qa'><p class='q'>%d. %s</p><p>%s</p></div>" % (i, E(q), E(a)) for i, (q, a) in enumerate(PRINCIPLES, 1)) + "<p class='lead'>%s</p>" % E(ACTION)))
    B.append(sec("scale", "06", "规模放大 100 倍：不改代码会先坏在哪", "<p>只做分析，代码没有改动。</p>" + table(["放大什么", "先坏在哪", "以后怎么改"], SCALE)))
    B.append(sec("risks", "07", "20 项风险，对照 HMI 求职主线", table(["#", "风险", "后果", "对 HMI 主线", "处理"], [(i, r[0], r[1], HMI_LINK[i - 1], r[2]) for i, r in enumerate(RISKS20, 1)])))
    B.append(sec("models", "08", "20 个思维模型", table(["#", "模型", "在本方向怎么用"], [(i, a, b) for i, (a, b) in enumerate(MODELS, 1)]) + "<h3>补充模型</h3>" + table(["模型", "怎么用"], EXTRA_MODELS)))
    B.append(sec("rounds", "09", "去 AI 味：5 轮修改", rounds_html()))
    B.append(sec("verify", "10", "验证", verify_html()))
    nav = "".join("<a href='#%s'>%s</a>" % (a, b) for a, b in (("tool", "生成器"), ("brief", "①–⑤"), ("salary", "四档"), ("github", "仓库"), ("principles", "七问"), ("scale", "放大"), ("risks", "风险"), ("models", "模型"), ("rounds", "五轮"), ("verify", "验证")))
    page = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title><meta name="description" content="一页式个人名片与服务预约页生成器：3 套版式，导出单文件 HTML、vCard、二维码。"><link rel="stylesheet" href="styles.css"></head><body>
<a class="skip" href="#tool">跳到生成器</a>
<header class="mast"><div class="crop"></div><p class="kicker">副业方向 23 · 凸版印刷样张 · 2026-12-17（上海时间）</p><h1>一页名片，<br>写清楚做什么、多少钱、怎么约</h1><p class="lede">%s</p>
<figure class="himg"><img id="heroImg" alt="示意图：棉浆纸上的凸版名片（AI 生成）" width="900" height="506"><figcaption>示意图（AI 生成）</figcaption></figure></header>
<nav class="toc" aria-label="目录">%s</nav><main>
<section id="tool"><p class="no">No. 00</p><h2>生成器：填表、预览、导出</h2>%s</section>
%s</main><footer class="colophon"><p>示例人物、案例、邮箱全部虚构。价格为建议值，判断标推断。仓库：<a href="%s">%s</a>。本页不含统计脚本。</p></footer>
<script src="lib/qrcode.js"></script><script src="lib/cardkit-core.js"></script><script src="app.js"></script>
<script src="assets-data-hero.js"></script><script src="assets-data-layouts.js"></script><script src="assets-data-booking.js"></script>
<script>for (const [k, id] of [["hero","heroImg"],["layouts","layoutsImg"],["booking","bookingImg"]]) { const el = document.getElementById(id); if (el && window.IMG && IMG[k]) el.src = IMG[k]; }</script>
</body></html>""" % (E(TITLE), E(LEDE), nav, tool_html(), "\n".join(B), REPO, REPO.replace("https://", ""))
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(page)
    import _report; _report.write(ROOT, RANKED, t2, jl, sh, total)
    print("ok", len(page))
if __name__ == "__main__": build()
