import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it, vi } from 'vitest';
import { fetchPortfolio, parseHtmlMeta, pickTab, SheetError } from '../../src/lib/sheet';

const csv = readFileSync(join(__dirname, '../fixtures/sheet.csv'), 'utf8');
const html = readFileSync(join(__dirname, '../fixtures/htmlview.html'), 'utf8');

function fakeFetch(routes: Record<string, () => Response>) {
  return vi.fn(async (url: string) => {
    for (const [k, fn] of Object.entries(routes)) if (url.includes(k)) return fn();
    return new Response('nope', { status: 404 });
  });
}
const ok = (body: string, type: string) => () => new Response(body, { status: 200, headers: { 'content-type': type } });

describe('parseHtmlMeta', () => {
  it('reads title (without the Google suffix) and tabs', () => {
    const m = parseHtmlMeta(html);
    expect(m.title).toBe('Synthetic Test Portfolio -1st Dec 2026- Fixture');
    expect(m.tabs).toEqual([
      { name: 'AI Tech Stocks Port - Current', gid: '0' },
      { name: 'Port Charts', gid: '577863816' },
      { name: 'Cryptos', gid: '2125578091' },
    ]);
  });
  it('copes with no title/tabs and entities', () => {
    expect(parseHtmlMeta('<html></html>')).toEqual({ title: null, tabs: [] });
    expect(parseHtmlMeta('<title>A &amp; B &#39;x&#39; - Google Sheets</title>').title).toBe("A & B 'x'");
    expect(parseHtmlMeta('<title> - Google Drive</title>').title).toBeNull();
  });
});

describe('pickTab', () => {
  const tabs = [{ name: 'Charts', gid: '5' }, { name: 'Port - Current', gid: '0' }];
  it('prefers explicit gid, then "Current", then first', () => {
    expect(pickTab(tabs, '5').name).toBe('Charts');
    expect(pickTab(tabs, '99')).toEqual({ name: 'gid 99', gid: '99' });
    expect(pickTab(tabs).gid).toBe('0');
    expect(pickTab([{ name: 'X', gid: '7' }]).gid).toBe('7');
    expect(pickTab([])).toEqual({ name: 'Sheet1', gid: '0' });
  });
});

describe('fetchPortfolio', () => {
  it('fetches meta + CSV export and returns the payload', async () => {
    const f = fakeFetch({ '/htmlview': ok(html, 'text/html'), '/export?format=csv&gid=0': ok(csv, 'text/csv') });
    const p = await fetchPortfolio({ sheetId: 'ID', fetchImpl: f, now: () => new Date('2026-12-08T00:00:00Z') });
    expect(p.fetchedAt).toBe('2026-12-08T00:00:00.000Z');
    expect(p.sheetTitle).toMatch(/Synthetic/);
    expect(p.rows).toHaveLength(31);
    expect(p.tabs.find((t) => t.used)?.gid).toBe('0');
    expect(f).toHaveBeenCalledTimes(2);
  });

  it('falls back to the gviz CSV endpoint', async () => {
    const f = fakeFetch({ '/htmlview': ok(html, 'text/html'), '/export': () => new Response('x', { status: 500 }), '/gviz/tq': ok(csv, 'text/csv') });
    const p = await fetchPortfolio({ sheetId: 'ID', fetchImpl: f });
    expect(p.rows).toHaveLength(31);
  });

  it('reports a private sheet as NOT_PUBLIC', async () => {
    const f = fakeFetch({ '/htmlview': () => new Response('denied', { status: 403 }) });
    await expect(fetchPortfolio({ sheetId: 'ID', fetchImpl: f })).rejects.toMatchObject({ code: 'NOT_PUBLIC' });
    const g = fakeFetch({ '/htmlview': ok('<a href="https://accounts.google.com/ServiceLogin">', 'text/html') });
    await expect(fetchPortfolio({ sheetId: 'ID', fetchImpl: g })).rejects.toBeInstanceOf(SheetError);
  });

  it('rejects HTML returned in place of CSV from both endpoints', async () => {
    const f = fakeFetch({ '/htmlview': ok(html, 'text/html'), '/export': ok('<html>', 'text/html'), '/gviz': ok('<html>', 'text/html') });
    await expect(fetchPortfolio({ sheetId: 'ID', fetchImpl: f })).rejects.toMatchObject({ code: 'NOT_PUBLIC' });
  });

  it('throws SCHEMA when no header row is present', async () => {
    const f = fakeFetch({ '/htmlview': ok(html, 'text/html'), '/export': ok('a,b\n1,2', 'text/csv') });
    await expect(fetchPortfolio({ sheetId: 'ID', fetchImpl: f })).rejects.toMatchObject({ code: 'SCHEMA' });
  });

  it('maps other HTTP errors to UPSTREAM and uses fallback tab info', async () => {
    const f = fakeFetch({ '/htmlview': () => new Response('x', { status: 500 }) });
    await expect(fetchPortfolio({ sheetId: 'ID', fetchImpl: f })).rejects.toMatchObject({ code: 'UPSTREAM' });
    const g = fakeFetch({ '/htmlview': ok('<title>T</title>', 'text/html'), '/export': ok(csv, 'text/csv') });
    const p = await fetchPortfolio({ sheetId: 'ID', fetchImpl: g, gid: '0' });
    expect(p.tabs).toEqual([{ name: 'gid 0', gid: '0', used: true }]);
  });
});
