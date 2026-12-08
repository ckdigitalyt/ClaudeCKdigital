import { useMemo, useState } from 'preact/hooks';
import { GROUPS, STATUSES, type GroupKey } from '../../config/rules';
import { filterRows, sortRows, statusFilterKey, toCsv, type Filters, type Sort, type SortKey } from '../lib/view';
import type { PortfolioRow } from '../lib/types';
import { Icon, Raw, SBar, StatusPill, WarnIcon, displayTicker } from './ui';

const COLS: { key: SortKey | null; label: string; title?: string; right?: boolean }[] = [
  { key: 'ticker', label: 'Stock' },
  { key: 'action', label: 'Action (derived)' },
  { key: 'status', label: 'Status (author)' },
  { key: 'singularity', label: 'Singularity', right: true },
  { key: 'price', label: 'Last price', right: true },
  { key: 'sharesHeld', label: 'Held % tgt', title: 'Shares held at current price, % of target (D)', right: true },
  { key: 'hardCash', label: 'Cash % tgt', title: 'Hard cash % of target (C)', right: true },
  { key: 'deviation', label: 'Off ATH', title: '% deviation from all-time high', right: true },
  { key: null, label: 'Buying range' },
  { key: 'group', label: 'Group' },
];

function num(v: string): number | null {
  if (v.trim() === '') return null;
  const n = Number(v);
  return Number.isFinite(n) ? n : null;
}

export function Table(props: {
  rows: PortfolioRow[];
  onOpen: (id: string) => void;
  filters: Filters;
  setFilters: (f: Filters) => void;
  fileStamp: string;
}) {
  const { rows, onOpen, filters, setFilters } = props;
  const [sort, setSort] = useState<Sort>({ key: 'action', dir: 'asc' });
  const [fMin, setFMin] = useState(filters.fMin?.toString() ?? '');
  const [fMax, setFMax] = useState(filters.fMax?.toString() ?? '');

  const groups = useMemo(() => [...new Set(rows.map((r) => r.group))], [rows]);
  const unknownStatuses = useMemo(
    () => [...new Set(rows.filter((r) => r.status.canonical === 'UNRECOGNISED').map((r) => r.status.raw))],
    [rows],
  );
  const view = useMemo(() => sortRows(filterRows(rows, filters), sort), [rows, filters, sort]);

  const toggleSort = (key: SortKey) =>
    setSort((s) => (s.key === key ? { key, dir: s.dir === 'asc' ? 'desc' : 'asc' } : { key, dir: key === 'singularity' ? 'desc' : 'asc' }));

  const exportCsv = () => {
    const blob = new Blob([toCsv(view)], { type: 'text/csv;charset=utf-8' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `singularity-signals-${props.fileStamp}.csv`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };

  const active = filters.q || filters.action || filters.status || filters.group || filters.fMin !== null || filters.fMax !== null;

  return (
    <>
      <div class="page-head">
        <div>
          <h1 class="page-title">Table</h1>
          <p class="page-desc">Sort any column, filter, and export exactly what you see.</p>
        </div>
      </div>
      <form class="filters" role="search" aria-label="Filter stocks" onSubmit={(e) => e.preventDefault()}>
        <div class="field f-search">
          <label for="f-q">Search</label>
          <input id="f-q" class="input" type="search" placeholder="Ticker, name or group" value={filters.q} onInput={(e) => setFilters({ ...filters, q: (e.target as HTMLInputElement).value })} />
        </div>
        <div class="field">
          <label for="f-action">Action</label>
          <select id="f-action" class="select" value={filters.action} onChange={(e) => setFilters({ ...filters, action: (e.target as HTMLSelectElement).value as GroupKey | '' })}>
            <option value="">All actions</option>
            {GROUPS.map((g) => <option value={g.key} key={g.key}>{g.label}</option>)}
          </select>
        </div>
        <div class="field">
          <label for="f-status">Status</label>
          <select id="f-status" class="select" value={filters.status} onChange={(e) => setFilters({ ...filters, status: (e.target as HTMLSelectElement).value })}>
            <option value="">All statuses</option>
            {STATUSES.map((s) => <option value={s.key} key={s.key}>{s.rank}. {s.label}</option>)}
            {unknownStatuses.map((s) => <option value={`raw:${s}`} key={s}>Unrecognised: {s}</option>)}
            <option value="MISSING">Blank status</option>
          </select>
        </div>
        <div class="field">
          <label for="f-group">Group</label>
          <select id="f-group" class="select" value={filters.group} onChange={(e) => setFilters({ ...filters, group: (e.target as HTMLSelectElement).value })}>
            <option value="">All groups</option>
            {groups.map((g) => <option value={g} key={g}>{g}</option>)}
          </select>
        </div>
        <fieldset class="field" style={{ border: 0, margin: 0, padding: 0 }}>
          <legend class="lbl">Singularity range (%)</legend>
          <div class="f-range">
            <input class="input num" aria-label="Minimum Singularity" type="number" inputMode="numeric" min={-100} max={100} placeholder="−100" value={fMin}
              onInput={(e) => { const v = (e.target as HTMLInputElement).value; setFMin(v); setFilters({ ...filters, fMin: num(v) }); }} />
            <input class="input num" aria-label="Maximum Singularity" type="number" inputMode="numeric" min={-100} max={100} placeholder="100" value={fMax}
              onInput={(e) => { const v = (e.target as HTMLInputElement).value; setFMax(v); setFilters({ ...filters, fMax: num(v) }); }} />
          </div>
        </fieldset>
        <div class="filters-actions">
          <span class="result-count" aria-live="polite" data-testid="result-count">{view.length} of {rows.length} stocks</span>
          <span style={{ display: 'flex', gap: 8 }}>
            {active ? (
              <button type="button" class="btn" onClick={() => { setFMin(''); setFMax(''); setFilters({ q: '', action: '', status: '', group: '', fMin: null, fMax: null }); }}>Clear</button>
            ) : null}
            <button type="button" class="btn" onClick={exportCsv} data-testid="export"><Icon name="download" />Export CSV</button>
          </span>
        </div>
      </form>

      {view.length === 0 ? (
        <div class="empty" role="status">
          <h2>No stocks match these filters</h2>
          <p>Try clearing a filter or widening the Singularity range.</p>
        </div>
      ) : (
        <div class="table-wrap" tabIndex={0} aria-label="Stocks table, scrollable">
          <table class="data">
            <caption class="sr-only">Stocks, sorted by {COLS.find((c) => c.key === sort.key)?.label} {sort.dir === 'asc' ? 'ascending' : 'descending'}</caption>
            <thead>
              <tr>
                {COLS.map((c, i) => (
                  <th scope="col" key={c.label} class={`${c.right ? 'r' : ''} ${i === 0 ? 'sticky-col' : ''}`} title={c.title}
                    aria-sort={c.key && sort.key === c.key ? (sort.dir === 'asc' ? 'ascending' : 'descending') : undefined}>
                    {c.key ? (
                      <button type="button" class="sort-btn" onClick={() => toggleSort(c.key!)} data-testid={`sort-${c.key}`}>
                        {c.label}
                        <span class="sort-ind" aria-hidden="true">{sort.key === c.key ? (sort.dir === 'asc' ? '▲' : '▼') : '↕'}</span>
                      </button>
                    ) : c.label}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {view.map((r) => {
                const t = displayTicker(r);
                return (
                  <tr key={r.id} data-testid="row" data-id={r.id} data-status={statusFilterKey(r)} onClick={() => onOpen(r.id)}>
                    <td class="sticky-col">
                      <button type="button" class="sort-btn t-ticker" onClick={(e) => { e.stopPropagation(); onOpen(r.id); }} aria-haspopup="dialog">{t.primary}</button>
                      {r.warnings.length > 0 && <> <WarnIcon text={r.warnings.join(' · ')} /></>}
                      {t.secondary && <div class="t-name">{t.secondary}</div>}
                    </td>
                    <td><span class="t-action" data-g={r.action.group} data-testid="action">{r.action.label}</span></td>
                    <td><StatusPill status={r.status} /></td>
                    <td class="r"><SBar cell={r.singularity} compact /></td>
                    <td class="r num"><Raw cell={r.price} label="Last price" testid="price" /></td>
                    <td class="r num" style={r.chips.cashNegative ? { background: 'var(--warn-bg)' } : undefined}>
                      <Raw cell={r.sharesHeldPct} label="Shares held % of target" />{r.chips.overTarget && <span class="sr-only"> (over target)</span>}
                    </td>
                    <td class="r num"><Raw cell={r.hardCashPct} label="Hard cash % of target" /></td>
                    <td class="r num"><Raw cell={r.deviationFromHigh} label="% deviation from ATH" /></td>
                    <td class="num">
                      {r.buyRangeHigh.value === null && r.buyRangeLow.value === null ? <Raw cell={r.buyRangeHigh} label="Buying range" /> : (
                        <><Raw cell={r.buyRangeHigh} label="Buying range from" /> – <Raw cell={r.buyRangeLow} label="Buying range to" /></>
                      )}
                    </td>
                    <td><span style={{ color: 'var(--muted)', fontSize: 13 }}>{r.group}</span></td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </>
  );
}
