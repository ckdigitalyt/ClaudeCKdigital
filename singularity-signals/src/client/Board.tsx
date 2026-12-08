import { GROUPS } from '../../config/rules';
import { boardSort } from '../lib/view';
import type { PortfolioRow } from '../lib/types';
import { ActionBlock, Chips, Raw, SBar, StatusPill, WarnIcon, displayTicker } from './ui';

export function Card({ row, onOpen }: { row: PortfolioRow; onOpen: (id: string) => void }) {
  const t = displayTicker(row);
  return (
    <article class="card" data-testid="card" data-id={row.id} data-g={row.action.group} aria-labelledby={`c-${cssId(row.id)}`}>
      <div class="card-top">
        <div class="card-id">
          <h3 class="ticker" style={{ margin: 0 }}>
            <button class="card-link" id={`c-${cssId(row.id)}`} onClick={() => onOpen(row.id)} aria-haspopup="dialog">
              {t.primary}
            </button>
            {row.warnings.length > 0 && <WarnIcon text={row.warnings.join(' · ')} />}
          </h3>
          <div class="name" title={[t.secondary, row.group].filter(Boolean).join(' · ')}>
            {t.secondary ? <>{t.secondary} <span class="card-sub">· {row.group}</span></> : row.group}
          </div>
        </div>
        <div>
          <div class="price"><Raw cell={row.price} label="Last price" testid="price" /></div>
        </div>
      </div>
      <div class="meta-row">
        <StatusPill status={row.status} />
        <Chips row={row} />
      </div>
      <SBar cell={row.singularity} />
      <div class="stats">
        <div class="stat" data-hl={row.chips.cashNegative ? 'true' : undefined}>
          <div class="stat-k" title="Shares held at current price, % of target (column D)">Held % target</div>
          <div class="stat-v"><Raw cell={row.sharesHeldPct} label="Shares held % of target" /></div>
        </div>
        <div class="stat">
          <div class="stat-k" title="% deviation from all-time high">Off ATH</div>
          <div class="stat-v"><Raw cell={row.deviationFromHigh} label="% deviation from ATH" /></div>
        </div>
      </div>
      <ActionBlock action={row.action} />
    </article>
  );
}

export function cssId(id: string): string {
  return id.replace(/[^a-zA-Z0-9_-]/g, '_');
}

export function SkeletonGrid() {
  return (
    <div aria-busy="true" aria-label="Loading portfolio">
      <div class="section-head"><span class="sk" style={{ width: 140, height: 20 }} /></div>
      <div class="grid">
        {Array.from({ length: 8 }, (_, i) => (
          <div class="card sk-card" key={i} aria-hidden="true">
            <div class="card-top"><span class="sk" style={{ width: 80, height: 20 }} /><span class="sk" style={{ width: 60, height: 20 }} /></div>
            <span class="sk" style={{ width: 140, height: 22, borderRadius: 999 }} />
            <span class="sk" style={{ width: '100%', height: 10 }} />
            <div class="stats"><span class="sk" style={{ height: 44 }} /><span class="sk" style={{ height: 44 }} /></div>
            <span class="sk" style={{ width: '100%', height: 52 }} />
          </div>
        ))}
      </div>
    </div>
  );
}

export function Board({ rows, onOpen }: { rows: PortfolioRow[]; onOpen: (id: string) => void }) {
  const sorted = boardSort(rows);
  return (
    <>
      <div class="page-head">
        <div>
          <h1 class="page-title">Board</h1>
          <p class="page-desc">Every stock from the sheet, grouped by its derived Action. Status and Singularity score are the author's; the Action is a mechanical derivation.</p>
        </div>
      </div>
      {GROUPS.map((g) => {
        const items = sorted.filter((r) => r.action.group === g.key);
        if (!items.length) return null;
        return (
          <section class="section" id={`g-${g.key}`} data-g={g.key} key={g.key} aria-labelledby={`h-${g.key}`}>
            <div class="section-head">
              <h2 class="section-title" id={`h-${g.key}`}><span class="dot" aria-hidden="true" />{g.label}</h2>
              <span class="section-count">{items.length}</span>
              <span class="section-blurb">{g.blurb}</span>
            </div>
            <div class="grid">
              {items.map((r) => <Card row={r} onOpen={onOpen} key={r.id} />)}
            </div>
          </section>
        );
      })}
    </>
  );
}
