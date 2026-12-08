import type { ActionKey, Band, GroupKey, StatusKey } from '../../config/rules';

export type CellIssue = 'blank' | 'unparseable' | 'out-of-range' | 'missing-column';

/** A parsed spreadsheet cell. `raw` is always the exact sheet text; `value` is null when it can't be trusted. */
export interface Cell<T> {
  raw: string;
  value: T | null;
  issue?: CellIssue;
}

export interface Money {
  value: number;
  /** Currency symbol exactly as it appears in the sheet; never converted. */
  currency: '$' | '€' | '£' | null;
}

export type StatusCanonical = StatusKey | 'UNRECOGNISED' | 'MISSING';

export interface StatusCell {
  raw: string;
  canonical: StatusCanonical;
  label: string | null;
  rank: number | null;
}

export interface DerivedAction {
  key: ActionKey;
  label: string;
  group: GroupKey;
  band: Band | null;
  rationale: string;
}

export interface Chips {
  overTarget: boolean;
  cashNegative: boolean;
  deepDeviation: boolean;
}

export interface PortfolioRow {
  id: string;
  tab: string;
  rowNumber: number;
  group: string;
  /** Free-text label in column A on some rows (e.g. "Range Trader", "Uranium"). */
  tag: string | null;
  name: string;
  ticker: string | null;
  tickerRaw: string;
  price: Cell<Money>;
  status: StatusCell;
  singularity: Cell<number>;
  hardCashPct: Cell<number>;
  sharesHeldPct: Cell<number>;
  curValuePct: Cell<number>;
  deviationFromHigh: Cell<number>;
  bearExpectation: Cell<number>;
  buyRangeHigh: Cell<Money>;
  buyRangeLow: Cell<Money>;
  fromTopOfRange: Cell<number>;
  whenToTrim: string;
  egf1: Cell<number>;
  egf2: Cell<number>;
  dir1: Cell<number>;
  dir2: Cell<number>;
  pe: Cell<number>;
  peRange1: Cell<number>;
  peRange2: Cell<number>;
  action: DerivedAction;
  chips: Chips;
  warnings: string[];
}

export type ColumnKey =
  | 'name' | 'ticker' | 'price' | 'hardCashPct' | 'sharesHeldPct' | 'curValuePct' | 'singularity'
  | 'status' | 'deviationFromHigh' | 'bearExpectation' | 'buyRangeHigh' | 'buyRangeLow'
  | 'fromTopOfRange' | 'whenToTrim' | 'egf1' | 'egf2' | 'dir1' | 'dir2' | 'pe' | 'peRange1' | 'peRange2';

export interface ColumnInfo {
  key: ColumnKey;
  /** Zero-based column index, or -1 when not found. */
  index: number;
  letter: string | null;
  header: string | null;
  via: 'header' | 'letter' | 'relative' | 'missing';
}

export interface TabInfo {
  name: string;
  gid: string;
  used: boolean;
}

export interface PortfolioPayload {
  fetchedAt: string;
  sheetTitle: string | null;
  sheetId: string;
  tabs: TabInfo[];
  columns: ColumnInfo[];
  rows: PortfolioRow[];
  warnings: string[];
  stale?: boolean;
  staleAgeSec?: number;
  error?: string;
}
