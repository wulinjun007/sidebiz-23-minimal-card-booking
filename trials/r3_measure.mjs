// R3 测量：首屏标题位置、服务名与价格的间距
import { chromium } from 'playwright-core'; import { serve } from './serve.mjs'; import path from 'node:path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..'); const s = await serve(ROOT, 8825);
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 900 } }); await p.goto('http://127.0.0.1:8825/index.html');
const h1 = await p.$eval('h1', e => Math.round(e.getBoundingClientRect().top)); const crop = await p.$eval('.crop', e => getComputedStyle(e).position);
const f = await b.newPage(); await f.setContent(await p.$eval('#k-preview', e => e.srcdoc));
const gap = await f.$eval('.svc span', e => Math.round(e.getBoundingClientRect().left - e.previousElementSibling.getBoundingClientRect().right));
console.log(JSON.stringify({ h1Top: h1, cropPosition: crop, nameToPriceGapPx: gap })); await b.close(); s.close();
