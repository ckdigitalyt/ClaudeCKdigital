/** Screenshots: 3 viewports × light/dark × pages into screenshots/<dir>/. Usage: tsx scripts/screens.ts iter-2 [baseURL] */
import { chromium } from '@playwright/test';
import { mkdirSync } from 'node:fs';

const dir = `screenshots/${process.argv[2] ?? 'latest'}`;
const base = process.argv[3] ?? 'http://localhost:4174';
const code = process.env.ACCESS_CODE ?? 'local-test-code';
const VPS = [{ w: 360, h: 800 }, { w: 768, h: 1024 }, { w: 1440, h: 900 }];

(async () => {
  mkdirSync(dir, { recursive: true });
  const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
  for (const scheme of ['light', 'dark'] as const) {
    for (const vp of VPS) {
      const ctx = await browser.newContext({ viewport: { width: vp.w, height: vp.h }, colorScheme: scheme, deviceScaleFactor: 1 });
      const page = await ctx.newPage();
      await page.goto(`${base}/login`);
      if (vp.w === 360) await page.screenshot({ path: `${dir}/login-${vp.w}-${scheme}.png` });
      await page.fill('#code', code);
      await page.click('#submit');
      await page.waitForSelector('[data-testid=card]');
      await page.screenshot({ path: `${dir}/board-${vp.w}-${scheme}.png`, fullPage: vp.w !== 360 });
      if (vp.w === 360) await page.screenshot({ path: `${dir}/board-${vp.w}-${scheme}-full.png`, fullPage: true });
      await page.locator('[data-testid=card] .card-link').first().click();
      await page.waitForSelector('[data-testid=drawer]');
      await page.waitForTimeout(300);
      await page.screenshot({ path: `${dir}/drawer-${vp.w}-${scheme}.png` });
      await page.keyboard.press('Escape');
      await page.click('a.tab[href="/table"]');
      await page.waitForSelector('[data-testid=row]');
      await page.screenshot({ path: `${dir}/table-${vp.w}-${scheme}.png` });
      await page.click('a.tab[href="/method"]');
      await page.waitForTimeout(200);
      await page.screenshot({ path: `${dir}/method-${vp.w}-${scheme}.png`, fullPage: true });
      await ctx.close();
    }
  }
  await browser.close();
  console.log('saved to', dir);
})();
