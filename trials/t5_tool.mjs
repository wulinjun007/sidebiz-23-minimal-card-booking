// t5：页面生成器端到端（Chromium）+ axe + 375px + 截图
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
import { chromium } from 'playwright-core'; import ICAL from 'ical.js'; import { serve } from './serve.mjs';
const require = createRequire(import.meta.url); const jsQR = require('jsqr');
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..'); const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const BASE = process.argv[2] || 'http://127.0.0.1:8824/index.html'; const SHOT = process.argv[3] || path.join(ROOT, 'screenshots');
fs.mkdirSync(SHOT, { recursive: true });
const checks = []; const ok = (name, cond, info) => { checks.push({ name, pass: !!cond, info: info === undefined ? '' : info }); };
function decodeSvg(svg) { const vb = +svg.match(/viewBox="0 0 (\d+) /)[1], sc = 6, W = vb * sc; const px = new Uint8ClampedArray(W * W * 4).fill(255);
  for (const m of svg.matchAll(/M(\d+) (\d+)h1v1h-1z/g)) { const x = +m[1], y = +m[2]; for (let dy = 0; dy < sc; dy++) for (let dx = 0; dx < sc; dx++) { const i = ((y * sc + dy) * W + x * sc + dx) * 4; px[i] = px[i + 1] = px[i + 2] = 0; } }
  const r = jsQR(px, W, W); return r ? r.data : null; }
const srv = BASE.includes('127.0.0.1') ? await serve(ROOT, 8824) : null;
const browser = await chromium.launch({ headless: true }); const ctx = await browser.newContext({ acceptDownloads: true, viewport: { width: 1280, height: 900 } });
const p = await ctx.newPage(); const errs = []; const origins = new Set();
p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
p.on('request', r => { const u = new URL(r.url()); if (u.protocol.startsWith('http')) origins.add(u.origin); });
await p.goto(BASE, { waitUntil: 'load' }); await p.addStyleTag({ content: 'html{scroll-behavior:auto!important}' }); await p.waitForTimeout(400);
const src = () => p.$eval('#k-preview', f => f.srcdoc);
const lint = () => p.$$eval('#k-lint li', l => l.map(x => x.dataset.code || 'OK'));
ok('页面无脚本错误', errs.length === 0, errs);
ok('预览默认是示例人设', (await src()).includes('林知夏') && (await src()).includes('示例数据'));
ok('三张 AI 图已加载', await p.evaluate(() => ['heroImg', 'layoutsImg', 'bookingImg'].every(id => document.getElementById(id).naturalWidth > 0)));
await p.screenshot({ path: path.join(SHOT, '01-hero.png') });
await p.fill('#k-name', '周一鸣'); ok('改名字后预览更新', (await src()).includes('<h1>周一鸣</h1>'));
const L = {}; for (const l of ['centered', 'split', 'ledger']) { await p.check('input[name=layout][value=' + l + ']'); L[l] = await src(); }
ok('三套版式切换后输出不同', new Set(Object.values(L)).size === 3); ok('左右分栏用两栏网格', L.split.includes('grid-template-columns:280px 1fr'));
await p.check('input[name=ink][value=brick]'); ok('换油墨颜色', (await src()).includes('--ink:#8a3b2a'));
await p.fill('#k-tagline', '急事打 13812345678'); ok('正文手机号被提示（负样本）', (await lint()).includes('PHONE_IN_TEXT'));
await p.fill('#k-tagline', '帮小团队把复杂流程做成三步能用的界面。');
await p.fill('#k-phone', '010-0000-0000'); ok('填电话但不勾选：页面不出现', !(await src()).includes('010-0000-0000'));
await p.check('#k-showphone'); ok('勾选公开后出现并提示', (await src()).includes('010-0000-0000') && (await lint()).includes('PHONE_PUBLIC'));
await p.uncheck('#k-showphone');
await p.check('input[name=bmode][value=link]'); await p.fill('#k-burl', 'http://example.com/book'); ok('http 预约链接报错（负样本）', (await lint()).includes('BAD_URL'));
await p.fill('#k-burl', 'https://example.com/book'); ok('https 预约链接生成按钮', (await src()).includes('href="https://example.com/book"') && !(await lint()).includes('BAD_URL'));
await p.check('input[name=bmode][value=form]'); ok('表单示例：按钮禁用、不提交', (await src()).includes('disabled') && (await src()).includes('提交不会发出数据'));
await p.check('input[name=bmode][value=mailto]'); await p.check('input[name=layout][value=centered]'); await p.check('input[name=ink][value=olive]');
await p.locator('#tool').scrollIntoViewIfNeeded(); await p.screenshot({ path: path.join(SHOT, '02-tool.png') });
// 下载
const [d1] = await Promise.all([p.waitForEvent('download'), p.click('#k-dl-html')]); const html = fs.readFileSync(await d1.path(), 'utf8');
ok('下载的 HTML 是单文件、无脚本', d1.suggestedFilename() === '周一鸣.html' && html.includes('<h1>周一鸣</h1>') && !html.includes('<script'), d1.suggestedFilename());
const [d2] = await Promise.all([p.waitForEvent('download'), p.click('#k-dl-vcf')]); const vcf = fs.readFileSync(await d2.path(), 'utf8');
let fn = null; try { fn = new ICAL.Component(ICAL.parse(vcf)).getFirstPropertyValue('fn'); } catch (e) { fn = 'ERR ' + e.message; }
ok('下载的 vCard 能被 ical.js 读回', fn === '周一鸣', fn);
const [d3] = await Promise.all([p.waitForEvent('download'), p.click('#k-dl-qr')]); const qsvg = fs.readFileSync(await d3.path(), 'utf8');
ok('下载的二维码解码等于网址', decodeSvg(qsvg) === 'https://example.com/zhixia', decodeSvg(qsvg));
await p.fill('#k-pageurl', 'https://example.com/周一鸣'); const qr2 = await p.$eval('#k-qr', e => e.innerHTML);
ok('页面二维码随网址更新（含中文）', decodeSvg(qr2) === 'https://example.com/周一鸣', decodeSvg(qr2));
await p.fill('#k-pageurl', ''); ok('网址为空时不出二维码', (await p.$eval('#k-qr', e => e.textContent)).includes('填了网址'));
await p.click('#k-reset'); ok('恢复示例', (await src()).includes('林知夏') && (await p.inputValue('#k-pageurl')) === 'https://example.com/zhixia');
// 预览里的导出页做 axe
// 预览 iframe 是 sandbox（禁脚本），所以把同一份 srcdoc 放进新页面再跑 axe
const fr = await ctx.newPage(); await fr.setContent(await src()); await fr.addScriptTag({ content: AXE }); const axP = await fr.evaluate(async () => { const r = await axe.run(document); return r.violations.filter(v => ['critical', 'serious'].includes(v.impact)).map(v => v.id); });
ok('预览里的导出页 axe 无 critical / serious', axP.length === 0, axP);
// 主页面 axe
await p.addScriptTag({ content: AXE });
const ax = await p.evaluate(async () => { const r = await axe.run(document, { resultTypes: ['violations'], iframes: false }); const c = { critical: 0, serious: 0, moderate: 0, minor: 0 }; r.violations.forEach(v => c[v.impact] = (c[v.impact] || 0) + v.nodes.length); return { c, ids: r.violations.map(v => v.id + ':' + v.impact + ':' + v.nodes.length) }; });
const neg = await p.evaluate(async () => { const el = document.createElement('button'); document.querySelector('main').appendChild(el); const r = await axe.run(el, { runOnly: ['button-name'] }); el.remove(); return r.violations.length; });
ok('axe 主页面无 critical / serious；反向对照会报', ax.c.critical === 0 && ax.c.serious === 0 && neg === 1, ax);
for (const [id, f] of [['github', '03-github.png'], ['verify', '04-verify.png'], ['brief', '05-brief.png']]) { await p.locator('#' + id).scrollIntoViewIfNeeded(); await p.evaluate(i => document.getElementById(i).scrollIntoView(), id); await p.screenshot({ path: path.join(SHOT, f) }); }
// 手机
const m = await browser.newContext({ viewport: { width: 375, height: 760 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }); const mp = await m.newPage();
await mp.goto(BASE, { waitUntil: 'load' }); await mp.addStyleTag({ content: 'html{scroll-behavior:auto!important}' }); await mp.waitForTimeout(300);
const ov = await mp.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
const wide = await mp.evaluate(() => [...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); return r.right > window.innerWidth + 1 && !e.closest('.tw') && !e.closest('.toc') && getComputedStyle(e).position !== 'fixed'; }).slice(0, 5).map(e => e.tagName + '.' + e.className));
ok('375px 无横向溢出', ov === 0 && wide.length === 0, { ov, wide });
await mp.screenshot({ path: path.join(SHOT, '06-mobile-hero.png') }); await mp.evaluate(() => document.getElementById('tool').scrollIntoView()); await mp.screenshot({ path: path.join(SHOT, '07-mobile-tool.png') });
const tab = await (async () => { await mp.keyboard.press('Tab'); return mp.evaluate(() => document.activeElement.className); })();
ok('第一次 Tab 落在「跳到生成器」', tab === 'skip', tab);
await browser.close(); if (srv) srv.close();
const summary = { checks: checks.length, passed: checks.filter(c => c.pass).length, axe: ax.c, overflow375: ov, origins: origins.size, originList: [...origins], base: BASE };
const out = { at: new Date().toISOString(), summary, checks };
fs.writeFileSync(path.join(SHOT === path.join(ROOT, 'screenshots') ? path.join(ROOT, 'trials') : SHOT, SHOT === path.join(ROOT, 'screenshots') ? 't5_out.json' : 't5_live.json'), JSON.stringify(out, null, 1));
console.log(JSON.stringify(summary)); checks.filter(c => !c.pass).forEach(c => console.log('FAIL', c.name, JSON.stringify(c.info)));
