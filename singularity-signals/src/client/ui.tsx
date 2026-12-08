import type { ComponentChildren } from 'preact';
import { STATUSES } from '../../config/rules';
import type { Cell, DerivedAction, PortfolioRow, StatusCell } from '../lib/types';

const PATHS: Record<string, string> = {
  warn: 'M12 9v4m0 4h.01M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z',
  sun: 'M12 4V2m0 20v-2m8-8h2M2 12h2m13.66-5.66 1.41-1.41M4.93 19.07l1.41-1.41m0-11.32L4.93 4.93m14.14 14.14-1.41-1.41M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z',
  moon: 'M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z',
  auto: 'M12 3a9 9 0 1 0 0 18V3Zm0 0a9 9 0 0 1 0 18',
  logout: 'M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4M10 17l5-5-5-5M15 12H3',
  download: 'M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3',
  close: 'M18 6 6 18M6 6l12 12',
  refresh: 'M21 12a9 9 0 1 1-2.64-6.36L21 8M21 3v5h-5',
};

export function Icon({ name, label }: { name: keyof typeof PATHS | string; label?: string }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden={label ? undefined : 'true'} role={label ? 'img' : undefined} aria-label={label}>
      <path d={PATHS[name]} />
    </svg>
  );
}

export function Logo() {
  return (
    <svg class="brand-mark" viewBox="0 0 32 32" aria-hidden="true">
      <rect width="32" height="32" rx="8" style={{ fill: 'var(--brand)' }} />
      <path d="M6 20.5c3-1 4.5-9 8-9s3.5 6 6.5 6S24 10 26 9" fill="none" stroke="#34d399" stroke-width="2.6" stroke-linecap="round" />
      <circle cx="26" cy="9" r="2.4" fill="#34d399" />
    </svg>
  );
}

export function WarnIcon({ text }: { text: string }) {
  return (
    <span class="warn-ico" title={text} role="img" aria-label={`Warning: ${text}`}>
      <Icon name="warn" />
    </span>
  );
}

function issueMessage(label: string, cell: Cell<unknown>): string {
  switch (cell.issue) {
    case 'blank': return `${label}: blank in the sheet`;
    case 'out-of-range': return `${label}: "${cell.raw}" is outside −100…+100`;
    case 'missing-column': return `${label}: column not found in the sheet`;
    default: return `${label}: "${cell.raw}" could not be parsed`;
  }
}

/** Shows a sheet cell's raw text, or "—" with a warning icon. Never a substitute value. */
export function Raw({ cell, label, testid }: { cell: Cell<unknown>; label: string; testid?: string }) {
  if (cell.value === null) {
    return (
      <span class="raw-missing" data-testid={testid} data-missing="true">
        <span class="dash" aria-hidden="true">—</span>
        <span class="sr-only">not available</span>
        <WarnIcon text={issueMessage(label, cell)} />
      </span>
    );
  }
  return <span data-testid={testid}>{cell.raw}</span>;
}

const TONE = new Map(STATUSES.map((s) => [s.key, s.tone]));

export function StatusPill({ status }: { status: StatusCell }) {
  if (status.canonical === 'MISSING') {
    return (
      <span class="pill" data-tone="unknown" data-testid="status" data-raw="">
        <span aria-hidden="true">—</span>
        <span class="sr-only">Status blank</span>
        <WarnIcon text="Status cell is blank in the sheet" />
      </span>
    );
  }
  const tone = status.canonical === 'UNRECOGNISED' ? 'unknown' : TONE.get(status.canonical) ?? 'hold';
  return (
    <span class="pill" data-tone={tone} title={`Author's status (sheet column N): ${status.raw}`}>
      <span data-testid="status">{status.raw}</span>
      {status.canonical === 'UNRECOGNISED' ? <WarnIcon text={`"${status.raw}" is not a recognised status — nothing inferred`} /> : null}
    </span>
  );
}

/** Diverging −100…+100 bar with the number printed, so colour is never the only cue. */
export function SBar({ cell, compact = false }: { cell: Cell<number>; compact?: boolean }) {
  const v = cell.value;
  const width = v === null ? 0 : Math.min(50, (Math.abs(v) / 100) * 50);
  const desc = v === null ? 'Singularity impact not available' : `Singularity impact ${cell.raw} on a scale from −100% to +100%`;
  if (compact) {
    return (
      <span class="t-f">
        <span class="mini" aria-hidden="true">
          {v !== null && <span class={`sbar-fill ${v >= 0 ? 'pos' : 'neg'}`} style={{ width: `${width}%` }} />}
        </span>
        <Raw cell={cell} label="Singularity impact" testid="f" />
      </span>
    );
  }
  return (
    <div class="sbar" role="group" aria-label={desc}>
      <span class="sbar-label">Singularity</span>
      <span class="sbar-track" aria-hidden="true">
        {v !== null && <span class={`sbar-fill ${v >= 0 ? 'pos' : 'neg'}`} style={{ width: `${width}%` }} />}
      </span>
      <span class="sbar-val">
        <Raw cell={cell} label="Singularity impact" testid="f" />
      </span>
    </div>
  );
}

export function ActionBlock({ action }: { action: DerivedAction }) {
  return (
    <div class="action" data-g={action.group}>
      <div class="action-top">
        <span class="action-label" data-testid="action">{action.label}</span>
        <span class="derived" title="Mechanically derived from status + Singularity. See Method.">derived</span>
      </div>
      <div class="action-why">{action.rationale}</div>
    </div>
  );
}

export function Chips({ row }: { row: PortfolioRow }) {
  const out: ComponentChildren[] = [];
  if (row.chips.overTarget) out.push(<span class="chip" key="o">Over target</span>);
  if (row.chips.cashNegative) out.push(<span class="chip chip-warn" key="c" title="Hard cash % of target (C) is negative — check shares held (D)">Cash &lt; 0</span>);
  if (row.chips.deepDeviation) out.push(<span class="chip" key="d">Deep deviation</span>);
  return out.length ? <>{out}</> : null;
}

export function displayTicker(row: PortfolioRow): { primary: string; secondary: string | null } {
  if (row.ticker && row.ticker.toLowerCase() !== row.name.toLowerCase()) return { primary: row.ticker, secondary: row.name };
  return { primary: row.ticker ?? row.name, secondary: null };
}

export function Footer() {
  return (
    <footer class="ftr">
      <div class="wrap">
        <p>
          Not investment advice. Data mirrored live from the author's spreadsheet; statuses are the author's. 'Action' is a mechanical derivation – see{' '}
          <a href="/method">Method</a>. Source:{' '}
          <a href="https://www.patreon.com/Nadeem_Walayat" rel="noopener noreferrer" target="_blank">patreon.com/Nadeem_Walayat</a>
        </p>
      </div>
    </footer>
  );
}
