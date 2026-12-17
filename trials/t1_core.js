// t1：核心逻辑单测（vCard 转义/折行、页面转义、隐私检查、二维码可解码）
const fs = require('fs'), path = require('path');
const K = require('../lib/cardkit-core.js'); const jsQR = require('jsqr');
const R = []; const ok = (name, cond, info) => R.push({ name, pass: !!cond, info: info === undefined ? '' : info });
function decodeSvg(svg) {
  const vb = +svg.match(/viewBox="0 0 (\d+) /)[1], sc = 6, W = vb * sc;
  const px = new Uint8ClampedArray(W * W * 4).fill(255);
  for (const m of svg.matchAll(/M(\d+) (\d+)h1v1h-1z/g)) { const x = +m[1], y = +m[2];
    for (let dy = 0; dy < sc; dy++) for (let dx = 0; dx < sc; dx++) { const i = ((y * sc + dy) * W + x * sc + dx) * 4; px[i] = px[i + 1] = px[i + 2] = 0; } }
  const r = jsQR(px, W, W); return r ? r.data : null;
}
const d = K.sample();
// vCard
const vc = K.vcard(d);
ok('vCard 用 CRLF 换行', vc.split('\r\n').length > 5 && !/[^\r]\n/.test(vc));
ok('vCard 默认不含电话', !/TEL/.test(vc));
const d2 = Object.assign(K.sample(), { name: '王;小,明\\', tagline: '第一行\n第二行', showPhone: true, contacts: { email: 'a@b.cn', phone: '010-0000-0000', wechat: 'demo_wx', site: '' } });
const vc2 = K.vcard(d2);
ok('vCard 转义：FN 只转义逗号和反斜杠', vc2.includes('FN:王;小\\,明\\\\'), vc2.split('\r\n')[3]);
ok('vCard 转义：复合字段 N 转义分号', vc2.includes('N:王\\;小\\,明\\\\;;;;'), vc2.split('\r\n')[2]);
ok('vCard 转义换行', vc2.includes('NOTE:第一行\\n第二行'));
ok('勾选公开电话才写 TEL', vc2.includes('TEL;TYPE=CELL:010-0000-0000'));
ok('未勾选公开微信，不写入微信', !vc2.includes('demo_wx'));
const long = Object.assign(K.sample(), { tagline: '很长的介绍'.repeat(30) });
const lines = K.vcard(long).split('\r\n').filter(Boolean);
ok('每行不超过 75 字节（UTF-8）', lines.every(l => Buffer.byteLength(l) <= 75), Math.max(...lines.map(l => Buffer.byteLength(l))));
ok('折行后拼回原文', K.vcard(long).replace(/\r\n /g, '').includes('NOTE:' + '很长的介绍'.repeat(30)));
// 页面
const evil = Object.assign(K.sample(), { name: '<script>alert(1)<\/script>', cases: [{ title: '坏链接', desc: 'x', link: 'javascript:alert(1)' }], contacts: { email: 'x@y.cn', phone: '', wechat: '', site: 'javascript:alert(2)' } });
const pe = K.page(evil);
ok('名字里的 <script> 被转义', !pe.includes('<script>alert(1)') && pe.includes('&lt;script&gt;'));
ok('javascript: 链接被丢弃', !/href="javascript:/i.test(pe));
const pages = Object.keys(K.LAYOUTS).map(l => K.page(Object.assign(K.sample(), { layout: l })));
ok('三套版式输出不同', new Set(pages).size === 3);
ok('导出页不引用任何外部资源', pages.every(p => !/(src|href)="https?:\/\/[^"]*\.(js|css|woff2?|png|jpg)/.test(p) && !/<script/.test(p)));
ok('示例数据有「示例」标记', pages[0].includes('示例数据：人物和案例均为虚构'));
ok('noindex 默认开启', pages[0].includes('name="robots" content="noindex"'));
const mt = decodeURIComponent(K.mailto(d).split('body=')[1]);
ok('邮件预约正文带上时段', mt.includes('周二 20:00 / 周四 20:00'));
const subs = [...K.page(d).matchAll(/subject=([^&"]+)/g)].map(m => decodeURIComponent(m[1]));
ok('每项服务有自己的预约邮件主题', subs.includes('预约：界面诊断') && subs.includes('预约：交互方案') && subs.includes('预约咨询'), subs);
ok('非邮件模式不出「约这项」', !K.page(Object.assign(K.sample(), { booking: Object.assign(K.sample().booking, { mode: 'link' }) })).includes('约这项'));
const formPage = K.page(Object.assign(K.sample(), { booking: Object.assign(K.sample().booking, { mode: 'form' }) }));
ok('表单示例不提交数据', formPage.includes('onsubmit="return false"') && !/action=/.test(formPage) && formPage.includes('disabled'));
// 隐私检查
const codes = x => K.lint(x).map(i => i.code);
ok('正文手机号被提示（负样本）', codes(Object.assign(K.sample(), { tagline: '电话 13812345678 随时打' })).includes('PHONE_IN_TEXT'));
ok('详细地址被提示（负样本）', codes(Object.assign(K.sample(), { city: '某某路 88 号 3 单元' })).includes('ADDRESS'));
ok('「线上」不误报地址', !codes(d).includes('ADDRESS'));
ok('坏邮箱报错（负样本）', codes(Object.assign(K.sample(), { booking: { mode: 'mailto', email: 'abc', slots: [] } })).includes('BAD_EMAIL'));
ok('http 预约链接报错（负样本）', codes(Object.assign(K.sample(), { booking: { mode: 'link', url: 'http://x.cn', slots: [] } })).includes('BAD_URL'));
ok('示例内容未替换会提示', codes(d).includes('SAMPLE_LEFT'));
const clean = Object.assign(K.sample(), { name: '张三', isSample: false, contacts: { email: 'me@mydomain.cn', phone: '', wechat: '', site: '' }, pageUrl: 'https://mydomain.cn', booking: { mode: 'mailto', email: 'me@mydomain.cn', slots: [] } });
ok('干净数据不报错不提示示例', K.lint(clean).filter(i => i.level !== 'info' || i.code === 'SAMPLE_LEFT').length === 0, K.lint(clean));
// 二维码
for (const t of ['https://example.com/zhixia', 'https://example.com/林知夏?ref=名片', K.vcard(d)]) {
  const got = decodeSvg(K.qrSvg(t)); ok('二维码解码一致：' + t.slice(0, 24).replace(/\r\n/g, '⏎'), got === t, got && got.slice(0, 30));
}
const pass = R.filter(r => r.pass).length;
const out = { at: new Date().toISOString(), pass, total: R.length, negatives: R.filter(r => r.name.includes('负样本')).length, results: R };
fs.writeFileSync(path.join(__dirname, 't1_out.json'), JSON.stringify(out, null, 1));
console.log(pass + '/' + R.length); R.filter(r => !r.pass).forEach(r => console.log('FAIL', r.name, JSON.stringify(r.info)));
