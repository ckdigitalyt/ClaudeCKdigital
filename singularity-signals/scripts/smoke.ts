/**
 * Production smoke test. Usage: SMOKE_URL=https://….vercel.app ACCESS_CODE=… tsx scripts/smoke.ts
 * Checks: gate, robots/noindex, login, data freshness, CDN cache never leaks to
 * unauthenticated requests, and data fidelity of 10 random rows (API and rendered UI vs raw CSV).
 */
import { chromium } from '@playwright/test';
import { csvToRows } from '../src/lib/parse';
import { cleanText } from '../src/lib/normalise';
import type { PortfolioPayload } from '../src/lib/types';

const base = (process.env.SMOKE_URL ?? '').replace(/\/$/, '');
const code = process.env.ACCESS_CODE ?? '';
if (!base || !code) throw new Error('Set SMOKE_URL and ACCESS_CODE');
const results: [string, boolean, string][] = [];
const check = (name: string, ok: boolean, info = '') => { results.push([name, ok, info]); console.log(`${ok ? '✔' : '✘'} ${name}${info ? ` — ${info}` : ''}`); };
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const root = await fetch(`${base}/`, { redirect: 'manual' });
  check('unauthenticated / redirects to /login', root.status === 302 || root.status === 307, `HTTP ${root.status} → ${root.headers.get('location')}`);
  const lp = await fetch(`${base}/login`);
  const lhtml = await lp.text();
  check('login page loads', lp.status === 200 && lhtml.includes('Private access'));
  check('X-Robots-Tag noindex', (lp.headers.get('x-robots-tag') ?? '').includes('noindex'), lp.headers.get('x-robots-tag') ?? '');
  check('meta robots noindex', /<meta name="robots" content="noindex/.test(lhtml));
  const robots = await (await fetch(`${base}/robots.txt`)).text();
  check('robots.txt disallows all', /Disallow: \/\s*$/m.test(robots));

  const bad = await fetch(`${base}/api/login`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ code: 'wrong-' + Date.now() }) });
  check('wrong passcode rejected', bad.status === 401, `HTTP ${bad.status}`);
  const good = await fetch(`${base}/api/login`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ code }) });
  const setCookie = good.headers.get('set-cookie') ?? '';
  const cookie = setCookie.split(';')[0];
  check('correct passcode accepted', good.status === 200 && /HttpOnly/i.test(setCookie) && /Secure/i.test(setCookie) && /SameSite=Lax/i.test(setCookie), `HTTP ${good.status}`);

  let data: PortfolioPayload | null = null;
  let age = Infinity;
  for (let i = 0; i < 4; i++) {
    const r = await fetch(`${base}/api/portfolio`, { headers: { cookie } });
    data = (await r.json()) as PortfolioPayload;
    age = (Date.now() - Date.parse(data.fetchedAt)) / 1000;
    if (r.status === 200 && age < 60) break;
    await sleep(4000); // stale-while-revalidate: next request gets the refreshed copy
  }
  check('/api/portfolio fresh (< 60 s)', !!data && age < 60 && !data.stale, `age ${age.toFixed(1)} s, ${data?.rows.length} rows, x-cache varies`);

  // Prime the CDN cache with an authed request, then make sure an anonymous one is still refused.
  await fetch(`${base}/api/portfolio`, { headers: { cookie } });
  const anon = await fetch(`${base}/api/portfolio`);
  check('anonymous /api/portfolio refused even when CDN-cached', anon.status === 401, `HTTP ${anon.status}, x-vercel-cache ${anon.headers.get('x-vercel-cache')}`);
  const tampered = await fetch(`${base}/api/portfolio`, { headers: { cookie: cookie.replace(/.$/, (c) => (c === 'a' ? 'b' : 'a')) } });
  check('tampered cookie refused', tampered.status === 401, `HTTP ${tampered.status}`);

  if (data) {
    const gid = data.tabs.find((t) => t.used)!.gid;
    const grid = csvToRows(await (await fetch(`https://docs.google.com/spreadsheets/d/${data.sheetId}/export?format=csv&gid=${gid}`)).text());
    const col = Object.fromEntries(data.columns.map((c) => [c.key, c.index]));
    const sample = [...data.rows].sort(() => Math.random() - 0.5).slice(0, 10);
    let apiOk = 0;
    for (const r of sample) {
      const raw = grid[r.rowNumber - 1] ?? [];
      if (r.status.raw === cleanText(raw[col.status]) && r.singularity.raw === cleanText(raw[col.singularity]) && r.price.raw === cleanText(raw[col.price])) apiOk++;
      else console.log('   mismatch', r.id, r.status.raw, r.singularity.raw, r.price.raw, '|', raw[col.status], raw[col.singularity], raw[col.price]);
    }
    check('data fidelity: API = raw CSV (10 random rows)', apiOk === sample.length, `${apiOk}/${sample.length}`);

    const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    await page.goto(`${base}/login`);
    await page.fill('#code', code);
    await page.click('#submit');
    await page.waitForSelector('[data-testid=card]', { timeout: 20000 });
    const cards = await page.locator('[data-testid=card]').count();
    check('board renders every row', cards === data.rows.length, `${cards} cards / ${data.rows.length} rows`);
    await page.click('a.tab[href="/table"]');
    await page.waitForSelector('[data-testid=row]');
    let uiOk = 0;
    for (const r of sample) {
      const raw = grid[r.rowNumber - 1] ?? [];
      const tr = page.locator(`[data-testid=row][data-id="${r.id}"]`);
      const txt = async (sel: string) => (await tr.locator(sel).first().innerText()).replace(/\s*not available/, '').trim();
      const exp = (c: string) => cleanText(c) || '—';
      const st = cleanText(raw[col.status]);
      const okStatus = st ? (await txt('[data-testid=status]')) === st : true;
      if (okStatus && (await txt('[data-testid=f]')) === exp(raw[col.singularity]) && (await txt('[data-testid=price]')) === exp(raw[col.price])) uiOk++;
    }
    check('data fidelity: rendered UI = raw CSV (10 random rows)', uiOk === sample.length, `${uiOk}/${sample.length}`);
    await browser.close();

    const counts: Record<string, number> = {};
    for (const r of data.rows) counts[r.action.label] = (counts[r.action.label] ?? 0) + 1;
    console.log('\nSheet:', data.sheetTitle, '\nCounts per Action:', counts);
  }
  const failed = results.filter((r) => !r[1]);
  console.log(`\n${failed.length ? '✘' : '✔'} Smoke: ${results.length - failed.length}/${results.length} checks passed`);
  process.exit(failed.length ? 1 : 0);
})();
