/* cardkit-core.js — 名片 / 预约页生成核心（方向 23）。MIT。浏览器与 Node 通用，无网络请求。 */
(function (root) {
  'use strict';
  var QR = (typeof module !== 'undefined' && module.exports) ? require('./qrcode.js') : root.qrcode;
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function trim(s) { return String(s == null ? '' : s).trim(); }
  var LAYOUTS = { centered: '居中名片', split: '左右分栏', ledger: '账簿清单' };
  var INKS = { olive: { ink: '#4a5a2a', soft: '#e9e6d6', name: '橄榄绿' }, black: { ink: '#2a2a26', soft: '#ecebe4', name: '墨黑' }, brick: { ink: '#8a3b2a', soft: '#f1e6dc', name: '砖红' } };
  function sample() {
    return {
      layout: 'centered', ink: 'olive', isSample: true,
      name: '林知夏', title: '独立交互设计顾问', tagline: '帮小团队把复杂流程做成三步能用的界面。',
      city: '远程 / 线上',
      services: [
        { name: '界面诊断', price: '599 元起（建议值）', duration: '60 分钟视频', desc: '看 1 个核心流程，给出 10 条可执行改法。' },
        { name: '交互方案', price: '面议', duration: '1–2 周', desc: '从流程图到可点原型，两轮修改。' }
      ],
      cases: [
        { title: '预约小程序改版（虚构案例）', desc: '下单步骤 6 步减到 3 步。', link: '' },
        { title: '车载音乐卡片（练习作品）', desc: '驾驶中两次点击内完成切歌。', link: '' }
      ],
      booking: { mode: 'mailto', email: 'hello@example.com', url: 'https://example.com/book', slots: ['周二 20:00', '周四 20:00', '周六 10:00'], note: '先发邮件约时间，确认后再付款。' },
      contacts: { email: 'hello@example.com', phone: '', wechat: '', site: 'https://example.com' },
      showPhone: false, showWechat: false, pageUrl: 'https://example.com/zhixia', noindex: true
    };
  }
  /* 隐私与内容检查：返回问题清单，不阻止导出 */
  function lint(d) {
    var out = [];
    var phoneRe = /(?:\+?86[- ]?)?1[3-9]\d[- ]?\d{4}[- ]?\d{4}/;
    var all = JSON.stringify([d.name, d.title, d.tagline, d.city, d.services, d.cases, d.booking && d.booking.note]);
    if (phoneRe.test(all)) out.push({ level: 'warn', code: 'PHONE_IN_TEXT', msg: '正文里出现了像手机号的数字，导出后任何人都能看到。' });
    if (d.showPhone && trim(d.contacts.phone)) out.push({ level: 'warn', code: 'PHONE_PUBLIC', msg: '已勾选公开电话：页面和二维码里都会出现这个号码。' });
    if (d.showWechat && trim(d.contacts.wechat)) out.push({ level: 'warn', code: 'WECHAT_PUBLIC', msg: '已勾选公开微信号：可能招来加好友骚扰。' });
    if (/(路|街|号楼|单元|室)\d*/.test(trim(d.city)) && /\d/.test(trim(d.city))) out.push({ level: 'warn', code: 'ADDRESS', msg: '城市栏像是详细地址，建议只写城市或「线上」。' });
    if (!trim(d.name)) out.push({ level: 'error', code: 'NO_NAME', msg: '缺少名字。' });
    var b = d.booking || {};
    if (b.mode === 'mailto' && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(trim(b.email))) out.push({ level: 'error', code: 'BAD_EMAIL', msg: '邮件预约需要一个有效邮箱。' });
    if (b.mode === 'link' && !/^https:\/\//.test(trim(b.url))) out.push({ level: 'error', code: 'BAD_URL', msg: '外部预约链接要以 https:// 开头。' });
    if (trim(d.pageUrl) && !/^https?:\/\//.test(trim(d.pageUrl))) out.push({ level: 'error', code: 'BAD_PAGE_URL', msg: '二维码网址要以 http:// 或 https:// 开头。' });
    (d.services || []).forEach(function (s, i) { if (trim(s.name) && !trim(s.price)) out.push({ level: 'info', code: 'NO_PRICE', msg: '服务 ' + (i + 1) + ' 没写价格，访客会先问价。' }); });
    if (/example\.com|林知夏/.test(all + JSON.stringify(d.contacts))) out.push({ level: 'info', code: 'SAMPLE_LEFT', msg: '还留着示例内容（林知夏 / example.com），发布前请换成你自己的。' });
    return out;
  }
  function mailto(d, serviceName) {
    var b = d.booking || {};
    var subj = serviceName ? '预约：' + serviceName : '预约咨询';
    var body = '你好，' + trim(d.name) + '：\n\n想预约的服务：' + (serviceName || '（请填写）') + '\n方便的时间（从下面选或另写）：' + (b.slots || []).join(' / ') + '\n我的称呼：\n想解决的问题（两三句）：\n';
    return 'mailto:' + trim(b.email) + '?subject=' + encodeURIComponent(subj) + '&body=' + encodeURIComponent(body);
  }
  /* vCard 3.0：转义、CRLF、按 UTF-8 字节 75 折行 */
  /* 单值字段（FN、TITLE、NOTE）不转义分号：ical.js 不会还原 FN 里的 \;，复合字段 N 才转义分号 */
  function vEsc(s, compound) { var r = trim(s).replace(/\\/g, '\\\\').replace(/\n/g, '\\n').replace(/,/g, '\\,'); return compound ? r.replace(/;/g, '\\;') : r; }
  function utf8len(ch) { var c = ch.codePointAt(0); return c < 0x80 ? 1 : c < 0x800 ? 2 : c < 0x10000 ? 3 : 4; }
  function fold(line) {
    var out = [], cur = '', n = 0, limit = 75;
    Array.from(line).forEach(function (ch) { var l = utf8len(ch); if (n + l > limit) { out.push(cur); cur = ' ' + ch; n = 1 + l; limit = 75; } else { cur += ch; n += l; } });
    out.push(cur); return out.join('\r\n');
  }
  function vcard(d) {
    var L = ['BEGIN:VCARD', 'VERSION:3.0', 'N:' + vEsc(d.name, true) + ';;;;', 'FN:' + vEsc(d.name)];
    if (trim(d.title)) L.push('TITLE:' + vEsc(d.title));
    if (trim(d.contacts.email)) L.push('EMAIL;TYPE=INTERNET:' + vEsc(d.contacts.email));
    if (d.showPhone && trim(d.contacts.phone)) L.push('TEL;TYPE=CELL:' + vEsc(d.contacts.phone));
    if (trim(d.contacts.site)) L.push('URL:' + trim(d.contacts.site));
    if (trim(d.pageUrl)) L.push('URL;TYPE=booking:' + trim(d.pageUrl));
    var note = [trim(d.tagline), d.showWechat && trim(d.contacts.wechat) ? '微信：' + trim(d.contacts.wechat) : ''].filter(Boolean).join('\n');
    if (note) L.push('NOTE:' + vEsc(note));
    L.push('END:VCARD');
    return L.map(fold).join('\r\n') + '\r\n';
  }
  function qrSvg(text, px) {
    var q = QR(0, 'M'); q.addData(unescape(encodeURIComponent(text)), 'Byte'); q.make();
    var n = q.getModuleCount(), m = 4, s = n + m * 2, p = '';
    for (var r = 0; r < n; r++) for (var c = 0; c < n; c++) if (q.isDark(r, c)) p += 'M' + (c + m) + ' ' + (r + m) + 'h1v1h-1z';
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + s + ' ' + s + '" width="' + (px || 160) + '" height="' + (px || 160) + '" role="img" aria-label="二维码：' + esc(text) + '" shape-rendering="crispEdges"><rect width="' + s + '" height="' + s + '" fill="#fff"/><path d="' + p + '" fill="#000"/></svg>';
  }
  function safeUrl(u) { u = trim(u); return /^(https?:|mailto:)/i.test(u) ? u : ''; }
  var CSS = {
    base: '*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}body{margin:0;background:var(--paper);color:#2b2a24;font:16px/1.7 "Noto Sans SC","PingFang SC","Microsoft YaHei",system-ui,sans-serif}h1,h2{font-family:"Noto Serif SC","Songti SC",serif;color:var(--ink);font-weight:700;letter-spacing:.02em}a{color:var(--ink)}main{max-width:760px;margin:0 auto;padding:40px 20px 64px}.rule{border:0;border-top:1px solid var(--ink);opacity:.45;margin:28px 0}.svc{border:1px solid rgba(0,0,0,.14);padding:14px 16px;margin:10px 0;background:#fffdf7;box-shadow:inset 0 1px 0 rgba(255,255,255,.8),inset 0 -1px 0 rgba(0,0,0,.05)}.svc b{color:var(--ink)}.svc span{margin-left:.6em}.meta{font-size:14px;color:#5e5b4f}.btn{display:inline-block;padding:12px 20px;background:var(--ink);color:#fff;text-decoration:none;border-radius:2px;min-height:44px}.btn:focus-visible,a:focus-visible{outline:3px solid #c9a227;outline-offset:2px}.slots{display:flex;flex-wrap:wrap;gap:8px;padding:0;list-style:none}.slots li{border:1px dashed var(--ink);padding:4px 10px;font-size:14px}.qr svg{width:140px;height:140px}.tag{font-size:12px;border:1px solid #8a8576;padding:1px 6px;color:#5e5b4f}form.demo label{display:block;margin:8px 0 2px;font-size:14px}form.demo input,form.demo textarea{width:100%;padding:8px;border:1px solid #b9b4a2;background:#fff;font:inherit}footer{font-size:13px;color:#4f4c42;margin-top:40px}',
    centered: 'main{text-align:center}.svc{text-align:left}.slots{justify-content:center}.qr{display:flex;justify-content:center}',
    split: '@media(min-width:720px){main{max-width:980px;display:grid;grid-template-columns:280px 1fr;gap:40px}.side{position:sticky;top:24px;align-self:start}}',
    ledger: '.svc{display:grid;grid-template-columns:1fr auto;gap:4px 16px;border-width:0 0 1px 0;background:none;box-shadow:none}.svc .meta{grid-column:1/-1}h2{font-size:18px;text-transform:none;border-bottom:3px double var(--ink);padding-bottom:4px}'
  };
  function bookingBlock(d) {
    var b = d.booking || {}, h = '<section aria-labelledby="bk"><h2 id="bk">预约</h2>';
    if (b.slots && b.slots.length) h += '<p class="meta">常用时段（上海时间）：</p><ul class="slots">' + b.slots.map(function (s) { return '<li>' + esc(s) + '</li>'; }).join('') + '</ul>';
    if (b.mode === 'mailto') h += '<p><a class="btn" href="' + esc(mailto(d)) + '">发邮件预约</a></p>';
    else if (b.mode === 'link') h += '<p><a class="btn" href="' + esc(safeUrl(b.url)) + '" rel="noopener">打开预约页</a></p>';
    else h += '<form class="demo" onsubmit="return false" aria-describedby="fdemo"><p id="fdemo" class="tag">表单示例：没有接入任何服务，提交不会发出数据</p><label for="f1">称呼</label><input id="f1" name="who" autocomplete="off"><label for="f2">想预约的时间</label><input id="f2" name="when"><label for="f3">想解决的问题</label><textarea id="f3" name="what" rows="3"></textarea><p><button class="btn" type="submit" disabled>提交（示例）</button></p></form>';
    if (trim(b.note)) h += '<p class="meta">' + esc(b.note) + '</p>';
    return h + '</section>';
  }
  function page(d) {
    var ink = INKS[d.ink] || INKS.olive, lay = LAYOUTS[d.layout] ? d.layout : 'centered';
    var vc = vcard(d), vcHref = 'data:text/vcard;charset=utf-8,' + encodeURIComponent(vc);
    var head = '<header class="side"><h1>' + esc(d.name) + '</h1><p><b>' + esc(d.title) + '</b>' + (trim(d.city) ? ' · ' + esc(d.city) : '') + '</p><p>' + esc(d.tagline) + '</p>' +
      (trim(d.pageUrl) ? '<div class="qr">' + qrSvg(trim(d.pageUrl), 140) + '</div>' : '') +
      '<p><a href="' + vcHref + '" download="' + esc(trim(d.name) || 'card') + '.vcf">存入通讯录（vCard）</a></p></header>';
    var svc = '<section aria-labelledby="sv"><h2 id="sv">服务与报价</h2>' + (d.services || []).filter(function (s) { return trim(s.name); }).map(function (s) {
      return '<div class="svc"><b>' + esc(s.name) + '</b><span>' + esc(s.price) + '</span><div class="meta">' + esc(s.duration) + (trim(s.desc) ? ' · ' + esc(s.desc) : '') + (d.booking && d.booking.mode === 'mailto' ? ' · <a href="' + esc(mailto(d, trim(s.name))) + '">约这项</a>' : '') + '</div></div>'; }).join('') + '</section>';
    var cs = (d.cases || []).filter(function (c) { return trim(c.title); });
    var cases = cs.length ? '<section aria-labelledby="cs"><h2 id="cs">案例</h2>' + cs.map(function (c) { var u = safeUrl(c.link); return '<div class="svc">' + (u ? '<a href="' + esc(u) + '" rel="noopener"><b>' + esc(c.title) + '</b></a>' : '<b>' + esc(c.title) + '</b>') + '<div class="meta">' + esc(c.desc) + '</div></div>'; }).join('') + '</section>' : '';
    var ct = [];
    if (trim(d.contacts.email)) ct.push('邮箱：<a href="mailto:' + esc(trim(d.contacts.email)) + '">' + esc(d.contacts.email) + '</a>');
    if (d.showPhone && trim(d.contacts.phone)) ct.push('电话：' + esc(d.contacts.phone));
    if (d.showWechat && trim(d.contacts.wechat)) ct.push('微信：' + esc(d.contacts.wechat));
    if (safeUrl(d.contacts.site)) ct.push('网站：<a href="' + esc(safeUrl(d.contacts.site)) + '" rel="noopener">' + esc(d.contacts.site) + '</a>');
    var contact = ct.length ? '<section aria-labelledby="ct"><h2 id="ct">联系</h2><p>' + ct.join('<br>') + '</p></section>' : '';
    var body = lay === 'split' ? head + '<div>' + svc + cases + bookingBlock(d) + contact + '</div>' : head + '<hr class="rule">' + svc + cases + bookingBlock(d) + contact;
    return '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' + (d.noindex ? '<meta name="robots" content="noindex">' : '') +
      '<title>' + esc(d.name) + (trim(d.title) ? ' · ' + esc(d.title) : '') + '</title><style>:root{--ink:' + ink.ink + ';--paper:' + ink.soft + '}' + CSS.base + CSS[lay] + '</style></head><body><main>' + body +
      '<footer>' + (d.isSample ? '<span class="tag">示例数据：人物和案例均为虚构</span> ' : '') + '本页不含统计脚本和第三方资源；托管平台可能记录访问日志。</footer></main></body></html>';
  }
  var api = { esc: esc, sample: sample, lint: lint, mailto: mailto, vcard: vcard, fold: fold, qrSvg: qrSvg, page: page, LAYOUTS: LAYOUTS, INKS: INKS, safeUrl: safeUrl };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.CardKit = api;
})(typeof window !== 'undefined' ? window : globalThis);
