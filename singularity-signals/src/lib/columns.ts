import { cleanText, columnLetter, letterIndex } from './normalise';
import type { ColumnInfo, ColumnKey } from './types';

interface ColumnSpec {
  key: ColumnKey;
  /** Tested against the squashed header (lowercase, letters/digits only). */
  patterns: RegExp[];
  /** Fallback column letter, used only if no header matches. */
  letter?: string;
  /** Which match to take when several headers match (0 = first). */
  occurrence?: number;
  required?: boolean;
}

/**
 * Header-text mapping (fuzzy, case-insensitive). Letters are a fallback only;
 * they reflect the sheet as discovered on 8 Dec 2026 (see docs/schema-discovered.md).
 */
export const COLUMN_SPECS: ColumnSpec[] = [
  { key: 'name', patterns: [/^stock$/, /^stocks?name$/, /^company$/], letter: 'B', required: true },
  { key: 'ticker', patterns: [/^ticker/, /ticker/], letter: 'I' },
  { key: 'price', patterns: [/^lastprice$/, /^currentprice$/, /^curprice$/, /^price$/], letter: 'M', required: true },
  { key: 'hardCashPct', patterns: [/^hardcash/], letter: 'C', required: true },
  { key: 'sharesHeldPct', patterns: [/^sharesheld/], letter: 'D', required: true },
  { key: 'curValuePct', patterns: [/^curvalue/, /^currentvalue/], letter: 'E' },
  { key: 'singularity', patterns: [/singularity/], letter: 'F', required: true },
  { key: 'status', patterns: [/stockstatus/, /^status$/], letter: 'N', required: true },
  { key: 'whenToTrim', patterns: [/^whentotrim/], letter: 'O' },
  { key: 'deviationFromHigh', patterns: [/deviationfrom(ath|high|alltimehigh)/, /offhigh/, /fromhigh/], letter: 'S', required: true },
  { key: 'bearExpectation', patterns: [/bear/, /^drawdown20/], letter: 'T' },
  { key: 'buyRangeHigh', patterns: [/^buyingrange/], letter: 'J' },
  { key: 'fromTopOfRange', patterns: [/fromtopofbuyingrange/], letter: 'L' },
  { key: 'egf1', patterns: [/^earningsgrowthfactor$/, /^egf$/], letter: 'X' },
  { key: 'egf2', patterns: [/^egf[1!i]?2m$/, /^egf12m$/], letter: 'Y' },
  { key: 'dir1', patterns: [/^egfdir(ection)?oftravel$/], letter: 'Z', occurrence: 0 },
  { key: 'dir2', patterns: [/^egfdir(ection)?oftravel$/], letter: 'AA', occurrence: 1 },
  { key: 'pe', patterns: [/^p?eratio$/], letter: 'AE' },
  { key: 'peRange1', patterns: [/^p?epercentofrange$/], letter: 'AF' },
  { key: 'peRange2', patterns: [/^forwardp?epercentofrange$/], letter: 'AG' },
];

export const REQUIRED_KEYS: ColumnKey[] = COLUMN_SPECS.filter((s) => s.required).map((s) => s.key);

export function squash(header: string): string {
  return cleanText(header).toLowerCase().replace(/[^a-z0-9!]/g, '');
}

/** Find the header row: the first of the first 15 rows containing a "status" header. */
export function findHeaderRow(rows: string[][]): number {
  const limit = Math.min(rows.length, 15);
  for (let i = 0; i < limit; i++) {
    if (rows[i].some((c) => /stockstatus/.test(squash(c)))) return i;
  }
  for (let i = 0; i < limit; i++) {
    if (rows[i].some((c) => squash(c) === 'status')) return i;
  }
  return -1;
}

/** Map logical keys to column indexes by header text, falling back to letters. */
export function mapColumns(header: string[]): { columns: ColumnInfo[]; warnings: string[] } {
  const squashed = header.map(squash);
  const columns: ColumnInfo[] = [];
  const warnings: string[] = [];

  for (const spec of COLUMN_SPECS) {
    let index = -1;
    for (const re of spec.patterns) {
      const hits = squashed.flatMap((h, i) => (h && re.test(h) ? [i] : []));
      const pick = hits[spec.occurrence ?? 0];
      if (pick !== undefined) {
        index = pick;
        break;
      }
    }
    if (index >= 0) {
      columns.push({ key: spec.key, index, letter: columnLetter(index), header: cleanText(header[index]), via: 'header' });
      continue;
    }
    if (spec.letter) {
      const li = letterIndex(spec.letter);
      if (li < header.length) {
        columns.push({ key: spec.key, index: li, letter: spec.letter, header: cleanText(header[li]) || null, via: 'letter' });
        warnings.push(`Column "${spec.key}" not found by header; using letter fallback ${spec.letter}.`);
        continue;
      }
    }
    columns.push({ key: spec.key, index: -1, letter: null, header: null, via: 'missing' });
    warnings.push(`Column "${spec.key}" not found in the sheet${spec.required ? ' (required)' : ''}.`);
  }

  // The buying range spans two columns: "BUYING RANGE" (From/high) and the next column (To/low).
  const high = columns.find((c) => c.key === 'buyRangeHigh');
  if (high && high.index >= 0) {
    const li = high.index + 1;
    columns.push({ key: 'buyRangeLow', index: li, letter: columnLetter(li), header: cleanText(header[li]) || null, via: 'relative' });
  } else {
    columns.push({ key: 'buyRangeLow', index: -1, letter: null, header: null, via: 'missing' });
  }
  return { columns, warnings };
}
