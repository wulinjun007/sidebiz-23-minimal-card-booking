import { chromium } from 'playwright-core'; import path from 'node:path';
const ROOT = path.resolve('..'); const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 760, height: 330 } });
for (const [f, o] of [['diagrams/repo-01.svg', '08-svg-repo01.png'], ['diagrams/repo-12.svg', '08-svg-repo12.png'], ['media/branch.svg', '08-svg-branch.png']]) { await p.goto('file://' + ROOT + '/' + f); await p.screenshot({ path: ROOT + '/screenshots/' + o }); }
await b.close();