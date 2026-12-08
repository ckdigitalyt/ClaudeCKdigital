import { describe, expect, it } from 'vitest';
import {
  canonicalStatus, cleanText, columnLetter, extractTicker, letterIndex, looksNumeric, parseMoney, parseNumber, parsePercent, parseSingularity,
} from '../../src/lib/normalise';

describe('parsePercent', () => {
  it.each([
    ['95%', 95], ['-80%', -80], ['−45 %', -45], ['(12%)', -12], ['2.90%', 2.9], ['0%', 0], ['-0%', 0], ['+5%', 5],
    ['1,650%', 1650], ['85', 85], ['  7 % ', 7], ['–3%', -3], [' 12% ', 12], ['.5%', 0.5],
  ])('%s → %s', (raw, v) => {
    expect(parsePercent(raw)).toEqual({ raw: cleanText(raw), value: v });
  });
  it.each(['#N/A', '#DIV/0!', 'n/a', 'xxx', 'Dead / Dying', '1,23%', '%', '-', '12%%', '1.2.3%'])('%s is unparseable', (raw) => {
    expect(parsePercent(raw)).toMatchObject({ value: null, issue: 'unparseable' });
  });
  it('blank, null and undefined are blank', () => {
    expect(parsePercent('')).toEqual({ raw: '', value: null, issue: 'blank' });
    expect(parsePercent('   ')).toMatchObject({ issue: 'blank' });
    expect(parsePercent(null)).toMatchObject({ issue: 'blank' });
    expect(parsePercent(undefined)).toMatchObject({ issue: 'blank' });
  });
});

describe('parseMoney', () => {
  it.each([
    ['$1,294', 1294, '$'], ['£9.50', 9.5, '£'], ['€39.00', 39, '€'], ['$2,112.00', 2112, '$'], ['80.33', 80.33, null],
    ['-$5', -5, '$'], ['$-5', -5, '$'], ['($12)', -12, '$'], ['−£3.10', -3.1, '£'], ['$7,255', 7255, '$'], ['$0.94', 0.94, '$'],
  ])('%s → %s %s', (raw, v, c) => {
    expect(parseMoney(raw).value).toEqual({ value: v, currency: c });
  });
  it('never converts currency', () => {
    expect(parseMoney('£100').value).toEqual({ value: 100, currency: '£' });
  });
  it.each(['xxx', '#N/A', 'MARKETORACLE.CO.UK', 'Target 70%', '$', '12%', '$1,2'])('%s is unparseable', (raw) => {
    expect(parseMoney(raw)).toMatchObject({ value: null, issue: 'unparseable' });
  });
  it('blank', () => expect(parseMoney('')).toMatchObject({ issue: 'blank' }));
});

describe('parseNumber', () => {
  it.each([['15.7', 15.7], ['-48.6', -48.6], ['6,276', 6276], ['(3)', -3]])('%s', (raw, v) => expect(parseNumber(raw).value).toBe(v));
  it('rejects text and blanks', () => {
    expect(parseNumber('abc')).toMatchObject({ issue: 'unparseable' });
    expect(parseNumber('')).toMatchObject({ issue: 'blank' });
  });
});

describe('parseSingularity', () => {
  it('accepts the full range', () => {
    expect(parseSingularity('100%').value).toBe(100);
    expect(parseSingularity('-100%').value).toBe(-100);
    expect(parseSingularity('0%').value).toBe(0);
  });
  it.each(['150%', '-100.5%', '101'])('%s is out of range → null', (raw) => {
    expect(parseSingularity(raw)).toMatchObject({ value: null, issue: 'out-of-range' });
  });
  it('passes through blank/unparseable issues', () => {
    expect(parseSingularity('')).toMatchObject({ issue: 'blank' });
    expect(parseSingularity('n/a')).toMatchObject({ issue: 'unparseable' });
  });
});

describe('canonicalStatus', () => {
  it.each([
    ['Back up the Truck', 'BACK_UP_THE_TRUCK', 1], ['BACKUP THE TRUCK', 'BACK_UP_THE_TRUCK', 1], ['back  up the truck', 'BACK_UP_THE_TRUCK', 1],
    ['GETTING LUCKY BUYS', 'GETTING_LUCKY_BUYS', 2], ['getting lucky buy', 'GETTING_LUCKY_BUYS', 2],
    ['Deep Value Buys', 'DEEP_VALUE_BUYS', 3], ['DEEP VALUE BUY', 'DEEP_VALUE_BUYS', 3],
    ['BUY ZONE', 'BUY_ZONE', 4], [' buy\tzone ', 'BUY_ZONE', 4], ['NEAR BUY', 'NEAR_BUY', 5], ['HOLD', 'HOLD', 6], ['hold', 'HOLD', 6],
    ['NEAR TRIM', 'NEAR_TRIM', 7], ['Trim Target', 'TRIM_TARGET', 8], ['TRIM TARGET', 'TRIM_TARGET', 8], ['DE-RISK', 'DE_RISK', 9],
  ])('%s → %s', (raw, key, rank) => {
    const s = canonicalStatus(raw);
    expect(s.canonical).toBe(key);
    expect(s.rank).toBe(rank);
  });
  it('unknown → UNRECOGNISED, keeping raw text', () => {
    expect(canonicalStatus('MOONSHOT')).toEqual({ raw: 'MOONSHOT', canonical: 'UNRECOGNISED', label: null, rank: null });
    expect(canonicalStatus('550.0%').canonical).toBe('UNRECOGNISED');
  });
  it('blank → MISSING', () => expect(canonicalStatus('  ').canonical).toBe('MISSING'));
});

describe('extractTicker', () => {
  it.each([
    ['GOOG 0HD6 YS', 'Google', 'GOOG'], ['NVDA', 'NVIDIA', 'NVDA'], ['', 'Salesforce (CRM)', 'CRM'], ['', 'CCJ', 'CCJ'],
    ['', 'UKW.L', 'UKW.L'], ['', 'SMH LSE', null], ['', 'Novo NVO)', null], ['', 'Circle', null], ['1234', 'Bitmine - Eth', null],
  ])('%s / %s → %s', (cell, name, t) => expect(extractTicker(cell, name)).toBe(t));
});

describe('helpers', () => {
  it('looksNumeric', () => {
    expect(looksNumeric('0.91%')).toBe(true);
    expect(looksNumeric('$186.93')).toBe(true);
    expect(looksNumeric('NVIDIA')).toBe(false);
    expect(looksNumeric('')).toBe(false);
  });
  it('column letters round-trip', () => {
    for (const [i, l] of [[0, 'A'], [13, 'N'], [25, 'Z'], [26, 'AA'], [32, 'AG'], [701, 'ZZ'], [702, 'AAA']] as const) {
      expect(columnLetter(i)).toBe(l);
      expect(letterIndex(l)).toBe(i);
    }
  });
});
