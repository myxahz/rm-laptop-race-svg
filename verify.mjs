import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('C:/Users/QiuCl/AppData/Roaming/npm/node_modules/@playwright/cli/node_modules/playwright');
import path from 'node:path';
import fs from 'node:fs';

const svgPath = path.resolve(process.argv[2] || 'robomaster-race.svg');
const outDir = path.join(path.dirname(svgPath), 'shots');
fs.mkdirSync(outDir, { recursive: true });
const url = 'file:///' + svgPath.replace(/\\/g, '/');

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
const errors = [];
page.on('console', (m) => { if (m.type() === 'error') errors.push('console: ' + m.text()); });
page.on('pageerror', (e) => errors.push('pageerror: ' + e.message));
page.on('requestfailed', (r) => errors.push('requestfailed: ' + r.url()));

await page.goto(url);
await page.waitForTimeout(650);
const live1 = await page.evaluate(() => {
  const r = document.documentElement;
  const b = r.getBoundingClientRect();
  return { t: r.getCurrentTime(), w: b.width, h: b.height };
});
await page.waitForTimeout(900);
const live2 = await page.evaluate(() => ({ t: document.documentElement.getCurrentTime() }));
await page.screenshot({ path: path.join(outDir, 'live_play.png') });

async function snap(t, name) {
  await page.evaluate((time) => {
    const r = document.documentElement;
    r.pauseAnimations();
    r.setCurrentTime(time);
  }, t);
  await page.waitForTimeout(90);
  const st = await page.evaluate(() => {
    const rx = document.getElementById('robot-motion').getCTM().e;
    const lx = document.getElementById('laptop-motion').getCTM().e;
    const wx = document.getElementById('loop-wipe').getCTM().e;
    const racer = document.getElementById('robot').getCTM().f;
    return { t: document.documentElement.getCurrentTime(), robotX: +rx.toFixed(2), laptopX: +lx.toFixed(2), wipeX: +wx.toFixed(1), robotBaseY: +racer.toFixed(0) };
  });
  if (name) await page.screenshot({ path: path.join(outDir, name + '.png') });
  return st;
}

const samples = [];
for (const [t, name] of [[0, 'v_0'], [0.05, 'v_0_05'], [0.5, 'v_0_5'], [0.7, 'v_0_7'], [3.2, null], [5.5, 'v_5_5'], [8.2, 'v_8_2'], [9.95, 'v_9_95'], [11.99, 'v_11_99'], [12.0, 'v_12'], [12.05, 'v_12_05']]) {
  samples.push([t, await snap(t, name)]);
}
const res = await page.evaluate(() => {
  const all = [...document.querySelectorAll('*')];
  const bad = [];
  for (const e of all) {
    for (const a of ['href', 'src']) {
      const v = e.getAttribute(a);
      if (v && !v.startsWith('#')) bad.push(e.tagName + ' ' + a + '=' + v);
    }
  }
  return { badRefs: bad, fonts: [...new Set(all.map((e) => getComputedStyle(e).fontFamily))].slice(0, 6) };
});

console.log(JSON.stringify({ live1, live2, delta: +(live2.t - live1.t).toFixed(3), samples, res, errors }, null, 2));
await browser.close();
