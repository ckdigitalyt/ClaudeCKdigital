import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { findHeaderRow, mapColumns, squash } from '../../src/lib/columns';
import { csvToRows, parsePortfolio } from '../../src/lib/parse';

const fixture = readFileSync(join(__dirname, '../fixtures/sheet.csv'), 'utf8');
const TAB = 'AI Tech Stocks Port - Current';

describe('parsePortfolio on the synthetic fixture', () => {
  const res = parsePortfolio(fixture, TAB);

  it('finds the header row and maps every column by header text', () => {
    expect(res.headerRow).toBe(1);
    const by = Object.fromEntries(res.columns.map((c) => [c.key, c]));
    expect(by.status).toMatchObject({ letter: 'N', via: 'header' });
    expect(by.singularity).toMatchObject({ letter: 'F', via: 'header' });
    expect(by.hardCashPct.letter).toBe('C');
    expect(by.sharesHeldPct.letter).toBe('D');
    expect(by.deviationFromHigh.letter).toBe('S');
    expect(by.price.letter).toBe('M');
    expect(by.buyRangeHigh.letter).toBe('J');
    expect(by.buyRangeLow).toMatchObject({ letter: 'K', via: 'relative' });
    expect(by.dir1.letter).toBe('Z');
    expect(by.dir2.letter).toBe('AA');
    expect(by.peRange2.letter).toBe('AG');
  });

  it('keeps every data row (31), skipping section, total, note and summary rows', () => {
    expect(res.rows).toHaveLength(31);
    const names = res.rows.map((r) => r.name);
    for (const junk of ['S&P 500', 'Gone Corp', '% of Port', '0.91%', 'TARGET 25%', 'Recession Hit']) expect(names).not.toContain(junk);
  });

  it('keeps duplicates across sections, with distinct ids and groups', () => {
    const nv = res.rows.filter((r) => r.ticker === 'NVDA');
    expect(nv).toHaveLength(2);
    expect(new Set(nv.map((r) => r.id)).size).toBe(2);
    expect(nv.map((r) => r.group)).toEqual(['PRIMARY', 'CRYPTOs']);
  });

  it('assigns sections as group and column-A labels as tag', () => {
    const ccj = res.rows.find((r) => r.name === 'CCJ')!;
    expect(ccj.group).toBe('GLOBAL WARMING MEGA-TREND');
    expect(ccj.tag).toBe('Uranium');
    expect(ccj.ticker).toBe('CCJ');
    expect(res.rows.find((r) => r.name === 'NVIDIA')!.tag).toBeNull();
    expect(res.rows.find((r) => r.name === 'PATH')!.group).toBe('Stocks to De-Risk - AI Danger Zone!');
  });

  it('never invents values and warns instead', () => {
    const takeda = res.rows.find((r) => r.name === 'Takeda')!;
    expect(takeda.singularity).toMatchObject({ value: null, issue: 'blank' });
    expect(takeda.action.key).toBe('REVIEW');
    expect(takeda.warnings).toContain('Singularity impact is blank');

    const samsung = res.rows.find((r) => r.name === 'Samsung')!;
    expect(samsung.singularity).toMatchObject({ raw: '150%', value: null, issue: 'out-of-range' });
    expect(samsung.warnings.join()).toMatch(/outside/);

    const forestar = res.rows.find((r) => r.name === 'Forestar')!;
    expect(forestar.price).toMatchObject({ raw: '#N/A', value: null, issue: 'unparseable' });
    expect(forestar.warnings.join()).toMatch(/Last price "#N\/A" could not be parsed/);

    const rbtx = res.rows.find((r) => r.name === 'RBTX')!;
    expect(rbtx.buyRangeHigh).toMatchObject({ raw: 'xxx', value: null });

    const hp = res.rows.find((r) => r.name === 'HP')!;
    expect(hp.status.canonical).toBe('UNRECOGNISED');
    expect(hp.status.raw).toBe('MOONSHOT');
    expect(hp.action.key).toBe('REVIEW');
    expect(hp.price.value).toEqual({ value: 31.92, currency: null });

    const iipr = res.rows.find((r) => r.name === 'IIPR')!;
    expect(iipr.status.canonical).toBe('MISSING');
    expect(iipr.warnings).toContain('Status is blank');
  });

  it('handles unicode minus, parentheses and messy whitespace', () => {
    expect(res.rows.find((r) => r.name === 'AMD')!.deviationFromHigh.value).toBe(-41);
    expect(res.rows.find((r) => r.name === 'KLAC')!.singularity.value).toBe(-20);
    expect(res.rows.find((r) => r.name === 'FSLR')!.status.canonical).toBe('GETTING_LUCKY_BUYS');
  });

  it('keeps currencies as-is', () => {
    expect(res.rows.find((r) => r.name === 'Prosus NV')!.price.value).toEqual({ value: 31.67, currency: '€' });
    expect(res.rows.find((r) => r.name === 'SMT Inv. Trust')!.price.value).toEqual({ value: 12.07, currency: '£' });
  });

  it('derives actions and chips', () => {
    const nv = res.rows.find((r) => r.name === 'NVIDIA')!;
    expect(nv.action.key).toBe('STRONG_BUY');
    expect(nv.chips.deepDeviation).toBe(true);
    const amd = res.rows.find((r) => r.name === 'AMD')!;
    expect(amd.chips.cashNegative).toBe(true);
    expect(res.rows.find((r) => r.name === 'Broadcom')!.chips.overTarget).toBe(true);
  });

  it('summarises sheet-level warnings', () => {
    expect(res.warnings.join(' ')).toMatch(/unrecognised status: "MOONSHOT"/);
    expect(res.warnings.join(' ')).toMatch(/2 row\(s\) with a name and price/);
    expect(res.warnings.every((w) => w.startsWith(`Tab "${TAB}"`))).toBe(true);
  });
});

describe('header mapping edge cases', () => {
  it('squash normalises headers', () => {
    expect(squash('% Devia -tion from ATH')).toBe('deviationfromath');
    expect(squash('EGF !2M')).toBe('egf!2m');
  });

  it('fuzzy, case-insensitive matching with alternative wording', () => {
    const { columns, warnings } = mapColumns(['', 'stock', 'HARD CASH %', 'shares held %', '', 'singularity impact', '', '', 'TICKER', 'Buying Range', '', '', 'Current Price', 'Stock  Status', '', '', '', '', '% off high']);
    const by = Object.fromEntries(columns.map((c) => [c.key, c]));
    expect(by.price.letter).toBe('M');
    expect(by.status.via).toBe('header');
    expect(by.deviationFromHigh.letter).toBe('S');
    expect(warnings.join()).toMatch(/egf1/);
  });

  it('falls back to column letters and warns', () => {
    const header = Array.from({ length: 30 }, (_, i) => `col${i}`);
    header[13] = 'STOCK STATUS - AUTO UPDATED';
    const { columns, warnings } = mapColumns(header);
    const by = Object.fromEntries(columns.map((c) => [c.key, c]));
    expect(by.singularity).toMatchObject({ letter: 'F', via: 'letter', index: 5 });
    expect(by.status.via).toBe('header');
    expect(warnings.some((w) => /singularity.*letter fallback F/.test(w))).toBe(true);
    expect(by.pe.via).toBe('missing');
    expect(by.buyRangeLow.via).toBe('relative');
  });

  it('a missing required column produces a warning, not a crash', () => {
    const csv = ['x,Stock,Hard cash,STOCK STATUS', ',NVIDIA,10%,HOLD', ',AMD,5%,NEAR BUY'].join('\n');
    const res = parsePortfolio(csv, 'Tiny');
    expect(res.warnings.join(' ')).toMatch(/Required columns missing: .*singularity/);
    // Missing price + recognised status still yields rows, with REVIEW (no F).
    expect(res.rows).toHaveLength(2);
    expect(res.rows[0].action.key).toBe('REVIEW');
    expect(res.rows[0].price.issue).toBe('missing-column');
    expect(res.rows[0].warnings.join()).toMatch(/column not found/);
  });

  it('no header row → warning and no rows', () => {
    const res = parsePortfolio('a,b,c\n1,2,3\n', 'Bad');
    expect(res.headerRow).toBe(-1);
    expect(res.rows).toEqual([]);
    expect(res.warnings[0]).toMatch(/no header row/);
  });

  it('finds a plain "Status" header as a second choice', () => {
    expect(findHeaderRow([['x'], ['Stock', 'Status']])).toBe(1);
    expect(findHeaderRow([['nothing']])).toBe(-1);
  });

  it('csvToRows handles quoted commas and newlines', () => {
    expect(csvToRows('a,"b,c","d\ne"\n')).toEqual([['a', 'b,c', 'd\ne'], ['']]);
  });
});
