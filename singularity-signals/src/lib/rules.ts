import { ACTIONS, MATRIX, REVIEW_RATIONALE, THRESHOLDS, rationaleFor, type Band } from '../../config/rules';
import type { Cell, Chips, DerivedAction, StatusCell } from './types';

/** Which singularity band an F value falls into. */
export function fBand(f: number): Band {
  if (f >= THRESHOLDS.F_HIGH) return 'high';
  if (f >= THRESHOLDS.F_NEG) return 'pos';
  if (f > THRESHOLDS.F_DANGER) return 'neg';
  return 'danger';
}

function review(rationale: string, band: Band | null): DerivedAction {
  return { key: 'REVIEW', ...ACTIONS.REVIEW, band, rationale };
}

/** The single derived layer: status (Column N) × singularity (Column F) → Action. */
export function deriveAction(status: StatusCell, f: number | null): DerivedAction {
  const band = f === null ? null : fBand(f);
  if (status.canonical === 'MISSING') return review(REVIEW_RATIONALE.missingStatus, band);
  if (status.canonical === 'UNRECOGNISED') return review(REVIEW_RATIONALE.unrecognised, band);
  if (band === null) return review(REVIEW_RATIONALE.missingF, null);
  const key = MATRIX[status.canonical][band];
  return { key, ...ACTIONS[key], band, rationale: rationaleFor(status.canonical, band, key) };
}

/** Display chips. These never change the Action. */
export function deriveChips(hardCash: Cell<number>, sharesHeld: Cell<number>, deviation: Cell<number>): Chips {
  return {
    overTarget: sharesHeld.value !== null && sharesHeld.value > THRESHOLDS.OVER_TARGET,
    cashNegative: hardCash.value !== null && hardCash.value < 0,
    deepDeviation: deviation.value !== null && deviation.value <= THRESHOLDS.DEEP_DEVIATION,
  };
}
