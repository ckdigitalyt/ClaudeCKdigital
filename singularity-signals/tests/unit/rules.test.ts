import { describe, expect, it } from 'vitest';
import { ACTIONS, MATRIX, THRESHOLDS, rationaleFor, type ActionKey, type Band, type StatusKey } from '../../config/rules';
import { canonicalStatus } from '../../src/lib/normalise';
import { deriveAction, deriveChips, fBand } from '../../src/lib/rules';

const F_FOR: Record<Band, number[]> = { high: [50, 85, 100], pos: [0, 25, 49.9], neg: [-0.1, -30, -49.9], danger: [-50, -80, -100] };

// Spec matrix, typed out independently of config/rules.ts so the test catches drift.
const EXPECTED: [string, StatusKey, Record<Band, ActionKey>][] = [
  ['Back up the Truck', 'BACK_UP_THE_TRUCK', { high: 'STRONG_BUY', pos: 'BUY', neg: 'BUY_SMALL', danger: 'BUY_SMALL' }],
  ['Getting Lucky Buys', 'GETTING_LUCKY_BUYS', { high: 'STRONG_BUY', pos: 'BUY', neg: 'BUY_SMALL', danger: 'BUY_SMALL' }],
  ['Deep Value Buys', 'DEEP_VALUE_BUYS', { high: 'STRONG_BUY', pos: 'BUY', neg: 'BUY_SMALL', danger: 'BUY_SMALL' }],
  ['Buy Zone', 'BUY_ZONE', { high: 'BUY', pos: 'BUY', neg: 'BUY_SMALL', danger: 'WATCH' }],
  ['Near Buy', 'NEAR_BUY', { high: 'ACCUMULATE_LIGHT', pos: 'WATCH', neg: 'WATCH', danger: 'WATCH' }],
  ['HOLD', 'HOLD', { high: 'HOLD', pos: 'HOLD', neg: 'HOLD_DERISK_BIAS', danger: 'DERISK_RALLIES' }],
  ['Near Trim', 'NEAR_TRIM', { high: 'HOLD_PREP_TRIM', pos: 'TRIM_LIGHT', neg: 'TRIM', danger: 'SELL_STRENGTH' }],
  ['Trim Target', 'TRIM_TARGET', { high: 'TRIM_KEEP_CORE', pos: 'TRIM', neg: 'SELL_STRENGTH', danger: 'SELL_EXIT' }],
];

const LABELS: Record<ActionKey, string> = {
  STRONG_BUY: 'STRONG BUY', BUY: 'BUY', BUY_SMALL: 'BUY SMALL (trade only)', ACCUMULATE_LIGHT: 'ACCUMULATE (light)', WATCH: 'WATCH',
  HOLD: 'HOLD', HOLD_DERISK_BIAS: 'HOLD (de-risk bias)', DERISK_RALLIES: 'DE-RISK on rallies', HOLD_PREP_TRIM: 'HOLD (prepare to trim)',
  TRIM_LIGHT: 'TRIM (light)', TRIM: 'TRIM', TRIM_KEEP_CORE: 'TRIM (keep core)', SELL_STRENGTH: 'SELL into strength',
  SELL_EXIT: 'SELL / EXIT into strength', REVIEW: 'REVIEW (nothing inferred)',
};

const cases = EXPECTED.flatMap(([label, key, bands]) =>
  (Object.keys(bands) as Band[]).flatMap((band) => F_FOR[band].map((f) => ({ label, key, band, f, action: bands[band] }))),
);

describe('action matrix (8 statuses × 4 bands, 3 F values each = 96 cases)', () => {
  it.each(cases)('$label @ F=$f ($band) → $action', ({ label, key, band, f, action }) => {
    const status = canonicalStatus(label);
    expect(status.canonical).toBe(key);
    const a = deriveAction(status, f);
    expect(a.key).toBe(action);
    expect(a.band).toBe(band);
    expect(a.label).toBe(LABELS[action]);
    expect(a.rationale.length).toBeGreaterThan(10);
  });

  it('config MATRIX matches the spec table', () => {
    for (const [, key, bands] of EXPECTED) expect(MATRIX[key]).toEqual(bands);
  });
});

describe('REVIEW cases (nothing inferred)', () => {
  it.each([
    ['MOONSHOT', 85], ['MOONSHOT', null], ['550.0%', -20], ['', 50], ['', null],
    ['Back up the Truck', null], ['HOLD', null], ['Trim Target', null], ['Buy Zone', null],
  ] as [string, number | null][])('status %j, F %j → REVIEW', (raw, f) => {
    const a = deriveAction(canonicalStatus(raw), f);
    expect(a.key).toBe('REVIEW');
    expect(a.group).toBe('review');
  });
  it('explains why', () => {
    expect(deriveAction(canonicalStatus('X'), 10).rationale).toMatch(/not one of the recognised/);
    expect(deriveAction(canonicalStatus(''), 10).rationale).toMatch(/blank/);
    expect(deriveAction(canonicalStatus('HOLD'), null).rationale).toMatch(/Singularity/);
  });
});

describe('DE-RISK (sheet-specific extra status)', () => {
  it.each([90, 10, -10, -90])('F=%s → DE-RISK on rallies', (f) => {
    const a = deriveAction(canonicalStatus('DE-RISK'), f);
    expect(a.key).toBe('DERISK_RALLIES');
    expect(a.group).toBe('hold');
    expect(a.rationale).toMatch(/never panic-sell/);
  });
});

describe('bands and rationale', () => {
  it('band boundaries follow THRESHOLDS', () => {
    expect(fBand(THRESHOLDS.F_HIGH)).toBe('high');
    expect(fBand(THRESHOLDS.F_NEG)).toBe('pos');
    expect(fBand(THRESHOLDS.F_DANGER)).toBe('danger');
    expect(fBand(THRESHOLDS.F_DANGER + 0.01)).toBe('neg');
  });
  it('prime radiant example text', () => {
    expect(rationaleFor('BUY_ZONE', 'high', 'BUY')).toBe("Buy-zone status + strong singularity tailwind (author's 'prime radiant' combo).");
    expect(deriveAction(canonicalStatus('Getting Lucky Buys'), 85).rationale).toMatch(/prime radiant/);
  });
  it('every action maps to a board group', () => {
    for (const a of Object.values(ACTIONS)) expect(a.group).toBeTruthy();
  });
});

describe('chips never change the action', () => {
  const cell = (value: number | null) => ({ raw: value === null ? '' : `${value}%`, value });
  it('over target / negative cash / deep deviation', () => {
    expect(deriveChips(cell(-5), cell(118), cell(-40))).toEqual({ overTarget: true, cashNegative: true, deepDeviation: true });
    expect(deriveChips(cell(5), cell(100), cell(-39.9))).toEqual({ overTarget: false, cashNegative: false, deepDeviation: false });
    expect(deriveChips(cell(null), cell(null), cell(null))).toEqual({ overTarget: false, cashNegative: false, deepDeviation: false });
  });
});
