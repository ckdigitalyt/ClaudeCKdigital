import Papa from 'papaparse';
import { columnsLabel } from './labels';
import { mapColumns, findHeaderRow, REQUIRED_KEYS } from './columns';
import {
  canonicalStatus, cleanText, extractTicker, looksNumeric, parseMoney, parseNumber, parsePercent, parseSingularity,
} from './normalise';
import { deriveAction, deriveChips } from './rules';
import type { Cell, ColumnInfo, ColumnKey, Money, PortfolioRow } from './types';

export interface ParseResult {
  columns: ColumnInfo[];
  rows: PortfolioRow[];
  warnings: string[];
  headerRow: number;
}

export function csvToRows(csv: string): string[][] {
  const out = Papa.parse<string[]>(csv, { skipEmptyLines: false });
  return out.data.map((r) => (Array.isArray(r) ? r.map((c) => (c ?? '').toString()) : []));
}

function issueText(label: string, cell: Cell<unknown>): string | null {
  if (!cell.issue) return null;
  if (cell.issue === 'blank') return `${label} is blank`;
  if (cell.issue === 'out-of-range') return `${label} "${cell.raw}" is outside −100…+100 and was ignored`;
  if (cell.issue === 'missing-column') return `${label} column not found`;
  return `${label} "${cell.raw}" could not be parsed`;
}

/**
 * Parse one sheet tab. Skips blank, header, total and section rows (keeping the
 * section as `group`), keeps duplicates, and never fills a missing value.
 */
export function parsePortfolio(csv: string, tab: string): ParseResult {
  const grid = csvToRows(csv);
  const headerRow = findHeaderRow(grid);
  if (headerRow < 0) {
    return { columns: [], rows: [], warnings: [`Tab "${tab}": no header row with a STOCK STATUS column was found.`], headerRow };
  }
  const { columns, warnings } = mapColumns(grid[headerRow]);
  const col = new Map(columns.map((c) => [c.key, c.index]));
  const get = (r: string[], key: ColumnKey): string | undefined => {
    const i = col.get(key) ?? -1;
    return i < 0 ? undefined : (r[i] ?? '');
  };
  const missingCell = <T,>(): Cell<T> => ({ raw: '', value: null, issue: 'missing-column' });
  const pct = (r: string[], k: ColumnKey) => { const v = get(r, k); return v === undefined ? missingCell<number>() : parsePercent(v); };
  const num = (r: string[], k: ColumnKey) => { const v = get(r, k); return v === undefined ? missingCell<number>() : parseNumber(v); };
  const money = (r: string[], k: ColumnKey) => { const v = get(r, k); return v === undefined ? missingCell<Money>() : parseMoney(v); };

  const rows: PortfolioRow[] = [];
  let group = '';
  let skippedStockLike = 0;

  for (let i = headerRow + 1; i < grid.length; i++) {
    const r = grid[i];
    if (!r.some((c) => cleanText(c) !== '')) continue;
    const name = cleanText(get(r, 'name'));
    const statusRaw = cleanText(get(r, 'status'));
    const fRaw = cleanText(get(r, 'singularity'));
    const priceCell = money(r, 'price');
    const status = canonicalStatus(statusRaw);
    const colA = cleanText(r[0]);

    const recognised = status.canonical !== 'MISSING' && status.canonical !== 'UNRECOGNISED';
    const isData =
      name !== '' && !looksNumeric(name) && (statusRaw !== '' || fRaw !== '') && (priceCell.value !== null || recognised);

    if (!isData) {
      // Section header: text in column A on a row with no status, score or price.
      const tickerText = cleanText(get(r, 'ticker'));
      if (
        colA && !looksNumeric(colA) && !recognised && priceCell.value === null &&
        parsePercent(fRaw).value === null && (name === '' || tickerText === '' || /ticker/i.test(tickerText))
      ) group = colA;
      if (name && !looksNumeric(name) && priceCell.value !== null && statusRaw === '' && fRaw === '') skippedStockLike++;
      continue;
    }

    const singularity = parseSingularity(get(r, 'singularity'));
    const hardCashPct = pct(r, 'hardCashPct');
    const sharesHeldPct = pct(r, 'sharesHeldPct');
    const deviationFromHigh = pct(r, 'deviationFromHigh');
    const tickerRaw = cleanText(get(r, 'ticker'));
    const rowWarnings: string[] = [];
    const L = columnsLabel;
    for (const [label, cell] of [
      [L.price, priceCell], [L.singularity, singularity], [L.sharesHeldPct, sharesHeldPct], [L.deviationFromHigh, deviationFromHigh],
      [L.hardCashPct, hardCashPct],
    ] as const) {
      // Blank exposure/deviation cells are flagged on the cell itself; only
      // action-critical blanks and unparseable values become row warnings.
      const critical = label === L.price || label === L.singularity;
      if (cell.issue === 'blank' && !critical) continue;
      const t = issueText(label, cell);
      if (t) rowWarnings.push(t);
    }
    if (status.canonical === 'MISSING') rowWarnings.push('Status is blank');
    if (status.canonical === 'UNRECOGNISED') rowWarnings.push(`Status "${status.raw}" is not a recognised value`);

    const isAColTag = colA !== '' && !/^\d+$/.test(colA);
    rows.push({
      id: `${tab}!${i + 1}`,
      tab,
      rowNumber: i + 1,
      group: group || tab,
      tag: isAColTag ? colA : null,
      name,
      ticker: extractTicker(tickerRaw, name),
      tickerRaw,
      price: priceCell,
      status,
      singularity,
      hardCashPct,
      sharesHeldPct,
      curValuePct: pct(r, 'curValuePct'),
      deviationFromHigh,
      bearExpectation: pct(r, 'bearExpectation'),
      buyRangeHigh: money(r, 'buyRangeHigh'),
      buyRangeLow: money(r, 'buyRangeLow'),
      fromTopOfRange: pct(r, 'fromTopOfRange'),
      whenToTrim: cleanText(get(r, 'whenToTrim')),
      egf1: pct(r, 'egf1'),
      egf2: pct(r, 'egf2'),
      dir1: pct(r, 'dir1'),
      dir2: pct(r, 'dir2'),
      pe: num(r, 'pe'),
      peRange1: pct(r, 'peRange1'),
      peRange2: pct(r, 'peRange2'),
      action: deriveAction(status, singularity.value),
      chips: deriveChips(hardCashPct, sharesHeldPct, deviationFromHigh),
      warnings: rowWarnings,
    });
  }

  const missingRequired = REQUIRED_KEYS.filter((k) => (col.get(k) ?? -1) < 0);
  if (missingRequired.length) warnings.push(`Required columns missing: ${missingRequired.join(', ')}.`);
  if (skippedStockLike) warnings.push(`${skippedStockLike} row(s) with a name and price but no status or Singularity score were skipped.`);
  const unrecognised = rows.filter((r) => r.status.canonical === 'UNRECOGNISED');
  if (unrecognised.length) {
    const vals = [...new Set(unrecognised.map((r) => r.status.raw))];
    warnings.push(`${unrecognised.length} row(s) have an unrecognised status: ${vals.map((v) => `"${v}"`).join(', ')}.`);
  }
  return { columns, rows, warnings: warnings.map((w) => `Tab "${tab}": ${w}`), headerRow };
}
