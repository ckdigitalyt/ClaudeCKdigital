import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { parsePortfolio } from '../../src/lib/parse';
import { boardSort, countByGroup, EMPTY_FILTERS, filterRows, relativeAge, sheetDate, sortRows, statusFilterKey, toCsv } from '../../src/lib/view';

const rows = parsePortfolio(readFileSync(join(__dirname, '../fixtures/sheet.csv'), 'utf8'), 'T').rows;

describe('filterRows', () => {
  it('no filters → all rows', () => expect(filterRows(rows, EMPTY_FILTERS)).toHaveLength(rows.length));
  it('search matches ticker, name and group', () => {
    expect(filterRows(rows, { ...EMPTY_FILTERS, q: 'nvda' })).toHaveLength(2);
    expect(filterRows(rows, { ...EMPTY_FILTERS, q: 'cirrus' })).toHaveLength(1);
    expect(filterRows(rows, { ...EMPTY_FILTERS, q: 'cryptos' })).toHaveLength(3);
  });
  it('by action group, status, group and F range', () => {
    expect(filterRows(rows, { ...EMPTY_FILTERS, action: 'strong-buy' }).every((r) => r.action.group === 'strong-buy')).toBe(true);
    expect(filterRows(rows, { ...EMPTY_FILTERS, status: 'HOLD' }).every((r) => r.status.canonical === 'HOLD')).toBe(true);
    expect(filterRows(rows, { ...EMPTY_FILTERS, status: 'raw:MOONSHOT' })).toHaveLength(1);
    expect(filterRows(rows, { ...EMPTY_FILTERS, group: 'CRYPTOs' })).toHaveLength(3);
    const ranged = filterRows(rows, { ...EMPTY_FILTERS, fMin: 50, fMax: 90 });
    expect(ranged.length).toBeGreaterThan(0);
    expect(ranged.every((r) => r.singularity.value! >= 50 && r.singularity.value! <= 90)).toBe(true);
    expect(filterRows(rows, { ...EMPTY_FILTERS, fMax: -60 }).every((r) => r.singularity.value! <= -60)).toBe(true);
  });
  it('statusFilterKey', () => {
    expect(statusFilterKey(rows.find((r) => r.name === 'HP')!)).toBe('raw:MOONSHOT');
    expect(statusFilterKey(rows.find((r) => r.name === 'IIPR')!)).toBe('MISSING');
  });
});

describe('sortRows', () => {
  it.each(['ticker', 'group', 'status', 'singularity', 'action', 'price', 'sharesHeld', 'hardCash', 'deviation'] as const)('by %s keeps every row', (key) => {
    const asc = sortRows(rows, { key, dir: 'asc' });
    const desc = sortRows(rows, { key, dir: 'desc' });
    expect(asc).toHaveLength(rows.length);
    expect(new Set(desc.map((r) => r.id)).size).toBe(rows.length);
  });
  it('sorts F descending with nulls last', () => {
    const s = sortRows(rows, { key: 'singularity', dir: 'desc' });
    expect(s[0].singularity.value).toBe(95);
    expect(s.at(-1)!.singularity.value).toBeNull();
    const a = sortRows(rows, { key: 'singularity', dir: 'asc' });
    expect(a[0].singularity.value).toBe(-80);
    expect(a.at(-1)!.singularity.value).toBeNull();
  });
  it('boardSort orders by status rank then F', () => {
    const b = boardSort(rows);
    expect(b[0].status.rank).toBe(1);
  });
});

describe('countByGroup / toCsv', () => {
  it('counts sum to rows', () => {
    const c = countByGroup(rows);
    expect(Object.values(c).reduce((a, b) => a + b, 0)).toBe(rows.length);
    expect(c.review).toBeGreaterThan(0);
  });
  it('csv has a header + one line per row, raw values, quoting and formula-safety', () => {
    const out = toCsv(rows);
    const lines = out.trim().split('\r\n');
    expect(lines).toHaveLength(rows.length + 1);
    expect(lines[0]).toMatch(/^Ticker,Name,Group,Status \(author\)/);
    expect(out).toContain('"$1,050"');
    expect(out).toContain('"-80%"');
  });
});

describe('relativeAge / sheetDate', () => {
  const t = Date.parse('2026-12-08T12:00:00Z');
  it.each([[23, '23 s ago'], [125, '2 min ago'], [7200, '2 h ago'], [86400 * 3, '3 d ago'], [-5, '0 s ago']])('%s s', (s, txt) => {
    expect(relativeAge(new Date(t - s * 1000).toISOString(), t)).toBe(txt);
  });
  it('unknown for bad input', () => expect(relativeAge('nope', t)).toBe('unknown'));
  it('extracts the date from the title', () => {
    expect(sheetDate('AI Tech Stocks Portfolio -7th Dec 2026- Nadeem Walayat')).toBe('7th Dec 2026');
    expect(sheetDate('Nothing here')).toBeNull();
    expect(sheetDate(null)).toBeNull();
  });
});
