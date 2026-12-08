import { STATUSES, RECOGNISE_DE_RISK } from '../../config/rules';
import type { Cell, Money, StatusCell } from './types';

const MINUS = /[\u2212\u2012\u2013\u2014\uFE63\uFF0D]/g;
const SPACES = /[\s\u00A0\u202F]+/g;

/** Trim and collapse whitespace (incl. non-breaking spaces). */
export function cleanText(s: string | null | undefined): string {
  return (s ?? '').replace(SPACES, ' ').trim();
}

function numericCore(raw: string): { text: string; negative: boolean } {
  let text = raw.replace(MINUS, '-').replace(SPACES, '');
  let negative = false;
  const paren = /^\((.*)\)$/.exec(text);
  if (paren) {
    text = paren[1];
    negative = true;
  }
  return { text, negative };
}

function toNumber(text: string, negative: boolean): number | null {
  // Accept 1,234.5 / -12 / +3 / .5 — thousands separators must be well-formed.
  if (!/^[+-]?(\d{1,3}(,\d{3})+|\d+)?(\.\d+)?$/.test(text) || !/\d/.test(text)) return null;
  const n = Number(text.replace(/,/g, ''));
  if (!Number.isFinite(n)) return null;
  const v = negative ? -Math.abs(n) : n;
  return v === 0 ? 0 : v; // normalise -0
}

/** Parse "95%", "-80%", "−45 %", "(12%)", "2.90%" or a bare number into a percent number. */
export function parsePercent(rawIn: string | null | undefined): Cell<number> {
  const raw = cleanText(rawIn);
  if (raw === '') return { raw, value: null, issue: 'blank' };
  const { text, negative } = numericCore(raw);
  const stripped = text.endsWith('%') ? text.slice(0, -1) : text;
  const v = toNumber(stripped, negative);
  return v === null ? { raw, value: null, issue: 'unparseable' } : { raw, value: v };
}

/** Parse a plain number such as "15.7", "-48.6" or "6,276". */
export function parseNumber(rawIn: string | null | undefined): Cell<number> {
  const raw = cleanText(rawIn);
  if (raw === '') return { raw, value: null, issue: 'blank' };
  const { text, negative } = numericCore(raw);
  const v = toNumber(text, negative);
  return v === null ? { raw, value: null, issue: 'unparseable' } : { raw, value: v };
}

/** Parse "$1,294", "£9.50", "€39.00", "-$5", "($12)" or "80.33" into {value, currency}. Never converts currency. */
export function parseMoney(rawIn: string | null | undefined): Cell<Money> {
  const raw = cleanText(rawIn);
  if (raw === '') return { raw, value: null, issue: 'blank' };
  let { text, negative } = numericCore(raw);
  if (text.startsWith('-')) {
    negative = true;
    text = text.slice(1);
  }
  let currency: Money['currency'] = null;
  const sym = /^([$€£])/.exec(text);
  if (sym) {
    currency = sym[1] as Money['currency'];
    text = text.slice(1);
  }
  if (text.startsWith('-')) {
    negative = true;
    text = text.slice(1);
  }
  const v = toNumber(text, negative);
  return v === null ? { raw, value: null, issue: 'unparseable' } : { raw, value: { value: v, currency } };
}

/** Singularity impact must lie in [-100, 100]; anything else is rejected. */
export function parseSingularity(rawIn: string | null | undefined): Cell<number> {
  const cell = parsePercent(rawIn);
  if (cell.value !== null && (cell.value < -100 || cell.value > 100)) {
    return { raw: cell.raw, value: null, issue: 'out-of-range' };
  }
  return cell;
}

function statusKeyText(s: string): string {
  return s.toLowerCase().replace(/[^a-z]/g, '').replace(/s$/, '');
}

const STATUS_LOOKUP = new Map<string, (typeof STATUSES)[number]>();
for (const def of STATUSES) {
  if (def.key === 'DE_RISK' && !RECOGNISE_DE_RISK) continue;
  for (const name of [def.label, def.key, ...(def.aliases ?? [])]) STATUS_LOOKUP.set(statusKeyText(name), def);
}

/** Match a status case-, whitespace-, punctuation- and plural-insensitively. */
export function canonicalStatus(rawIn: string | null | undefined): StatusCell {
  const raw = cleanText(rawIn);
  if (raw === '') return { raw, canonical: 'MISSING', label: null, rank: null };
  const def = STATUS_LOOKUP.get(statusKeyText(raw));
  if (!def) return { raw, canonical: 'UNRECOGNISED', label: null, rank: null };
  return { raw, canonical: def.key, label: def.label, rank: def.rank };
}

const TICKER_LIKE = /^[A-Z][A-Z0-9]{0,6}([.-][A-Z0-9]{1,4})?$/;

/**
 * Derive a display ticker from the sheet's "Ticker / Charts Link" cell (first token),
 * else from a parenthesised symbol in the name, else the name itself if it looks like a symbol.
 * Returns null rather than guessing.
 */
export function extractTicker(tickerCell: string, name: string): string | null {
  const first = cleanText(tickerCell).split(' ')[0];
  if (first && /[A-Za-z]/.test(first)) return first;
  const paren = /\(([A-Z][A-Z0-9.]{0,6})\)/.exec(name);
  if (paren) return paren[1];
  const n = cleanText(name);
  if (TICKER_LIKE.test(n)) return n;
  return null;
}

/** True if a string looks like a number/percent/currency rather than a name. */
export function looksNumeric(s: string): boolean {
  const t = cleanText(s);
  if (t === '') return false;
  return parsePercent(t).value !== null || parseMoney(t).value !== null;
}

/** Column index → spreadsheet letter (0 → A, 26 → AA). */
export function columnLetter(index: number): string {
  let n = index + 1;
  let s = '';
  while (n > 0) {
    const r = (n - 1) % 26;
    s = String.fromCharCode(65 + r) + s;
    n = Math.floor((n - 1) / 26);
  }
  return s;
}

/** Spreadsheet letter → zero-based index. */
export function letterIndex(letter: string): number {
  let n = 0;
  for (const ch of letter.toUpperCase()) n = n * 26 + (ch.charCodeAt(0) - 64);
  return n - 1;
}
