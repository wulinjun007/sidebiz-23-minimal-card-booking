// t2：Top 3 仓库实测 —— sethcottle/littlelink（axe + 375px 溢出对照）、kazuhikoarase/qrcode-generator（容量 + 解码）、enesser/vCards-js（与自写 vCard 互相解析，ical.js 做裁判）
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'; import { execSync } from 'node:child_process';
import { chromium } from 'playwright-core'; import ICAL from 'ical.js'; import { serve } from './serve.mjs';
const require = createRequire(import.meta.url); const K = require('../lib/cardkit-core.js'); const jsQR = require('jsqr'); const vCardsJS = require('vcards-js'); const qrcode = require('qrcode-generator');
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..'); const pv = n => JSON.parse(fs.readFileSync(path.join(ROOT, 'trials/node_modules', n, 'package.json'))).version; const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const out = { at: new Date().toISOString(), versions: { 'qrcode-generator': pv('qrcode-generator'), 'vcards-js': pv('vcards-js'), 'ical.js': JSON.parse(fs.readFileSync(path.join(ROOT, 'trials/node_modules/ical.js/package.json'))).version, jsqr: pv('jsqr'), littlelink: execSync('git -C ' + path.join(ROOT, 'trials/littlelink') + ' log -1 --format=%h').toString().trim() }, tests: {} };
// ---- A. littlelink vs 本工具导出页 ----
fs.mkdirSync(path.join(ROOT, 'trials/export'), { recursive: true });
for (const l of Object.keys(K.LAYOUTS)) fs.writeFileSync(path.join(ROOT, 'trials/export/' + l + '.html'), K.page(Object.assign(K.sample(), { layout: l })));
const srv = await serve(ROOT, 8823); const browser = await chromium.launch({ headless: true });
async function audit(url, w) {
  const ctx = await browser.newContext({ viewport: { width: w, height: 800 } }); const p = await ctx.newPage(); const origins = new Set();
  p.on('request', r => { const u = new URL(r.url()); if (u.protocol.startsWith('http')) origins.add(u.origin); });
  await p.goto(url, { waitUntil: 'load' }); const bytes = await p.evaluate(() => performance.getEntriesByType('resource').reduce((s, e) => s + (e.decodedBodySize || 0), 0) + new Blob([document.documentElement.outerHTML]).size); await p.addScriptTag({ content: AXE });
  const ax = await p.evaluate(async () => { const r = await axe.run(document, { resultTypes: ['violations'] }); const c = { critical: 0, serious: 0, moderate: 0, minor: 0 }; r.violations.forEach(v => c[v.impact] = (c[v.impact] || 0) + v.nodes.length); return { c, ids: r.violations.map(v => v.id + ':' + v.impact + ':' + v.nodes.length) }; });
  const ov = await p.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  await ctx.close(); return { axe: ax, overflowPx: ov, origins: [...origins], approxBytes: bytes };
}
out.tests.littlelink = { w375: await audit('http://127.0.0.1:8823/trials/littlelink/index.html', 375), w1280: await audit('http://127.0.0.1:8823/trials/littlelink/index.html', 1280) };
out.tests.ours = {}; for (const l of Object.keys(K.LAYOUTS)) out.tests.ours[l] = await audit('http://127.0.0.1:8823/trials/export/' + l + '.html', 375);
await browser.close(); srv.close();
// ---- B. qrcode-generator：不同长度负载的版本号与解码 ----
function decodeMatrix(q, sc = 4) { const n = q.getModuleCount() + 8, W = n * sc, px = new Uint8ClampedArray(W * W * 4).fill(255);
  for (let r = 0; r < n - 8; r++) for (let c = 0; c < n - 8; c++) if (q.isDark(r, c)) for (let dy = 0; dy < sc; dy++) for (let dx = 0; dx < sc; dx++) { const i = (((r + 4) * sc + dy) * W + (c + 4) * sc + dx) * 4; px[i] = px[i + 1] = px[i + 2] = 0; }
  const res = jsQR(px, W, W); return res ? res.data : null; }
out.tests.qr = [];
for (const len of [40, 120, 300, 600, 1000, 1500]) {
  const text = ('https://example.com/预约?' + 'a'.repeat(len)).slice(0, len); const q = qrcode(0, 'M'); q.addData(unescape(encodeURIComponent(text)), 'Byte'); q.make();
  out.tests.qr.push({ chars: text.length, bytes: Buffer.byteLength(text), version: (q.getModuleCount() - 17) / 4, modules: q.getModuleCount(), decoded: decodeMatrix(q) === text });
}
let tooBig = null; try { const q = qrcode(0, 'M'); q.addData('x'.repeat(2400), 'Byte'); q.make(); tooBig = 'made ' + q.getModuleCount(); } catch (e) { tooBig = 'throws: ' + String(e.message || e).slice(0, 60); }
out.tests.qrOverflow = tooBig;
// ---- C. vCards-js 与自写 vCard，用 ical.js 解析对照 ----
const d = Object.assign(K.sample(), { name: '王;小,明', tagline: '第一行\n第二行' });
const v = vCardsJS(); v.formattedName = d.name; v.firstName = d.name; v.title = d.title; v.email = d.contacts.email; v.url = d.contacts.site; v.note = d.tagline;
const theirs = v.getFormattedString(); const ours = K.vcard(d);
function parse(s) { try { const c = new ICAL.Component(ICAL.parse(s)); const g = n => { const p = c.getFirstProperty(n); return p ? p.getFirstValue() : null; }; return { ok: true, fn: g('fn'), email: g('email'), title: g('title'), note: g('note'), version: g('version') }; } catch (e) { return { ok: false, err: String(e.message).slice(0, 120) }; } }
out.tests.vcard = { theirs: parse(theirs), ours: parse(ours), theirsLines: theirs.split(/\r?\n/).length, theirsMaxBytes: Math.max(...theirs.split(/\r?\n/).map(l => Buffer.byteLength(l))), theirsCRLF: theirs.includes('\r\n'), theirsRaw: theirs.slice(0, 600) };
fs.writeFileSync(path.join(ROOT, 'trials/t2_out.json'), JSON.stringify(out, null, 1));
console.log(JSON.stringify({ ll: out.tests.littlelink, ours: Object.fromEntries(Object.entries(out.tests.ours).map(([k, v]) => [k, { axe: v.axe.c, ov: v.overflowPx, o: v.origins.length, b: v.approxBytes }])), qr: out.tests.qr, qo: tooBig, vc: { theirs: out.tests.vcard.theirs, ours: out.tests.vcard.ours, mb: out.tests.vcard.theirsMaxBytes, crlf: out.tests.vcard.theirsCRLF } }, null, 1));
