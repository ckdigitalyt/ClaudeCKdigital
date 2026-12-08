/** Lighthouse (mobile) against a running server, authenticated via cookie. Usage: node scripts/lighthouse.mjs [baseURL] */
import lighthouse from 'lighthouse';
import * as chromeLauncher from 'chrome-launcher';

const base = process.argv[2] ?? 'http://localhost:4174';
const code = process.env.ACCESS_CODE ?? 'local-test-code';
const MIN = { performance: 0.9, accessibility: 0.95, 'best-practices': 0.95 };

(async () => {
  const res = await fetch(`${base}/api/login`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ code }) });
  const cookie = (res.headers.get('set-cookie') ?? '').split(';')[0];
  if (!res.ok || !cookie) throw new Error(`login failed: ${res.status}`);
  const chrome = await chromeLauncher.launch({ chromePath: process.env.CHROME_PATH || undefined, chromeFlags: ['--headless=new', '--no-sandbox'] });
  let failed = false;
  try {
    // Warm-up run (the first run after Chrome starts is unreliable).
    await lighthouse(`${base}/login`, { port: chrome.port, output: 'json', logLevel: 'error', onlyCategories: ['performance'] });
    for (const path of ['/login', '/']) {
      const r = await lighthouse(`${base}${path}`, {
        port: chrome.port, output: 'json', logLevel: 'error',
        onlyCategories: ['performance', 'accessibility', 'best-practices'],
        extraHeaders: path === '/login' ? {} : { Cookie: cookie },
      });
      const cats = r.lhr.categories;
      const line = Object.entries(MIN).map(([k, min]) => {
        const s = cats[k].score ?? 0;
        if (s < min) failed = true;
        return `${k} ${Math.round(s * 100)}${s < min ? ` ✘ (<${min * 100})` : ' ✔'}`;
      });
      console.log(`${path.padEnd(7)} ${line.join(' · ')}`);
      if (path === '/' && failed) {
        for (const a of Object.values(r.lhr.audits)) if (a.score !== null && a.score < 0.9 && a.scoreDisplayMode !== 'informative') console.log(`   - ${a.id}: ${a.title} (${a.displayValue ?? a.score})`);
      }
    }
  } finally {
    await chrome.kill();
  }
  process.exit(failed ? 1 : 0);
})();
