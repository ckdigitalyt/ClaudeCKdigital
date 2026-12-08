import { useEffect, useRef } from 'preact/hooks';
import { BANDS } from '../../config/rules';
import { columnsLabel as L } from '../lib/labels';
import type { Cell, ColumnInfo, ColumnKey, PortfolioRow } from '../lib/types';
import { ActionBlock, Chips, Icon, Raw, SBar, StatusPill, displayTicker } from './ui';

export function Drawer({ row, columns, onClose }: { row: PortfolioRow; columns: ColumnInfo[]; onClose: () => void }) {
  const ref = useRef<HTMLDivElement>(null);
  const closeRef = useRef<HTMLButtonElement>(null);
  const opener = useRef<Element | null>(document.activeElement);

  useEffect(() => {
    closeRef.current?.focus();
    const prev = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        e.preventDefault();
        onClose();
      } else if (e.key === 'Tab' && ref.current) {
        const f = ref.current.querySelectorAll<HTMLElement>('button, a[href], [tabindex]:not([tabindex="-1"])');
        if (!f.length) return;
        const first = f[0];
        const last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    };
    document.addEventListener('keydown', onKey);
    const back = opener.current;
    return () => {
      document.removeEventListener('keydown', onKey);
      document.body.style.overflow = prev;
      if (back instanceof HTMLElement && document.contains(back)) back.focus();
    };
  }, [onClose]);

  const col = new Map(columns.map((c) => [c.key, c]));
  const src = (k: ColumnKey) => {
    const c = col.get(k);
    return c && c.letter ? `Col ${c.letter}${c.header ? ` · “${c.header.length > 42 ? `${c.header.slice(0, 40)}…` : c.header}”` : ''}` : 'Column not found';
  };
  const t = displayTicker(row);
  const band = BANDS.find((b) => b.key === row.action.band);

  const kv = (k: ColumnKey, cell: Cell<unknown>) => (
    <>
      <div class="k">{L[k as keyof typeof L]}<small>{src(k)}</small></div>
      <div class="v"><Raw cell={cell} label={L[k as keyof typeof L]} /></div>
    </>
  );

  return (
    <>
      <div class="scrim" onClick={onClose} aria-hidden="true" />
      <div class="drawer" role="dialog" aria-modal="true" aria-labelledby="d-title" ref={ref} data-testid="drawer" data-g={row.action.group}>
        <div class="drawer-head">
          <div style={{ flex: 1, minWidth: 0 }}>
            <h2 id="d-title">{t.primary}</h2>
            <div class="name">{[t.secondary, row.group, row.tag].filter(Boolean).join(' · ')}</div>
          </div>
          <div class="price" style={{ paddingTop: 2 }}><Raw cell={row.price} label="Last price" testid="price" /></div>
          <button class="icon-btn" ref={closeRef} onClick={onClose} aria-label="Close details"><Icon name="close" /></button>
        </div>
        <div class="drawer-body" tabIndex={0} aria-label="Stock details">
          <div class="meta-row"><StatusPill status={row.status} /><Chips row={row} /></div>
          <SBar cell={row.singularity} />
          <ActionBlock action={row.action} />
          <section>
            <h3 class="h3">How the Action was derived</h3>
            <div class="kv">
              <div class="k">Author's status (N)</div><div class="v">{row.status.raw || '—'}{row.status.rank ? ` · rank ${row.status.rank}` : ''}</div>
              <div class="k">Recognised as</div><div class="v">{row.status.label ?? (row.status.canonical === 'MISSING' ? 'Blank' : 'Unrecognised')}</div>
              <div class="k">Singularity band (F)</div><div class="v">{band ? `${band.label} · ${band.short}` : '—'}</div>
              <div class="k">Derived Action</div><div class="v">{row.action.label}</div>
            </div>
          </section>
          {row.warnings.length > 0 && (
            <section>
              <h3 class="h3">Data warnings</h3>
              <ul class="warn-list">{row.warnings.map((w) => <li key={w}>{w}</li>)}</ul>
            </section>
          )}
          <section>
            <h3 class="h3">Position</h3>
            <div class="kv">
              {kv('sharesHeldPct', row.sharesHeldPct)}
              {kv('hardCashPct', row.hardCashPct)}
              {kv('curValuePct', row.curValuePct)}
            </div>
          </section>
          <section>
            <h3 class="h3">Price & range</h3>
            <div class="kv">
              {kv('price', row.price)}
              {kv('buyRangeHigh', row.buyRangeHigh)}
              {kv('buyRangeLow', row.buyRangeLow)}
              {kv('fromTopOfRange', row.fromTopOfRange)}
              {kv('deviationFromHigh', row.deviationFromHigh)}
              {kv('bearExpectation', row.bearExpectation)}
              <div class="k">{L.whenToTrim}<small>{src('whenToTrim')}</small></div><div class="v">{row.whenToTrim || '—'}</div>
            </div>
          </section>
          <section>
            <h3 class="h3">Fundamentals</h3>
            <div class="kv">
              {kv('egf1', row.egf1)}
              {kv('egf2', row.egf2)}
              {kv('dir1', row.dir1)}
              {kv('dir2', row.dir2)}
              {kv('pe', row.pe)}
              {kv('peRange1', row.peRange1)}
              {kv('peRange2', row.peRange2)}
            </div>
          </section>
          <p style={{ margin: 0, color: 'var(--subtle)', fontSize: 12 }}>
            Sheet tab “{row.tab}”, row {row.rowNumber}. Ticker cell: {row.tickerRaw ? `“${row.tickerRaw}”` : 'blank'}.
          </p>
        </div>
      </div>
    </>
  );
}
