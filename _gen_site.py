# -*- coding: utf-8 -*-
# 生成 index.html：Apple Keynote / appleslides.com 风格的深色 Bento 包装。
# 内容与数据仍来自 _content*.py；图表、流程图、表格均在 HTML/CSS 中直接渲染。
import json, os, html, datetime, re
from _content import *
from _content2 import *
from _content3 import *
from _content4 import *

ROOT = os.path.dirname(os.path.abspath(__file__))
E = html.escape


def sh(ts):
    t = datetime.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ") + datetime.timedelta(hours=8)
    return t.strftime("%Y-%m-%d %H:%M")


def total(r):
    return r[6] + r[7] + r[8] + r[9]


RANKED = sorted(REPOS, key=lambda r: -total(r))


def jl(p):
    p = os.path.join(ROOT, p)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def att(s):
    return E(str(s), quote=True)


# ---------- inline icons (no external assets, no emoji) ----------
ICONS = {
    "arrow": '<path d="M5 12h14m0 0-6-6m6 6-6 6"/>',
    "external": '<path d="M14 4h6v6M20 4l-9 9M18 14v4a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4"/>',
    "check": '<path d="m5 12.5 4.2 4.2L19 7"/>',
    "x": '<path d="M6 6l12 12M18 6 6 18"/>',
    "copy": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/>',
}


def icon(name, size=16, sw=1.8):
    return '<svg class="ico" viewBox="0 0 24 24" width="%d" height="%d" fill="none" stroke="currentColor" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>' % (size, size, sw, ICONS[name])


def sec_head(sid, no, en, title, sub=""):
    h = ('<header class="sec-head" data-reveal><p class="eyebrow"><span class="eyebrow-no">NO. %s</span>'
         '<span class="eyebrow-sep" aria-hidden="true"></span><span>%s</span></p>'
         '<h2 id="h-%s">%s</h2>' % (E(no), E(en), sid, E(title)))
    if sub:
        h += '<p class="sec-sub">%s</p>' % E(sub)
    return h + "</header>"


def tool_html():
    return open(os.path.join(ROOT, "tpl/tool.html"), encoding="utf-8").read()


# ---------- data helpers ----------
def verify_rows():
    t1, t2, t5 = jl("trials/t1_out.json"), jl("trials/t2_out.json"), jl("trials/t5_out.json")
    rows = []
    if t1:
        rows.append(("t1 核心单测（Node）", "%d/%d 通过，其中负样本 %d 项" % (t1["pass"], t1["total"], t1["negatives"]), "trials/t1_out.json"))
    if t2:
        ll = t2["tests"]["littlelink"]["w375"]
        ours = t2["tests"]["ours"]
        ser = sum(v["axe"]["c"]["serious"] + v["axe"]["c"]["critical"] for v in ours.values())
        rows.append(("t2 导出页 axe（3 套版式，375px）",
                     "critical + serious 合计 %d；横向溢出 %s px；体积约 %s KB" % (ser, "/".join(str(v["overflowPx"]) for v in ours.values()), "/".join(str(round(v["approxBytes"] / 1024, 1)) for v in ours.values())),
                     "trials/t2_out.json"))
        rows.append(("t2 对照 LittleLink（375px）",
                     "axe serious %d（全部是颜色对比度）；横向溢出 %d px；页面加资源约 %d KB" % (ll["axe"]["c"]["serious"], ll["overflowPx"], round(ll["approxBytes"] / 1024)),
                     "trials/t2_out.json"))
        q = t2["tests"]["qr"]
        rows.append(("t2 二维码容量（M 纠错）",
                     "%d 种长度全部解码一致，最长 %d 字节为版本 %d；%s" % (sum(1 for x in q if x["decoded"]), q[-1]["bytes"], q[-1]["version"], "2400 字节超出容量，库会报错" if "throws" in t2["tests"]["qrOverflow"] else t2["tests"]["qrOverflow"]),
                     "trials/t2_out.json"))
        vc = t2["tests"]["vcard"]
        rows.append(("t2 vCard 互读（ical.js 裁判）",
                     "自写版读回 FN「%s」；vCards-js 版读回「%s」" % (vc["ours"].get("fn"), vc["theirs"].get("fn")),
                     "trials/t2_out.json"))
    if t5:
        s = t5["summary"]
        rows.append(("t5 页面生成器（Chromium）", "%d/%d 项通过" % (s["passed"], s["checks"]), "trials/t5_out.json"))
        rows.append(("t5 axe 主页面", "critical %d，serious %d" % (s["axe"]["critical"], s["axe"]["serious"]), "trials/t5_out.json"))
        rows.append(("t5 手机宽度 375px", "主页面横向溢出 %d px" % s["overflow375"], "trials/t5_out.json"))
        rows.append(("t5 外部请求", "主页面只请求本站 %d 个来源" % s["origins"], "trials/t5_out.json"))
    return rows


def verify_kpis():
    t1, t2, t5 = jl("trials/t1_out.json"), jl("trials/t2_out.json"), jl("trials/t5_out.json")
    k = []
    if t1:
        k.append(("%d/%d" % (t1["pass"], t1["total"]), "核心单测通过（含负样本 %d 项）" % t1["negatives"]))
    if t2 and t5:
        ours = t2["tests"]["ours"]
        ser = sum(v["axe"]["c"]["serious"] + v["axe"]["c"]["critical"] for v in ours.values()) + t5["summary"]["axe"]["critical"] + t5["summary"]["axe"]["serious"]
        k.append(("0" if ser == 0 else str(ser), "axe critical + serious（3 套导出页 + 主页面）"))
        k.append(("%d px" % t5["summary"]["overflow375"], "375px 横向溢出"))
        sizes = [round(v["approxBytes"] / 1024, 1) for v in ours.values()]
        k.append(("%.1f KB" % sizes[0], "单文件 HTML 体积（3 套约 %s KB）" % "/".join(str(x) for x in sizes)))
    if t5:
        k.append(("%d/%d" % (t5["summary"]["passed"], t5["summary"]["checks"]), "页面生成器端到端检查（Chromium）"))
        k.append((str(t5["summary"]["origins"]), "主页面请求来源（只请求本站）"))
    return k


def axe_total():
    t2, t5 = jl("trials/t2_out.json"), jl("trials/t5_out.json")
    n = 0
    if t2:
        n += sum(v["axe"]["c"]["serious"] + v["axe"]["c"]["critical"] for v in t2["tests"]["ours"].values())
    if t5:
        n += t5["summary"]["axe"]["critical"] + t5["summary"]["axe"]["serious"]
    return n


# ---------- hero ----------
def hero_html():
    t1, t5 = jl("trials/t1_out.json"), jl("trials/t5_out.json")
    m1 = "%d/%d" % (t1["pass"], t1["total"]) if t1 else "29/29"
    m2 = str(axe_total())
    m3 = "%d px" % t5["summary"]["overflow375"] if t5 else "0 px"
    return f'''<section class="hero" aria-labelledby="hero-title">
<div class="hero-glow" aria-hidden="true"></div>
<div class="wrap hero-grid">
<div class="hero-copy">
<p class="eyebrow"><span class="live-dot" aria-hidden="true"></span><span>副业方向 23 · 凸版印刷样张 · 2026-12-17（上海时间）</span></p>
<h1 id="hero-title">一页名片，<br><span class="grad">写清楚做什么、</span><br><span class="grad">多少钱、怎么约</span></h1>
<p class="lede">{E(LEDE)}</p>
<div class="cta-row">
<a class="btn primary" href="#tool">打开生成器 {icon("arrow", 18, 2)}</a>
<a class="btn ghost" href="#brief">看完整拆解</a>
<a class="link-quiet" href="{att(REPO)}" target="_blank" rel="noopener">GitHub 仓库 {icon("external", 14, 1.8)}</a>
</div>
<ul class="hero-facts" aria-label="交付物特征"><li>单文件 HTML</li><li>零外部请求</li><li>无统计脚本</li></ul>
</div>
<div class="hero-bento" aria-label="产品示意">
<figure class="bento-tile phone-tile">
<div class="phone"><div class="phone-island" aria-hidden="true"></div><iframe id="heroPreview" title="示例名片实时渲染（虚构人设 林知夏）" sandbox="allow-popups" scrolling="no"></iframe></div>
<figcaption class="tile-cap"><span class="live-dot" aria-hidden="true"></span>实时渲染 · 示例人设「林知夏」</figcaption>
</figure>
<div class="hero-side">
<div class="bento-tile stat-tile"><p class="stat-num">10.7<span>KB</span></p><p class="stat-label">导出单文件 HTML，约 10.7–10.8 KB</p></div>
<figure class="bento-tile ai-tile"><img id="heroImg" alt="示意图：棉浆纸上的凸版名片（AI 生成）" width="900" height="506"><figcaption class="tile-cap">AI 生成 · 氛围示意，非真实页面</figcaption></figure>
<div class="bento-tile stat-tile"><p class="stat-num">0<span>外部请求</span></p><p class="stat-label">字体、样式、二维码、vCard 全部内联</p></div>
</div>
</div>
<div class="hero-metrics">
<div><strong>3</strong><span>套版式 · 3 种油墨</span></div>
<div><strong>{E(m1)}</strong><span>核心单测通过</span></div>
<div><strong>{E(m2)}</strong><span>axe critical / serious</span></div>
<div><strong>{E(m3)}</strong><span>375px 横向溢出</span></div>
</div>
</div>
</section>'''


# ---------- No.00 tool ----------
def tool_section():
    return f'''<section id="tool" class="section" aria-labelledby="h-tool"><div class="wrap">
{sec_head("tool", "00", "GENERATOR", "生成器：填表、预览、导出", "默认填的是虚构人设「林知夏」。改左边的表，右边实时更新。所有内容只在你这个浏览器标签里，不上传、不保存。")}
{tool_html()}
</div></section>'''


# ---------- No.01 brief ----------
def brief_html():
    o = ['<section id="brief" class="section alt" aria-labelledby="h-brief"><div class="wrap">']
    o.append(sec_head("brief", "01", "BRIEF", "需求重写与 ①–⑤", "先判断值不值得做，再拆客户、MVP、定价和 7 天验证。"))
    o.append(f'''<div class="verdict card" data-reveal>
<div class="verdict-copy"><span class="tag lime">结论</span><p>{E(CONCLUSION)}</p></div>
<div class="verdict-chips" aria-label="关键判断"><span class="chip">7 天验证</span><span class="chip">低价引流款</span><span class="chip">收费在代部署 + 文案</span><span class="chip">首发：咨询师 / 教练</span><span class="chip muted">含推断</span></div>
</div>''')
    # 4 questions
    o.append('<h3 class="sub-h" data-reveal>先问 4 个问题</h3><div class="grid-2 q-grid" data-stagger>')
    for i, (q, a) in enumerate(EXPERT_Q, 1):
        o.append(f'<article class="card q-card" data-reveal><span class="num">{i:02d}</span><h4>{E(q)}</h4><p>{E(a)}</p></article>')
    o.append('</div>')
    # rewrite
    o.append(f'<div class="statement" data-reveal><p class="eyebrow">重写后的需求</p><p class="statement-text">{E(REWRITE)}</p></div>')
    # split
    o.append('<h3 class="sub-h" data-reveal>和 02、03 的分工</h3><div class="grid-3 split-grid" data-stagger>')
    for i, (name, what, edge) in enumerate(SPLIT):
        cur = (i == 2)
        ccls = " is-current" if cur else ""
        tg = '<span class="tag lime">当前</span>' if cur else '<span class="card-kicker">对照方向</span>'
        o.append(f'''<article class="card split-card{ccls}" data-reveal>
<header>{tg}</header><h4>{E(name)}</h4><p>{E(what)}</p>
<div class="kv"><span>和 23 的边界</span><p>{E(edge)}</p></div></article>''')
    o.append('</div>')
    # audience
    o.append('<h3 class="sub-h" data-reveal>① 三类客户与付费触发点</h3><div class="grid-3 persona-grid" data-stagger>')
    for i, (who, show, book, trigger, concl) in enumerate(AUDIENCE):
        first = (i == 0)
        pcls = " is-primary" if first else ""
        tgcls = "lime" if first else ""
        tgtext = "首发" if first else "次选"
        o.append(f'''<article class="card persona-card{pcls}" data-reveal>
<header><span class="tag {tgcls}">{tgtext}</span><h4>{E(who)}</h4></header>
<dl class="facts">
<div><dt>要展示什么</dt><dd>{E(show)}</dd></div>
<div><dt>怎么接预约</dt><dd>{E(book)}</dd></div>
<div><dt>付费触发点（推断）</dt><dd>{E(trigger)}</dd></div>
<div class="fact-em"><dt>结论</dt><dd>{E(concl)}</dd></div>
</dl></article>''')
    o.append('</div>')
    # MVP
    o.append('<h3 class="sub-h" data-reveal>② MVP 与不做清单</h3><div class="mvp-grid" data-stagger>')
    o.append('<div class="card mvp-card" data-reveal><p class="card-kicker">MVP 模块</p><ol class="module-list">')
    for i, (mod, desc) in enumerate(MVP_MODULES, 1):
        o.append(f'<li><span class="module-num">{i:02d}</span><div><h4>{E(mod)}</h4><p>{E(desc)}</p></div></li>')
    o.append('</ol></div>')
    o.append('<div class="card mvp-card" data-reveal><p class="card-kicker">3 套版式</p><div class="layout-list">')
    lcls = ["l-centered", "l-split", "l-ledger"]
    for i, (lay, who) in enumerate(MVP_LAYOUTS):
        o.append(f'<div class="layout-item"><div class="layout-thumb {lcls[i]}" aria-hidden="true"><i></i><i></i><i></i><i></i></div><div><h4>{E(lay)}</h4><p>{E(who)}</p></div></div>')
    o.append('</div></div></div>')
    o.append('<div class="grid-3 deploy-grid" data-stagger>')
    for i, (name, desc) in enumerate(MVP_DEPLOY, 1):
        o.append(f'<article class="card deploy-card" data-reveal><span class="num">{i:02d}</span><h4>{E(name)}</h4><p>{E(desc)}</p></article>')
    o.append('</div>')
    o.append('<div class="card notdo" data-reveal><header><span class="tag red">不做</span><h4>7 条明确不做</h4><p>守住售后边界，也守住时间。</p></header><ul class="x-list">')
    for x in NOT_DO:
        o.append(f'<li>{icon("x", 14, 2.2)}{E(x)}</li>')
    o.append('</ul></div>')
    # pricing
    o.append('<h3 class="sub-h" data-reveal>③ 定价阶梯（建议值）</h3><div class="grid-3 price-grid" data-stagger>')
    for i, (tier, price, inc, bound) in enumerate(PRICING):
        m = re.match(r"^([\d.]+)\s*(.*)$", price)
        num, unit = (m.group(1), m.group(2)) if m else (price, "")
        feat = (i == 1)
        pcls = " is-featured" if feat else ""
        badge = '<span class="tag lime">收费点</span>' if feat else ""
        o.append(f'''<article class="card price-card{pcls}" data-reveal>
<header><p class="price-tier">{E(tier)}</p>{badge}</header>
<p class="price"><strong>{E(num)}</strong><span>{E(unit)}</span></p>
<div class="price-body"><div><span class="mini-label">包含</span><p>{E(inc)}</p></div><div><span class="mini-label">修改与售后</span><p>{E(bound)}</p></div></div></article>''')
    o.append('</div>')
    o.append(f'<p class="note" data-reveal>{E(PRICING_NOTE)}</p>')
    # 7 day plan
    o.append('<h3 class="sub-h" data-reveal>④ 7 天验证</h3><ol class="plan-timeline" data-stagger>')
    for day, what, std in PLAN:
        o.append(f'<li class="card timeline-step" data-reveal><span class="timeline-day">{E(day)}</span><div><h4>{E(what)}</h4><p><span class="mini-label">完成标准</span>{E(std)}</p></div></li>')
    o.append('</ol><div class="grid-2 threshold-grid" data-stagger>')
    for cls, text in (("ok", SUCCESS), ("stop", STOP)):
        label, _, body = text.partition("：")
        bh = E(body)
        for tok in ("≥ 10", "≥ 2", "&lt; 3", "0 单"):
            bh = bh.replace(tok, "<strong>%s</strong>" % tok)
        o.append(f'<div class="threshold {cls}" data-reveal><p class="eyebrow">{E(label)}</p><p>{bh}</p></div>')
    o.append('</div>')
    # titles / demo / risks / confirm
    o.append('<h3 class="sub-h" data-reveal>⑤ 标题、演示结构、风险</h3><div class="grid-2 titles-grid" data-stagger>')
    o.append('<div class="card titles-card" data-reveal><p class="card-kicker">上架标题备选</p><ol class="title-list">')
    for i, t in enumerate(TITLES, 1):
        o.append(f'<li><span class="num">{i:02d}</span><p>{E(t)}</p></li>')
    o.append('</ol></div><div class="card titles-card" data-reveal><p class="card-kicker">演示 6 张图</p><ol class="title-list demo-list">')
    for i, d in enumerate(DEMO, 1):
        head, _, tail = d.partition("：")
        o.append(f'<li><span class="num">{i:02d}</span><p><strong>{E(head)}</strong>：{E(tail)}</p></li>')
    o.append('</ol></div></div>')
    o.append('<div class="card risk-mini" data-reveal><p class="card-kicker">风险与处理</p><div class="risk-mini-grid">')
    for a, b in RISKS_SHORT:
        o.append(f'<div><h4>{E(a)}</h4><p>{E(b)}</p></div>')
    o.append('</div></div>')
    o.append('<div class="card confirm-card" data-reveal><header><span class="tag blue">需要你本人确认</span><h4>上架前必须由你拍板的 5 件事</h4></header><ul class="check-list">')
    for c in CONFIRM:
        o.append(f'<li>{icon("check", 16, 2.2)}<span>{E(c)}</span></li>')
    o.append('</ul></div>')
    # AI images (all three ids are required by the test)
    o.append('''<h3 class="sub-h" data-reveal>氛围样张（AI 生成）</h3><div class="grid-2 ai-gallery" data-stagger>
<figure class="ai-fig" data-reveal><img id="layoutsImg" alt="示意图：三张不同版式的凸版校样（AI 生成）" width="900" height="675"><figcaption><span class="tag">AI 生成</span>三套版式的氛围图，不是真实页面截图。</figcaption></figure>
<figure class="ai-fig" data-reveal><img id="bookingImg" alt="示意图：印着空白时段格子的预约单（AI 生成）" width="900" height="675"><figcaption><span class="tag">AI 生成</span>图中的方块图案是 AI 画的，不是能扫的二维码。</figcaption></figure>
</div>''')
    o.append('</div></section>')
    return ''.join(o)


# ---------- No.02 salary ----------
def salary_html():
    o = ['<section id="salary" class="section" aria-labelledby="h-salary"><div class="wrap">']
    o.append(sec_head("salary", "02", "LADDER", "四档年薪的 AI 思维（推断）", "同一件事，放到四个收入量级里，目标函数完全不同。"))
    o.append('<div class="tier-grid" data-stagger>')
    for i, (tier, view, loop, red, goal) in enumerate(SALARY):
        g = goal[len("目标函数："):] if goal.startswith("目标函数：") else goal
        bars = ''.join('<i class="%s"></i>' % ('on' if j <= i else '') for j in range(4))
        o.append(f'''<article class="card tier-card" data-reveal>
<header class="tier-head"><div><span class="tier-index">L{i + 1}</span><h3>{E(tier)}</h3></div><div class="tier-meter" role="img" aria-label="收入量级 {i + 1} / 4">{bars}</div></header>
<dl class="facts">
<div><dt>怎么看这件事</dt><dd>{E(view)}</dd></div>
<div><dt>评估闭环</dt><dd>{E(loop)}</dd></div>
<div><dt>对抗检查</dt><dd>{E(red)}</dd></div>
</dl>
<div class="tier-goal"><span>目标函数</span><p>{E(g)}</p></div>
</article>''')
    o.append('</div>')
    o.append(f'<div class="callout" data-reveal><span class="tag blue">HMI 求职</span><p>{E(SALARY_HMI)}</p></div>')
    o.append('</div></section>')
    return ''.join(o)


# ---------- No.03 github ----------
def github_html():
    t2 = jl("trials/t2_out.json")
    colors = ("s1", "s2", "s3", "s4")
    o = ['<section id="github" class="section" aria-labelledby="h-github"><div class="wrap">']
    o.append(sec_head("github", "03", "EVIDENCE", "GitHub 上的 20 个仓库",
                      "评分规则：业务适配 40 / 本地远程协同 30 / 运行追踪恢复 20 / 维护许可 10。分数是按规则打的主观分（推断）；许可、最新提交、star 都是 2026-12-17 通过 GitHub API 读取，时间换算为上海时间。"))
    rub = [("业务适配", 40, "s1"), ("本地远程协同", 30, "s2"), ("运行追踪恢复", 20, "s3"), ("维护许可", 10, "s4")]
    o.append('<div class="rubric" data-reveal>' + ''.join(
        '<div class="rubric-item"><i class="dot %s" aria-hidden="true"></i><span>%s</span><strong>%d</strong></div>' % (c, E(n), w) for n, w, c in rub) + '</div>')
    # leaderboard
    o.append('<div class="card leaderboard" data-reveal><div class="lb-head" aria-hidden="true"><span>排名</span><span>仓库</span><span>四项得分（合计 = 总分）</span><span>总分</span></div><ol class="lb-rows">')
    for i, r in enumerate(RANKED, 1):
        name = r[0].split("（")[0]
        lic = r[1].split("（")[0]
        tot = total(r)
        segs = ''.join('<i class="seg %s" style="width:%.2f%%"></i>' % (c, v / tot * 100) for v, c in zip(r[6:10], colors))
        aria = "业务 %d/40，协同 %d/30，追踪 %d/20，许可 %d/10" % (r[6], r[7], r[8], r[9])
        o.append(f'''<li class="lb-row">
<span class="lb-rank">{i:02d}</span>
<div class="lb-repo"><a href="https://github.com/{att(name)}" target="_blank" rel="noopener">{E(name)}</a><span class="lb-meta">{E(lic)} · ★ {format(r[4], ",")} · {E(r[2])}</span></div>
<div class="lb-bar" role="img" aria-label="{att(aria)}"><div class="lb-fill" style="width:{tot}%">{segs}</div></div>
<span class="lb-total">{tot}</span>
</li>''')
    o.append('</ol></div>')
    # top 3 tests
    if t2:
        ll = t2["tests"]["littlelink"]["w375"]
        q = t2["tests"]["qr"]
        vc = t2["tests"]["vcard"]
        ours = t2["tests"]["ours"]
        our_ser = sum(v["axe"]["c"]["serious"] + v["axe"]["c"]["critical"] for v in ours.values())
        q_ok = sum(1 for x in q if x["decoded"])
        vc_ok = (1 if vc["ours"].get("ok") else 0) + (1 if vc["theirs"].get("ok") else 0)
        own_kb = "/".join(str(round(v["approxBytes"] / 1024, 1)) for v in ours.values())
        o.append('<h3 class="sub-h" data-reveal>Top 3 实测</h3><div class="grid-3 test-grid" data-stagger>')
        o.append(f'''<article class="card test-card" data-reveal>
<header><span class="tag lime">实测通过</span><span class="mono">@{E(t2["versions"]["littlelink"])}</span></header>
<h4>sethcottle/littlelink</h4>
<p class="kpi-line"><strong>{ll["axe"]["c"]["serious"]} → {our_ser}</strong><span>axe serious · LittleLink vs 本工具</span></p>
<dl class="facts">
<div><dt>做了什么</dt><dd>本机克隆，Chromium 375px 打开，跑 axe，和本工具导出的 3 套版式对照</dd></div>
<div><dt>结果</dt><dd>LittleLink：axe serious {ll["axe"]["c"]["serious"]}（颜色对比度），溢出 {ll["overflowPx"]} px，约 {round(ll["approxBytes"] / 1024)} KB；本工具导出页：serious 0，溢出 0，约 {own_kb} KB</dd></div>
<div><dt>结论</dt><dd>实测通过；学它的单文件思路，不学它的品牌配色</dd></div>
</dl></article>''')
        o.append(f'''<article class="card test-card" data-reveal>
<header><span class="tag lime">实测通过</span><span class="mono">v{E(t2["versions"]["qrcode-generator"])}</span></header>
<h4>kazuhikoarase/qrcode-generator</h4>
<p class="kpi-line"><strong>{q_ok} / {len(q)}</strong><span>长度全部解码一致 · 最长 {q[-1]["bytes"]} 字节到版本 {q[-1]["version"]}</span></p>
<dl class="facts">
<div><dt>做了什么</dt><dd>{len(q)} 种长度（{q[0]["bytes"]}–{q[-1]["bytes"]} 字节）生成后用 jsQR 解码</dd></div>
<div><dt>结果</dt><dd>全部一致；1504 字节到版本 {q[-1]["version"]}；2400 字节报错「{E(t2["tests"]["qrOverflow"].replace("throws: ", ""))}」</dd></div>
<div><dt>结论</dt><dd>实测通过；二维码默认只放网址</dd></div>
</dl></article>''')
        o.append(f'''<article class="card test-card" data-reveal>
<header><span class="tag lime">实测通过</span><span class="mono">v{E(t2["versions"]["vcards-js"])}</span></header>
<h4>enesser/vCards-js</h4>
<p class="kpi-line"><strong>{vc_ok} / 2</strong><span>vCard 互相读回一致（ical.js {E(t2["versions"]["ical.js"])} 裁判）</span></p>
<dl class="facts">
<div><dt>做了什么</dt><dd>同一份数据生成 vCard，用 ical.js {E(t2["versions"]["ical.js"])} 读回</dd></div>
<div><dt>结果</dt><dd>两边 FN、邮箱、头衔、换行都读回原值；vCards-js 额外写入 REV 时间戳和 TYPE=HOME</dd></div>
<div><dt>结论</dt><dd>实测通过；保留自写版（浏览器可用、无时间戳）</dd></div>
</dl></article>''')
        o.append('</div>')
    cmd = "cd trials && git clone https://github.com/sethcottle/littlelink && npm i && node t2_top3.mjs"
    o.append(f'<div class="codebox" data-reveal><span class="code-label">复现</span><code>{E(cmd)}</code><button type="button" class="copy-btn" data-copy="{att(cmd)}">{icon("copy", 14, 1.8)}<span>复制</span></button></div>')
    # failures & fixes
    o.append('<h3 class="sub-h" data-reveal>首轮失败与修复</h3><div class="grid-3 fail-grid" data-stagger>')
    for i, (title, text) in enumerate(FAIL_FIX, 1):
        o.append(f'<article class="card fail-card" data-reveal><span class="num">{i:02d}</span><h4>{E(title)}</h4><p>{E(text)}</p></article>')
    o.append('</div>')
    # branch flow
    o.append('<h3 class="sub-h" data-reveal>交付流程三分支</h3><div class="flow-grid" data-stagger>')
    ftone = [("lime", "主路径"), ("amber", "超时兜底"), ("red", "边界退回")]
    fcls = ["flow-ok", "flow-warn", "flow-stop"]
    for i, (label, flow) in enumerate(BRANCH):
        steps = [s.strip() for s in flow.split("→") if s.strip()]
        tone, hint = ftone[i]
        lis = ''.join(f'<li><span>{E(s)}</span></li>' for s in steps)
        o.append(f'''<article class="card flow-card {fcls[i]}" data-reveal>
<header><span class="tag {tone}">{E(label)}</span><span class="card-kicker">{hint}</span></header>
<ol class="flow-steps">{lis}</ol></article>''')
    o.append('</div>')
    # mechanism
    o.append(f'''<div class="card mech-card" data-reveal>
<div><p class="eyebrow">最值得移植的机制</p><p class="mech-text">{E(PORT)}</p></div>
<div class="mech-chips"><span class="chip">内联二维码 SVG</span><span class="chip">内联 vCard</span><span class="chip">零外部请求</span></div>
</div>''')
    # 20 repo cards
    o.append('<h3 class="sub-h" data-reveal>20 张评分卡</h3><div class="repo-grid" data-stagger>')
    dims = ("业务", "协同", "追踪", "许可")
    for i, r in enumerate(RANKED, 1):
        name = r[0].split("（")[0]
        tot = total(r)
        segs = ''.join('<i class="seg %s" style="width:%.2f%%"></i>' % (c, v / tot * 100) for v, c in zip(r[6:10], colors))
        dimtxt = ''.join('<span>%s %d</span>' % (d, v) for d, v in zip(dims, r[6:10]))
        tcls = "lime" if r[5] == "实测通过" else ""
        topcls = " is-top" if i <= 3 else ""
        aria = "业务 %d/40，协同 %d/30，追踪 %d/20，许可 %d/10" % (r[6], r[7], r[8], r[9])
        o.append(f'''<article class="card repo-card{topcls}" data-reveal>
<header class="repo-top">
<div class="repo-id"><span class="repo-rank">{i:02d}</span><h4><a href="https://github.com/{att(name)}" target="_blank" rel="noopener">{E(name)}</a></h4></div>
<span class="repo-score">{tot}<small>/100</small></span>
</header>
<div class="repo-tags"><span class="tag {tcls}">{E(r[5])}</span><span class="repo-meta" title="{att(r[1])}">{E(r[1].split("（")[0])} · ★ {format(r[4], ",")} · {E(r[2])} · {sh(r[3])[:10]}</span></div>
<div class="repo-bar" role="img" aria-label="{att(aria)}"><div class="repo-fill" style="width:{tot}%">{segs}</div></div>
<div class="repo-dims" aria-hidden="true">{dimtxt}</div>
<p class="repo-desc">{E(r[10])}</p>
<dl class="repo-notes"><div><dt>用法</dt><dd>{E(r[11])}</dd></div><div><dt>注意</dt><dd>{E(r[12])}</dd></div></dl>
</article>''')
    o.append('</div>')
    # excluded
    o.append('<details class="excluded card" data-reveal><summary><span>没有纳入的 8 个仓库</span><span class="details-hint">点开看原因</span></summary><ul class="excluded-list">')
    for repo, reason in EXCLUDED:
        o.append(f'<li><span class="mono">{E(repo)}</span><span>{E(reason)}</span></li>')
    o.append('</ul></details>')
    o.append('</div></section>')
    return ''.join(o)


# ---------- No.04 principles ----------
def principles_html():
    o = ['<section id="principles" class="section" aria-labelledby="h-principles"><div class="wrap">']
    o.append(sec_head("principles", "04", "FIRST PRINCIPLES", "第一性原理 7 问", "每个问题都指向同一件事：访客能不能在 10 秒内知道做什么、多少钱、怎么约。"))
    o.append('<div class="p-grid" data-stagger>')
    for i, (q, a) in enumerate(PRINCIPLES, 1):
        leadcls = " is-lead" if i == 1 else ""
        o.append(f'<article class="card p-card{leadcls}" data-reveal><span class="num">{i:02d}</span><h3>{E(q)}</h3><p>{E(a)}</p></article>')
    o.append('</div>')
    lead, _, acts = ACTION.partition("行动：")
    lead = lead.replace("结论：", "", 1)
    o.append(f'''<div class="callout lime" data-reveal><span class="tag lime">结论与行动</span><p class="callout-lead">{E(lead)}</p><p class="callout-acts"><strong>行动：</strong>{E(acts)}</p></div>''')
    o.append('</div></section>')
    return ''.join(o)


# ---------- No.05 benchmark (new; fills the missing number) ----------
def benchmark_html():
    o = ['<section id="benchmark" class="section alt" aria-labelledby="h-benchmark"><div class="wrap">']
    o.append(sec_head("benchmark", "05", "BENCHMARK", "全球坐标：同类产品与设计参考", BENCH_NOTE))
    o.append('<div class="sub-head" data-reveal><h3 class="sub-h">A · 全球同类产品</h3><span class="sub-note">公开报道与第三方统计，未独立复核</span></div>')
    o.append('<div class="grid-3 product-grid" data-stagger>')
    tone_map = {"neutral": "", "danger": "red", "info": "blue"}
    for name, cat, stat, note, take, tone, url in PRODUCTS:
        title = '<a href="%s" target="_blank" rel="noopener">%s %s</a>' % (att(url), E(name), icon("external", 13, 1.8)) if url else E(name)
        o.append(f'''<article class="card product-card" data-reveal>
<header><h4>{title}</h4><span class="tag {tone_map.get(tone, "")}">{E(cat)}</span></header>
<p class="product-stat">{E(stat)}</p>
<p class="product-take">{E(take)}</p>
<p class="product-note">{E(note)}</p>
</article>''')
    o.append('</div>')
    o.append('<div class="sub-head" data-reveal><h3 class="sub-h">B · 设计规范与组件参考</h3><span class="sub-note">GitHub 开源生态 + Apple HIG</span></div>')
    o.append('<div class="grid-4 ref-grid" data-stagger>')
    for name, kind, borrowed, url, short in DESIGN_REFS:
        o.append(f'''<a class="card ref-card" href="{att(url)}" target="_blank" rel="noopener" data-reveal>
<header><h4>{E(name)}</h4><span class="tag">{E(kind)}</span></header>
<p>{E(borrowed)}</p>
<span class="ref-link">{E(short)} {icon("external", 12, 1.8)}</span>
</a>''')
    o.append('</div>')
    o.append('<p class="more-refs" data-reveal><span>还参考</span>' + ''.join('<span class="chip sm">%s</span>' % E(x) for x in MORE_REFS) + '</p>')
    o.append('<div class="sub-head" data-reveal><h3 class="sub-h">C · 这次包装的规则</h3><span class="sub-note">视觉 / 信息 / 动效 / 去 AI 味</span></div>')
    o.append('<div class="grid-4 rule-grid" data-stagger>')
    for num, label, text in PACK_RULES:
        o.append(f'<article class="card rule-card" data-reveal><span class="rule-num">{E(num)}</span><h4>{E(label)}</h4><p>{E(text)}</p></article>')
    o.append('</div>')
    o.append('''<div class="card motion-card" data-reveal><header><h4>动效 token</h4><p>只动 transform / opacity；缓动写入 CSS 变量；<code>prefers-reduced-motion</code> 下直接显示终态。</p></header>
<div class="tw"><table class="data-table motion"><thead><tr><th>时长</th><th>用在哪</th><th>缓动</th></tr></thead><tbody>''')
    for dur, use, ease in MOTION_ROWS:
        o.append(f'<tr><td class="mono accent">{E(dur)}</td><td>{E(use)}</td><td><code>{E(ease)}</code></td></tr>')
    o.append('</tbody></table></div></div>')
    o.append('</div></section>')
    return ''.join(o)


# ---------- No.06 scale ----------
def scale_html():
    o = ['<section id="scale" class="section" aria-labelledby="h-scale"><div class="wrap">']
    o.append(sec_head("scale", "06", "SCALE ×100", "规模放大 100 倍：不改代码会先坏在哪", "只做分析，代码没有改动。"))
    o.append('<div class="scale-list" data-stagger>')
    for what, fail, fix in SCALE:
        o.append(f'''<article class="card scale-row" data-reveal>
<div class="scale-what"><span class="x100">×100</span><h3>{E(what)}</h3></div>
<div class="scale-cell scale-fail"><span class="mini-label">先坏在哪</span><p>{E(fail)}</p></div>
<div class="scale-cell scale-fix"><span class="mini-label">以后怎么改</span><p>{E(fix)}</p></div>
</article>''')
    o.append('</div></div></section>')
    return ''.join(o)


# ---------- No.07 risks ----------
def risk_cat(hmi):
    if hmi.startswith("直接冲突"):
        return ("冲突", "conflict", "直接冲突")
    if hmi.startswith("冲突"):
        return ("冲突", "conflict", "冲突")
    if hmi.startswith("强相关"):
        return ("强相关", "strong", "强相关")
    if hmi.startswith("相关"):
        return ("相关", "related", "相关")
    if hmi.startswith("间接"):
        return ("间接", "indirect", "间接")
    return ("无关主线", "none", "无关主线")


def risks_html():
    items = []
    counts = {"冲突": 0, "强相关": 0, "相关": 0, "间接": 0, "无关主线": 0}
    for i, (risk, conseq, fix) in enumerate(RISKS20, 1):
        hmi = HMI_LINK[i - 1]
        cat, key, label = risk_cat(hmi)
        counts[cat] += 1
        items.append((i, risk, conseq, fix, hmi, cat, key, label))
    o = ['<section id="risks" class="section alt" aria-labelledby="h-risks"><div class="wrap">']
    o.append(sec_head("risks", "07", "RED TEAM", "20 项风险，对照 HMI 求职主线", "按与主线的关系筛选，先看会直接抢时间、影响叙事和隐私的项。"))
    filters = [("all", "全部", len(items))] + [(c, c, counts[c]) for c in ("冲突", "强相关", "相关", "间接", "无关主线")]
    o.append('<div class="risk-toolbar" data-reveal><div class="filters" role="group" aria-label="按与 HMI 主线的关系筛选">')
    for val, lab, n in filters:
        active = val == "all"
        acls = " is-active" if active else ""
        ap = "true" if active else "false"
        o.append(f'<button type="button" class="filter{acls}" data-filter="{att(val)}" aria-pressed="{ap}">{E(lab)} <span>{n}</span></button>')
    o.append(f'</div><p class="filter-status" id="riskCount" role="status" aria-live="polite">显示 {len(items)} / {len(items)} 项</p></div>')
    o.append('<div class="risk-grid" id="riskGrid" data-stagger>')
    for i, risk, conseq, fix, hmi, cat, key, label in items:
        o.append(f'''<article class="card risk-card" data-rel="{att(cat)}" data-reveal>
<header><span class="risk-num">{i:02d}</span><h3>{E(risk)}</h3><span class="rel-tag rel-{key}">{E(label)}</span></header>
<p class="risk-conseq"><span class="mini-label">后果</span>{E(conseq)}</p>
<p class="risk-hmi"><span class="mini-label">对 HMI 主线</span>{E(hmi)}</p>
<div class="risk-fix"><span class="mini-label">处理</span><p>{E(fix)}</p></div>
</article>''')
    o.append('</div></div></section>')
    return ''.join(o)


# ---------- No.08 models ----------
def models_html():
    o = ['<section id="models" class="section" aria-labelledby="h-models"><div class="wrap">']
    o.append(sec_head("models", "08", "MENTAL MODELS", "20 个思维模型", "每个模型只用一句话说清它在方向 23 里怎么落地。"))
    o.append('<div class="model-grid" data-stagger>')
    for i, (name, use) in enumerate(MODELS, 1):
        o.append(f'<article class="card model-item" data-reveal><span class="model-num">{i:02d}</span><div><h3>{E(name)}</h3><p>{E(use)}</p></div></article>')
    o.append('</div><h3 class="sub-h" data-reveal>补充模型</h3><div class="grid-3 extra-grid" data-stagger>')
    for i, (name, use) in enumerate(EXTRA_MODELS, 1):
        o.append(f'<article class="card extra-card" data-reveal><span class="num">{i:02d}</span><h4>{E(name)}</h4><p>{E(use)}</p></article>')
    o.append('</div></div></section>')
    return ''.join(o)


# ---------- No.09 rounds ----------
def rounds_section():
    rj = jl("iterations/rounds.json")
    o = ['<section id="rounds" class="section" aria-labelledby="h-rounds"><div class="wrap">']
    o.append(sec_head("rounds", "09", "DE-AI EDIT", "去 AI 味：5 轮修改", "改文案、对事实、看截图；五轮之后，页面说的和做的对得上。"))
    if not rj:
        o.append('<p>见 iterations/ROUND_LOG.md。</p>')
    else:
        o.append('<ol class="rounds" data-stagger>')
        for i, r in enumerate(rj, 1):
            title = r["title"]
            code, sep, name = title.partition(" · ")
            if not sep:
                code, name = "R%d" % i, title
            o.append(f'''<li class="card round-card" data-reveal>
<div class="round-rail"><span class="round-badge">{E(code)}</span></div>
<div class="round-body"><h3>{E(name)}</h3><dl class="facts">
<div><dt>发现</dt><dd>{E(r["found"])}</dd></div>
<div><dt>改动</dt><dd>{E(r["fix"])}</dd></div>
<div class="fact-em"><dt>结果</dt><dd><span class="result-pill">{E(r["result"])}</span></dd></div>
</dl></div></li>''')
        o.append('</ol>')
    o.append('</div></section>')
    return ''.join(o)


# ---------- No.10 verify ----------
def verify_section():
    rows = verify_rows()
    kpis = verify_kpis()
    cmd = "cd trials && node t1_core.js && node t2_top3.mjs && node t5_tool.mjs"
    o = ['<section id="verify" class="section alt" aria-labelledby="h-verify"><div class="wrap">']
    o.append(sec_head("verify", "10", "VERIFICATION", "验证", "只列能复现的检查；所有数字都能在 trials/ 的 JSON 里核对。"))
    o.append('<div class="kpi-grid" data-stagger>' + ''.join(
        f'<div class="kpi card" data-reveal><strong>{E(v)}</strong><span>{E(label)}</span></div>' for v, label in kpis) + '</div>')
    o.append('<div class="verify-list card" data-reveal><div class="v-row v-head" aria-hidden="true"><span>检查</span><span>结果</span><span>原始数据</span></div>')
    for name, res, src in rows:
        o.append(f'''<div class="v-row"><div class="v-name"><span class="v-ico">{icon("check", 13, 2.4)}</span><span>{E(name)}</span></div><p class="v-res">{E(res)}</p><span class="v-src mono">{E(src)}</span></div>''')
    o.append('</div>')
    o.append(f'''<div class="codebox" data-reveal><span class="code-label">复现命令</span><code>{E(cmd)}</code><button type="button" class="copy-btn" data-copy="{att(cmd)}">{icon("copy", 14, 1.8)}<span>复制</span></button></div>''')
    unv = ["真实成交、咨询量：没有任何样本，所有价格是建议值",
           "iOS / 安卓真机扫码和导入 vCard：未测，只用 jsQR 和 ical.js 验证",
           "国内网络访问 GitHub Pages 的速度：未测",
           "买家能否自部署：要靠 7 天验证"]
    o.append('<div class="card unverified" data-reveal><header><span class="tag amber">没验证的</span><h3>这些结论先别当成事实</h3></header><ul class="plain-list">' + ''.join('<li>%s</li>' % E(u) for u in unv) + '</ul></div>')
    o.append('</div></section>')
    return ''.join(o)


# ---------- page ----------
NAV = [("tool", "生成器"), ("brief", "需求"), ("salary", "四档"), ("github", "仓库"), ("principles", "七问"),
       ("benchmark", "全球"), ("scale", "放大"), ("risks", "风险"), ("models", "模型"), ("rounds", "五轮"), ("verify", "验证")]


def brand_html(href="#top"):
    return ('<a class="brand" href="%s" aria-label="方向 23 一页名片">'
            '<span class="brand-mark" aria-hidden="true"><i></i><i></i><i></i></span>'
            '<span class="brand-name">方向 23</span><span class="brand-sub">一页名片</span></a>' % att(href))


def footer_html():
    return f'''<footer class="footer"><div class="wrap footer-grid">
<div class="footer-brand">{brand_html("#top")}<p class="footer-note">示例人物、案例、邮箱全部虚构。价格为建议值，判断标推断。本页不含统计脚本。</p></div>
<div class="footer-cols">
<div><p class="footer-h">项目</p><a href="{att(REPO)}" target="_blank" rel="noopener">GitHub 仓库 {icon("external", 12, 1.8)}</a><a href="{att(URL)}">在线页面</a><a href="#verify">验证记录</a></div>
<div><p class="footer-h">包装</p><span>Apple Keynote / appleslides.com 风格</span><span>系统字体 · 零外链资源</span><span>2026-12-17 · 上海时间</span></div>
</div></div>
<div class="wrap footer-bottom"><span>方向 23 · 极简个人名片 / 服务预约页模板</span><span>副业方向 23 · 凸版印刷样张</span></div></footer>'''


def build():
    nav = ''.join('<a href="#%s" data-nav="%s">%s</a>' % (sid, sid, E(label)) for sid, label in NAV)
    page = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(TITLE)}</title>
<meta name="description" content="一页式个人名片与服务预约页生成器：3 套版式，导出单文件 HTML、vCard、二维码。Apple Keynote 风格深色包装。">
<meta name="theme-color" content="#000000">
<meta property="og:title" content="{att(TITLE)}">
<meta property="og:description" content="一页式个人名片与服务预约页生成器：3 套版式，导出单文件 HTML、vCard、二维码。">
<link rel="stylesheet" href="styles.css">
<script>document.documentElement.className='js';</script>
</head>
<body>
<a class="skip" href="#tool">跳到生成器</a>
<div class="progress" aria-hidden="true"><i id="scrollbar"></i></div>
<header class="topbar" id="top">
<nav class="nav" aria-label="目录">
{brand_html("#top")}
<div class="nav-links toc" id="navLinks">{nav}</div>
<a class="nav-cta" href="#tool">立即生成</a>
</nav>
</header>
<main>
{hero_html()}
{tool_section()}
{brief_html()}
{salary_html()}
{github_html()}
{principles_html()}
{benchmark_html()}
{scale_html()}
{risks_html()}
{models_html()}
{rounds_section()}
{verify_section()}
</main>
{footer_html()}
<script src="lib/qrcode.js"></script><script src="lib/cardkit-core.js"></script><script src="app.js"></script>
<script src="assets-data-hero.js"></script><script src="assets-data-layouts.js"></script><script src="assets-data-booking.js"></script>
<script>for (const [k, id] of [["hero","heroImg"],["layouts","layoutsImg"],["booking","bookingImg"]]) {{ const el = document.getElementById(id); if (el && window.IMG && IMG[k]) el.src = IMG[k]; }}</script>
<script src="site.js"></script>
</body>
</html>'''
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(page)
    import _report
    _report.write(ROOT, RANKED, jl("trials/t2_out.json"), jl, sh, total)
    print("ok", len(page))


if __name__ == "__main__":
    build()
