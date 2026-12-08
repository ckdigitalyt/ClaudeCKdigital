import AxeBuilder from '@axe-core/playwright';
import { expect, test, type Page } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { api, CODE, ids, login } from './helpers';

async function axe(page: Page, label: string) {
  const r = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']).analyze();
  const bad = r.violations.filter((v) => v.impact === 'serious' || v.impact === 'critical');
  expect(bad.map((v) => `${label}: ${v.id} — ${v.nodes.slice(0, 3).map((n) => n.target.join(' ')).join(' | ')}`)).toEqual([]);
}

test.describe('gate', () => {
  test('unauthenticated page redirects to login; API is 401', async ({ page }) => {
    await page.goto('/table');
    await expect(page).toHaveURL(/\/login$/);
    expect((await page.request.get('/api/portfolio')).status()).toBe(401);
    await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', /noindex/);
    const robots = await page.request.get('/robots.txt');
    expect(await robots.text()).toContain('Disallow: /');
    expect(robots.headers()['x-robots-tag']).toContain('noindex');
  });

  test('wrong code is rejected, right code works, logout works', async ({ page }) => {
    await page.goto('/login');
    await page.fill('#code', 'definitely-wrong');
    await page.click('#submit');
    await expect(page.locator('#err')).toHaveText('Incorrect passcode.');
    await expect(page).toHaveURL(/\/login$/);
    await page.fill('#code', CODE);
    await page.click('#submit');
    await page.waitForSelector('[data-testid=card]');
    await page.click('[data-testid=logout]');
    await expect(page).toHaveURL(/\/login$/);
    expect((await page.request.get('/api/portfolio')).status()).toBe(401);
  });

  test('login page is accessible', async ({ page }) => {
    await page.goto('/login');
    await axe(page, 'login');
  });
});

test.describe('app', () => {
  test.beforeEach(async ({ page }) => login(page));

  test('every API row appears exactly once on Board and in Table', async ({ page }) => {
    const data = await api(page);
    const expected = data.rows.map((r) => r.id).sort();
    expect(expected.length).toBeGreaterThan(20);
    const board = await ids(page, '[data-testid=card]');
    expect(board.sort()).toEqual(expected);
    await page.click('a.tab[href="/table"]');
    await page.waitForSelector('[data-testid=row]');
    expect((await ids(page, '[data-testid=row]')).sort()).toEqual(expected);
    // Header counts add up.
    const counts = await page.locator('.count b').allTextContents();
    expect(counts.map(Number).reduce((a, b) => a + b, 0)).toBe(expected.length);
  });

  test('footer, derived labels and live indicator', async ({ page }) => {
    await expect(page.locator('.ftr p')).toHaveText("Not investment advice. Data mirrored live from the author's spreadsheet; statuses are the author's. 'Action' is a mechanical derivation – see Method. Source: patreon.com/Nadeem_Walayat");
    await expect(page.getByTestId('live')).toContainText(/Live · updated \d+ s ago/);
    expect(await page.locator('[data-testid=card] .derived').count()).toBe(await page.locator('[data-testid=card]').count());
  });

  test('missing values show a dash with a warning, never a number', async ({ page }) => {
    const data = await api(page);
    const takeda = data.rows.find((r) => r.name === 'Takeda')!;
    const card = page.locator(`[data-testid=card][data-id="${takeda.id}"]`);
    await expect(card.getByTestId('f')).toHaveAttribute('data-missing', 'true');
    await expect(card.getByTestId('action')).toHaveText('REVIEW (nothing inferred)');
  });

  test('table filters and sort', async ({ page }) => {
    await page.click('a.tab[href="/table"]');
    const rows = page.getByTestId('row');
    const total = await rows.count();
    await page.fill('#f-q', 'nvda');
    await expect(rows).toHaveCount(2);
    await page.fill('#f-q', '');
    await page.selectOption('#f-action', 'strong-buy');
    const n = await rows.count();
    expect(n).toBeGreaterThan(0);
    for (const a of await rows.getByTestId('action').allTextContents()) expect(a).toBe('STRONG BUY');
    await page.selectOption('#f-action', '');
    await page.selectOption('#f-status', 'HOLD');
    for (const s of await rows.locator('[data-testid=status]').allTextContents()) expect(s.toUpperCase()).toBe('HOLD');
    await page.selectOption('#f-status', '');
    await page.fill('[aria-label="Minimum Singularity"]', '90');
    await expect(rows).toHaveCount(1);
    await page.fill('[aria-label="Minimum Singularity"]', '200');
    await expect(page.getByText('No stocks match these filters')).toBeVisible();
    await page.getByRole('button', { name: 'Clear' }).click();
    await expect(rows).toHaveCount(total);
    await page.selectOption('#f-group', 'CRYPTOs');
    await expect(rows).toHaveCount(3);
    await page.selectOption('#f-group', '');
    await page.getByTestId('sort-singularity').click();
    await expect(rows.first().getByTestId('f')).toHaveText('95%');
    await page.getByTestId('sort-singularity').click();
    await expect(rows.first().getByTestId('f')).toHaveText('-80%');
    await expect(page.locator('th[aria-sort]')).toHaveAttribute('aria-sort', 'ascending');
  });

  test('CSV export contains the current view', async ({ page }) => {
    await page.click('a.tab[href="/table"]');
    await page.selectOption('#f-group', 'CRYPTOs');
    const [dl] = await Promise.all([page.waitForEvent('download'), page.getByTestId('export').click()]);
    expect(dl.suggestedFilename()).toMatch(/^singularity-signals-.*\.csv$/);
    const text = readFileSync((await dl.path())!, 'utf8');
    const lines = text.trim().split('\r\n');
    expect(lines).toHaveLength(4);
    expect(lines[0]).toContain('Action (derived)');
    expect(text).toContain('Coinbase');
  });

  test('drawer opens, deep-links, traps Escape and returns focus', async ({ page }) => {
    const first = page.locator('[data-testid=card] .card-link').first();
    await first.click();
    const dlg = page.getByRole('dialog');
    await expect(dlg).toBeVisible();
    await expect(page).toHaveURL(/\?s=/);
    await expect(dlg).toContainText('How the Action was derived');
    await page.waitForTimeout(400);
    await axe(page, 'drawer');
    await page.keyboard.press('Escape');
    await expect(dlg).toHaveCount(0);
    await expect(first).toBeFocused();
    await page.goBack();
    await expect(page.getByRole('dialog')).toBeVisible();
  });

  test('theme toggle cycles auto → light → dark → auto', async ({ page }) => {
    const html = page.locator('html');
    await page.getByTestId('theme').click();
    await expect(html).toHaveAttribute('data-theme', 'light');
    await page.getByTestId('theme').click();
    await expect(html).toHaveAttribute('data-theme', 'dark');
    await page.reload();
    await expect(html).toHaveAttribute('data-theme', 'dark');
    await axe(page, 'board-dark');
    await page.getByTestId('theme').click();
    await expect(html).not.toHaveAttribute('data-theme', /.+/);
  });

  test('method page shows the matrix and principles', async ({ page }) => {
    await page.click('a.tab[href="/method"]');
    await expect(page.getByRole('heading', { name: 'Action matrix' })).toBeVisible();
    await expect(page.locator('table.matrix tbody tr')).toHaveCount(10);
    await expect(page.getByText('Limit orders only')).toBeVisible();
    await axe(page, 'method');
  });

  test('board and table pass axe (light)', async ({ page }) => {
    await axe(page, 'board');
    await page.click('a.tab[href="/table"]');
    await page.waitForSelector('[data-testid=row]');
    await axe(page, 'table');
  });

  test('stale banner appears when upstream fails', async ({ page }) => {
    await expect(page.getByTestId('stale-banner')).toHaveCount(0);
    await page.request.post('/__test/upstream?fail=1');
    try {
      await page.reload();
      await expect(page.getByTestId('stale-banner')).toBeVisible();
      await expect(page.getByTestId('live')).toHaveAttribute('data-state', 'stale');
      expect(await page.locator('[data-testid=card]').count()).toBeGreaterThan(20);
    } finally {
      await page.request.post('/__test/upstream?fail=0');
    }
    await page.getByRole('button', { name: 'Retry' }).click();
    await expect(page.getByTestId('stale-banner')).toHaveCount(0);
  });

  test('keyboard: skip link and tab navigation', async ({ page }) => {
    await page.keyboard.press('Tab');
    await expect(page.locator('.skip')).toBeFocused();
    await page.keyboard.press('Enter');
    await page.keyboard.press('Tab');
    const tag = await page.evaluate(() => document.activeElement?.tagName);
    expect(['BUTTON', 'A']).toContain(tag);
  });
});
