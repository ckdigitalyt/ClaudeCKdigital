import { GROUPS, type GroupKey } from '../../config/rules';
import type { PortfolioRow } from './types';

export interface Filters {
  q: string;
  action: GroupKey | '';
  status: string;
  group: string;
  fMin: number | null;
  fMax: number | null;
}

export const EMPTY_FILTERS: Filters = { q: '', action: '', status: '', group: '', fMin: null, fMax: null };

export type SortKey = 'ticker' | 'group' | 'status' | 'singularity' | 'action' | 'price' | 'sharesHeld' | 'hardCash' | 'deviation';
export interface Sort {
  key: SortKey;
  dir: 'asc' | 'desc';
}

const GROUP_ORDER = new Map(GROUPS.map((g, i) => [g.key, i]));

export function filterRows(rows: PortfolioRow[], f: Filters): PortfolioRow[] {
  const q = f.q.trim().toLowerCase();
  return rows.filter((r) => {
    if (q && !`${r.ticker ?? ''} ${r.name} ${r.tickerRaw} ${r.group}`.toLowerCase().includes(q)) return false;
    if (f.action && r.action.group !== f.action) return false;
    if (f.status && statusFilterKey(r) !== f.status) return false;
    if (f.group && r.group !== f.group) return false;
    if (f.fMin !== null || f.fMax !== null) {
      const v = r.singularity.value;
      if (v === null) return false;
      if (f.fMin !== null && v < f.fMin) return false;
      if (f.fMax !== null && v > f.fMax) return false;
    }
    return true;
  });
}

/** The value used by the status filter: canonical key, or the raw text for unknown statuses. */
export function statusFilterKey(r: PortfolioRow): string {
  if (r.status.canonical === 'UNRECOGNISED') return `raw:${r.status.raw}`;
  return r.status.canonical;
}

function sortValue(r: PortfolioRow, key: SortKey): string | number | null {
  switch (key) {
    case 'ticker': return (r.ticker ?? r.name).toLowerCase();
    case 'group': return r.group.toLowerCase();
    case 'status': return r.status.rank ?? 99;
    case 'singularity': return r.singularity.value;
    case 'action': return (GROUP_ORDER.get(r.action.group) ?? 99) * 100 + (r.status.rank ?? 99);
    case 'price': return r.price.value?.value ?? null;
    case 'sharesHeld': return r.sharesHeldPct.value;
    case 'hardCash': return r.hardCashPct.value;
    case 'deviation': return r.deviationFromHigh.value;
  }
}

/** Stable sort; null values always sink to the bottom. */
export function sortRows(rows: PortfolioRow[], s: Sort): PortfolioRow[] {
  const dir = s.dir === 'asc' ? 1 : -1;
  return rows
    .map((r, i) => ({ r, i, v: sortValue(r, s.key) }))
    .sort((a, b) => {
      if (a.v === null && b.v === null) return a.i - b.i;
      if (a.v === null) return 1;
      if (b.v === null) return -1;
      if (a.v < b.v) return -dir;
      if (a.v > b.v) return dir;
      return a.i - b.i;
    })
    .map((x) => x.r);
}

/** Board order: group, then the author's status rank, then Singularity (desc). */
export function boardSort(rows: PortfolioRow[]): PortfolioRow[] {
  return sortRows(sortRows(rows, { key: 'singularity', dir: 'desc' }), { key: 'status', dir: 'asc' });
}

export function countByGroup(rows: PortfolioRow[]): Record<GroupKey, number> {
  const out = Object.fromEntries(GROUPS.map((g) => [g.key, 0])) as Record<GroupKey, number>;
  for (const r of rows) out[r.action.group]++;
  return out;
}

function csvCell(v: string): string {
  return /[",\n\r]/.test(v) || /^[=+\-@]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v;
}

/** CSV of the current view, using the sheet's raw text for every sheet value. */
export function toCsv(rows: PortfolioRow[]): string {
  const header = ['Ticker', 'Name', 'Group', 'Status (author)', 'Singularity (F)', 'Action (derived)', 'Rationale (derived)', 'Last price', 'Shares held % of target (D)', 'Hard cash % of target (C)', '% deviation from ATH', 'Buying range from', 'Buying range to', 'Sheet row', 'Warnings'];
  const lines = [header.map(csvCell).join(',')];
  for (const r of rows) {
    lines.push([
      r.ticker ?? '', r.name, r.group, r.status.raw, r.singularity.raw, r.action.label, r.action.rationale, r.price.raw,
      r.sharesHeldPct.raw, r.hardCashPct.raw, r.deviationFromHigh.raw, r.buyRangeHigh.raw, r.buyRangeLow.raw, String(r.rowNumber), r.warnings.join('; '),
    ].map(csvCell).join(','));
  }
  return lines.join('\r\n') + '\r\n';
}

/** "updated 23 s ago" style relative time. */
export function relativeAge(fromIso: string, nowMs: number): string {
  const s = Math.max(0, Math.round((nowMs - new Date(fromIso).getTime()) / 1000));
  if (!Number.isFinite(s)) return 'unknown';
  if (s < 60) return `${s} s ago`;
  const m = Math.floor(s / 60);
  if (m < 60) return `${m} min ago`;
  const h = Math.floor(m / 60);
  if (h < 48) return `${h} h ago`;
  return `${Math.floor(h / 24)} d ago`;
}

/** Pull the sheet's own date out of its title, e.g. "7th Dec 2026". */
export function sheetDate(title: string | null): string | null {
  if (!title) return null;
  const m = /(\d{1,2}(?:st|nd|rd|th)?\s+[A-Z][a-z]{2,8}\.?\s+\d{4})/.exec(title);
  return m ? m[1] : null;
}
