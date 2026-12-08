import { expect, test } from '@playwright/test';
import { csvToRows } from '../../src/lib/parse';
import { cleanText } from '../../src/lib/normalise';
import { api, ids, login } from './helpers';

test('live: every row once on Board and in Table, and 10 random rows match the raw CSV', async ({ page }) => {
  await login(page);
  const data = await api(page);
  expect(data.rows.length).toBeGreaterThanOrEqual(20);
  const expected = data.rows.map((r) => r.id).sort();
  expect((await ids(page, '[data-testid=card]')).sort()).toEqual(expected);

  await page.click('a.tab[href="/table"]');
  await page.waitForSelector('[data-testid=row]');
  expect((await ids(page, '[data-testid=row]')).sort()).toEqual(expected);

  const gid = data.tabs.find((t) => t.used)!.gid;
  const res = await page.request.get(`https://docs.google.com/spreadsheets/d/${data.sheetId}/export?format=csv&gid=${gid}`);
  const grid = csvToRows(await res.text());
  const col = Object.fromEntries(data.columns.map((c) => [c.key, c.index]));
  const sample = [...data.rows].sort(() => Math.random() - 0.5).slice(0, 10);
  for (const r of sample) {
    const raw = grid[r.rowNumber - 1];
    const tr = page.locator(`[data-testid=row][data-id="${r.id}"]`);
    const expectText = (cell: string) => cleanText(cell) || '—';
    const status = cleanText(raw[col.status]);
    if (status) await expect(tr.locator('[data-testid=status]')).toHaveText(status);
    const f = (await tr.getByTestId('f').innerText()).trim();
    expect(f.replace(/\s*not available/, '')).toBe(expectText(raw[col.singularity]));
    const price = (await tr.getByTestId('price').innerText()).trim();
    expect(price.replace(/\s*not available/, '')).toBe(expectText(raw[col.price]));
  }
});
