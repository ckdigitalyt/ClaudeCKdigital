/**
 * Singularity Signals — decision rules.
 *
 * Everything that drives the derived "Action" lives here, so thresholds and
 * wording can be changed without touching application code.
 * Source: Nadeem Walayat, "AI Singularity Reckoning – Tech Stocks" (Dec 2026).
 */

/** Singularity (Column F) thresholds, in percent. */
export const THRESHOLDS = {
  /** F >= F_HIGH is a strong singularity tailwind. */
  F_HIGH: 50,
  /** F >= F_NEG (and < F_HIGH) is a neutral-to-positive impact. */
  F_NEG: 0,
  /** F <= F_DANGER is the AI danger zone. */
  F_DANGER: -50,
  /** Column S (% deviation from all-time high) at or below this earns the "Deep deviation" chip. */
  DEEP_DEVIATION: -40,
  /** Column D (shares held % of target) above this earns the "Over target" chip. */
  OVER_TARGET: 100,
} as const;

export type Band = 'high' | 'pos' | 'neg' | 'danger';

export const BANDS: { key: Band; label: string; short: string }[] = [
  { key: 'high', label: `F ≥ ${THRESHOLDS.F_HIGH}`, short: 'Strong tailwind' },
  { key: 'pos', label: `${THRESHOLDS.F_NEG} ≤ F < ${THRESHOLDS.F_HIGH}`, short: 'Mild / neutral' },
  { key: 'neg', label: `${THRESHOLDS.F_DANGER} < F < ${THRESHOLDS.F_NEG}`, short: 'Headwind' },
  { key: 'danger', label: `F ≤ ${THRESHOLDS.F_DANGER}`, short: 'AI danger zone' },
];

export type StatusKey =
  | 'BACK_UP_THE_TRUCK'
  | 'GETTING_LUCKY_BUYS'
  | 'DEEP_VALUE_BUYS'
  | 'BUY_ZONE'
  | 'NEAR_BUY'
  | 'HOLD'
  | 'NEAR_TRIM'
  | 'TRIM_TARGET'
  | 'DE_RISK';

export interface StatusDef {
  key: StatusKey;
  label: string;
  /** The author's order of buy importance (1 = strongest buy). */
  rank: number;
  tone: 'buy' | 'near-buy' | 'hold' | 'trim' | 'derisk';
  /** Extra spellings seen in the sheet. Matching is case/space/punctuation/plural-insensitive anyway. */
  aliases?: string[];
  /** True for statuses beyond the article's canonical eight. */
  extra?: boolean;
}

export const STATUSES: StatusDef[] = [
  { key: 'BACK_UP_THE_TRUCK', label: 'Back up the Truck', rank: 1, tone: 'buy', aliases: ['Backup the Truck'] },
  { key: 'GETTING_LUCKY_BUYS', label: 'Getting Lucky Buys', rank: 2, tone: 'buy' },
  { key: 'DEEP_VALUE_BUYS', label: 'Deep Value Buys', rank: 3, tone: 'buy' },
  { key: 'BUY_ZONE', label: 'Buy Zone', rank: 4, tone: 'buy' },
  { key: 'NEAR_BUY', label: 'Near Buy', rank: 5, tone: 'near-buy' },
  { key: 'HOLD', label: 'HOLD', rank: 6, tone: 'hold' },
  { key: 'NEAR_TRIM', label: 'Near Trim', rank: 7, tone: 'trim' },
  { key: 'TRIM_TARGET', label: 'Trim Target', rank: 8, tone: 'trim' },
  // Not one of the article's eight, but the sheet uses it for its own
  // "Stocks to De-Risk – AI Danger Zone!" section. See DECISIONS.md (D-07).
  { key: 'DE_RISK', label: 'De-Risk', rank: 9, tone: 'derisk', extra: true },
];

/** Set to false to send the sheet's DE-RISK status to REVIEW like any other unknown status. */
export const RECOGNISE_DE_RISK = true;

export type ActionKey =
  | 'STRONG_BUY'
  | 'BUY'
  | 'BUY_SMALL'
  | 'ACCUMULATE_LIGHT'
  | 'WATCH'
  | 'HOLD'
  | 'HOLD_DERISK_BIAS'
  | 'DERISK_RALLIES'
  | 'HOLD_PREP_TRIM'
  | 'TRIM_LIGHT'
  | 'TRIM'
  | 'TRIM_KEEP_CORE'
  | 'SELL_STRENGTH'
  | 'SELL_EXIT'
  | 'REVIEW';

export type GroupKey = 'strong-buy' | 'buy' | 'accumulate' | 'hold' | 'trim' | 'sell' | 'watch' | 'review';

export const GROUPS: { key: GroupKey; label: string; blurb: string }[] = [
  { key: 'strong-buy', label: 'Strong Buy', blurb: 'Top buy status with a strong singularity tailwind.' },
  { key: 'buy', label: 'Buy', blurb: 'Buy statuses, including small trade-only buys.' },
  { key: 'accumulate', label: 'Accumulate', blurb: 'Near the buy zone with a strong tailwind — build lightly.' },
  { key: 'hold', label: 'Hold', blurb: 'Hold, including de-risk variants for negative scores.' },
  { key: 'trim', label: 'Trim', blurb: 'Take some profit into strength with limit orders.' },
  { key: 'sell', label: 'Sell / Exit', blurb: 'Sell into strength — never panic-sell.' },
  { key: 'watch', label: 'Watch', blurb: 'Not yet actionable; wait for a better entry.' },
  { key: 'review', label: 'Review', blurb: 'Status unrecognised or Singularity missing — nothing inferred.' },
];

export const ACTIONS: Record<ActionKey, { label: string; group: GroupKey }> = {
  STRONG_BUY: { label: 'STRONG BUY', group: 'strong-buy' },
  BUY: { label: 'BUY', group: 'buy' },
  BUY_SMALL: { label: 'BUY SMALL (trade only)', group: 'buy' },
  ACCUMULATE_LIGHT: { label: 'ACCUMULATE (light)', group: 'accumulate' },
  WATCH: { label: 'WATCH', group: 'watch' },
  HOLD: { label: 'HOLD', group: 'hold' },
  HOLD_DERISK_BIAS: { label: 'HOLD (de-risk bias)', group: 'hold' },
  DERISK_RALLIES: { label: 'DE-RISK on rallies', group: 'hold' },
  HOLD_PREP_TRIM: { label: 'HOLD (prepare to trim)', group: 'hold' },
  TRIM_LIGHT: { label: 'TRIM (light)', group: 'trim' },
  TRIM: { label: 'TRIM', group: 'trim' },
  TRIM_KEEP_CORE: { label: 'TRIM (keep core)', group: 'trim' },
  SELL_STRENGTH: { label: 'SELL into strength', group: 'sell' },
  SELL_EXIT: { label: 'SELL / EXIT into strength', group: 'sell' },
  REVIEW: { label: 'REVIEW (nothing inferred)', group: 'review' },
};

const TOP_BUY: Record<Band, ActionKey> = { high: 'STRONG_BUY', pos: 'BUY', neg: 'BUY_SMALL', danger: 'BUY_SMALL' };

/** The action matrix: status × singularity band → action. Encoded exactly as specified. */
export const MATRIX: Record<StatusKey, Record<Band, ActionKey>> = {
  BACK_UP_THE_TRUCK: TOP_BUY,
  GETTING_LUCKY_BUYS: TOP_BUY,
  DEEP_VALUE_BUYS: TOP_BUY,
  BUY_ZONE: { high: 'BUY', pos: 'BUY', neg: 'BUY_SMALL', danger: 'WATCH' },
  NEAR_BUY: { high: 'ACCUMULATE_LIGHT', pos: 'WATCH', neg: 'WATCH', danger: 'WATCH' },
  HOLD: { high: 'HOLD', pos: 'HOLD', neg: 'HOLD_DERISK_BIAS', danger: 'DERISK_RALLIES' },
  NEAR_TRIM: { high: 'HOLD_PREP_TRIM', pos: 'TRIM_LIGHT', neg: 'TRIM', danger: 'SELL_STRENGTH' },
  TRIM_TARGET: { high: 'TRIM_KEEP_CORE', pos: 'TRIM', neg: 'SELL_STRENGTH', danger: 'SELL_EXIT' },
  // The author has already flagged these to de-risk: trim into rallies whatever F says.
  DE_RISK: { high: 'DERISK_RALLIES', pos: 'DERISK_RALLIES', neg: 'DERISK_RALLIES', danger: 'DERISK_RALLIES' },
};

const STATUS_PHRASE: Record<StatusKey, string> = {
  BACK_UP_THE_TRUCK: '"Back up the Truck" status',
  GETTING_LUCKY_BUYS: '"Getting Lucky" buy status',
  DEEP_VALUE_BUYS: 'Deep-value buy status',
  BUY_ZONE: 'Buy-zone status',
  NEAR_BUY: 'Near-buy status',
  HOLD: 'Hold status',
  NEAR_TRIM: 'Near-trim status',
  TRIM_TARGET: 'Trim-target status',
  DE_RISK: "Author's De-Risk status",
};

const BAND_PHRASE: Record<Band, string> = {
  high: 'strong singularity tailwind',
  pos: 'mild/neutral singularity impact',
  neg: 'singularity headwind',
  danger: 'AI danger-zone score',
};

const SUFFIX: Partial<Record<ActionKey, string>> = {
  STRONG_BUY: " (author's 'prime radiant' combo).",
  BUY: ' — buy with limit orders.',
  BUY_SMALL: ' — deep-dip trade only, smaller size.',
  ACCUMULATE_LIGHT: ' — build lightly ahead of the buy zone.',
  WATCH: ' — wait for a deeper deviation.',
  HOLD: ' — sit tight.',
  HOLD_DERISK_BIAS: ' — hold, lean towards trimming rallies.',
  DERISK_RALLIES: ' — trim into rallies with limit orders, never panic-sell.',
  HOLD_PREP_TRIM: ' — hold, set trim limits above.',
  TRIM_LIGHT: ' — trim lightly into strength.',
  TRIM: ' — trim into strength with limit orders.',
  TRIM_KEEP_CORE: ' — take profits but keep a core position.',
  SELL_STRENGTH: ' — sell into strength, not into weakness.',
  SELL_EXIT: ' — exit into strength with limit orders.',
};

/** One-line rationale for a recognised status + band. */
export function rationaleFor(status: StatusKey, band: Band, action: ActionKey): string {
  if (status === 'BUY_ZONE' && band === 'high') {
    return "Buy-zone status + strong singularity tailwind (author's 'prime radiant' combo).";
  }
  if (status === 'DE_RISK') {
    return `${STATUS_PHRASE.DE_RISK} + ${BAND_PHRASE[band]}${SUFFIX.DERISK_RALLIES}`;
  }
  return `${STATUS_PHRASE[status]} + ${BAND_PHRASE[band]}${SUFFIX[action] ?? '.'}`;
}

export const REVIEW_RATIONALE = {
  unrecognised: 'Status not one of the recognised values — shown raw, nothing inferred.',
  missingStatus: 'Status cell is blank — nothing inferred.',
  missingF: 'Singularity score missing or invalid — nothing inferred.',
};

/** The article's portfolio principles, shown as a rules panel on the Method page. */
export const PRINCIPLES: { title: string; body: string }[] = [
  { title: 'Status + Singularity first', body: 'Column N (stock status) together with Column F (Singularity impact) is the primary indicator. The strongest buys are buy statuses with a high positive Singularity score.' },
  { title: 'De-risk, never panic', body: 'Negative-score stocks are de-risked by trimming into rallies with limit orders — never panic-sold. Buy them only on deep dips, in smaller size.' },
  { title: 'Judge each stock on its own', body: 'Ignore the index. Each stock is assessed on its own status, score, valuation and deviation from its high.' },
  { title: 'Limit orders only', body: 'Use limit orders. No stop losses.' },
  { title: 'No leverage', body: 'No margin and no leveraged ETFs.' },
  { title: 'Keep powder dry', body: 'Keep cash available to buy deep deviations from the high.' },
];
