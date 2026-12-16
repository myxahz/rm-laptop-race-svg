import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('C:/Users/QiuCl/AppData/Roaming/npm/node_modules/@playwright/cli/node_modules/playwright');
import path from 'node:path';
import fs from 'node:fs';

const args = process.argv.slice(2);
const svgPath = args[0];
const times = (args[1] || '0').split(',').map(Number);
const outPrefix = args[2] || 'frame';
const outDir = path.resolve(path.dirname(svgPath), 'shots');
fs.mkdirSync(outDir, { recursive: true });

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
const url = 'file:///' + path.resolve(svgPath).replace(/\\/g, '/');
await page.goto(url);
await page.waitForTimeout(300);
for (const t of times) {
  await page.evaluate((time) => {
    const svg = document.documentElement;
    if (svg.pauseAnimations) {
      svg.pauseAnimations();
      svg.setCurrentTime(time);
    }
  }, t);
  await page.waitForTimeout(120);
  const out = path.join(outDir, `${outPrefix}_${String(t).replace('.', '_')}.png`);
  await page.screenshot({ path: out, clip: { x: 0, y: 0, width: 1600, height: 900 } });
  console.log('wrote', out);
}
await browser.close();
