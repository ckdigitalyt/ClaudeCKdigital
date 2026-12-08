import { useCallback, useEffect, useMemo, useState } from 'preact/hooks';
import { GROUPS, type GroupKey } from '../../config/rules';
import { countByGroup, EMPTY_FILTERS, relativeAge, sheetDate, type Filters } from '../lib/view';
import type { PortfolioPayload } from '../lib/types';
import { Board, SkeletonGrid } from './Board';
import { clearCache, useNow, usePortfolio, type LiveState } from './data';
import { Drawer } from './Drawer';
import { Method } from './Method';
import { hrefFor, navigate, useRoute, type Page } from './router';
import { Table } from './Table';
import { Footer, Icon, Logo } from './ui';

type Theme = 'auto' | 'light' | 'dark';

function useTheme(): [Theme, () => void] {
  const [theme, setTheme] = useState<Theme>(() => {
    try {
      const t = localStorage.getItem('ss:theme');
      return t === 'light' || t === 'dark' ? t : 'auto';
    } catch {
      return 'auto';
    }
  });
  useEffect(() => {
    const el = document.documentElement;
    if (theme === 'auto') el.removeAttribute('data-theme');
    else el.setAttribute('data-theme', theme);
    try {
      if (theme === 'auto') localStorage.removeItem('ss:theme');
      else localStorage.setItem('ss:theme', theme);
    } catch {
      /* ignore */
    }
  }, [theme]);
  const cycle = () => setTheme((t) => (t === 'auto' ? 'light' : t === 'light' ? 'dark' : 'auto'));
  return [theme, cycle];
}

function LiveIndicator({ data, state }: { data: PortfolioPayload | null; state: LiveState }) {
  const now = useNow(1000);
  const date = sheetDate(data?.sheetTitle ?? null);
  let text: string;
  if (!data) text = state === 'error' ? 'Offline' : 'Connecting…';
  else if (state === 'live') text = `Live · updated ${relativeAge(data.fetchedAt, now)}`;
  else if (state === 'loading') text = `Updating · data ${relativeAge(data.fetchedAt, now)}`;
  else text = `Stale · data ${relativeAge(data.fetchedAt, now)}`;
  return (
    <span class="live" data-state={state} data-testid="live">
      <span class="live-dot" aria-hidden="true" />
      <span>{text}</span>
      {date && <span class="live-sheet" title={data?.sheetTitle ?? ''}>Sheet {date}</span>}
    </span>
  );
}

const NAV: { page: Page; label: string }[] = [
  { page: 'board', label: 'Board' },
  { page: 'table', label: 'Table' },
  { page: 'method', label: 'Method' },
];

export function App() {
  const { data, state, error, refresh } = usePortfolio();
  const route = useRoute();
  const [theme, cycleTheme] = useTheme();
  const [filters, setFilters] = useState<Filters>(EMPTY_FILTERS);

  const rows = data?.rows ?? [];
  const counts = useMemo(() => countByGroup(rows), [rows]);
  const openRow = route.stock ? rows.find((r) => r.id === route.stock) ?? null : null;

  const open = useCallback((id: string) => navigate(route.page, id), [route.page]);
  const close = useCallback(() => navigate(route.page, null), [route.page]);

  useEffect(() => {
    const titles: Record<Page, string> = { board: 'Board', table: 'Table', method: 'Method' };
    document.title = `${openRow ? `${openRow.ticker ?? openRow.name} · ` : ''}${titles[route.page]} · Singularity Signals`;
  }, [route.page, openRow]);

  const onCount = (g: GroupKey) => {
    if (route.page === 'table') {
      setFilters({ ...filters, action: filters.action === g ? '' : g });
      return;
    }
    if (route.page !== 'board') navigate('board');
    requestAnimationFrame(() => {
      const el = document.getElementById(`g-${g}`);
      if (!el) return;
      const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      el.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
      el.querySelector<HTMLElement>('.card-link')?.focus({ preventScroll: true });
    });
  };

  const logout = async () => {
    clearCache();
    try {
      await fetch('/api/logout', { method: 'POST', credentials: 'same-origin' });
    } finally {
      location.replace('/login');
    }
  };

  const themeLabel = theme === 'auto' ? 'Theme: automatic' : theme === 'light' ? 'Theme: light' : 'Theme: dark';
  const fileStamp = (data?.fetchedAt ?? new Date().toISOString()).slice(0, 16).replace(/[:T]/g, '-');

  return (
    <>
      <a class="skip" href="#main">Skip to content</a>
      <header class="hdr">
        <div class="wrap">
          <div class="hdr-top">
            <a class="brand" href="/" onClick={(e) => { e.preventDefault(); navigate('board'); }}>
              <Logo />
              <span class="brand-name">Singularity Signals</span>
              <span class="brand-sub">AI Tech Stocks Portfolio</span>
            </a>
            <span class="hdr-spacer" />
            <LiveIndicator data={data} state={state} />
            <button class="icon-btn" onClick={cycleTheme} aria-label={`${themeLabel}. Change theme`} title={themeLabel} data-testid="theme">
              <Icon name={theme === 'auto' ? 'auto' : theme === 'light' ? 'sun' : 'moon'} />
            </button>
            <button class="icon-btn" onClick={logout} aria-label="Sign out" title="Sign out" data-testid="logout"><Icon name="logout" /></button>
          </div>
          <div class="hdr-nav">
            <nav class="tabs" aria-label="Pages">
              {NAV.map((n) => (
                <a key={n.page} class="tab" href={hrefFor(n.page)} aria-current={route.page === n.page ? 'page' : undefined}
                  onClick={(e) => { e.preventDefault(); navigate(n.page); }}>{n.label}</a>
              ))}
            </nav>
            <div class="counts" role="group" aria-label="Stocks per derived Action">
              {GROUPS.map((g) => (
                <button key={g.key} type="button" class="count" data-g={g.key} data-testid={`count-${g.key}`} disabled={!data}
                  aria-pressed={route.page === 'table' ? filters.action === g.key : undefined}
                  title={`${g.label}: ${counts[g.key]} stocks`} onClick={() => onCount(g.key)}>
                  <span class="dot" aria-hidden="true" />{g.label}<b>{data ? counts[g.key] : '–'}</b>
                </button>
              ))}
            </div>
          </div>
        </div>
      </header>

      <main id="main" tabIndex={-1}>
        <div class="wrap">
          {state === 'stale' && data && (
            <div class="banner" role="status" data-testid="stale-banner">
              <Icon name="warn" />
              <div>
                <strong>Showing the last good copy.</strong> {error ?? 'The spreadsheet could not be reached.'} Data is from{' '}
                {new Date(data.fetchedAt).toLocaleString()}. Retrying every minute.
              </div>
              <button class="btn" onClick={refresh}><Icon name="refresh" />Retry</button>
            </div>
          )}
          {state === 'error' && !data ? (
            <div class="empty" role="alert" data-testid="error">
              <h2>Couldn't load the portfolio</h2>
              <p>{error}</p>
              <button class="btn" onClick={refresh}><Icon name="refresh" />Try again</button>
            </div>
          ) : route.page === 'method' ? (
            <Method data={data} />
          ) : !data ? (
            <SkeletonGrid />
          ) : rows.length === 0 ? (
            <div class="empty" role="status"><h2>No stocks found in the sheet</h2><p>The sheet was read, but no stock rows were recognised. See Method → Sheet warnings.</p></div>
          ) : route.page === 'table' ? (
            <Table rows={rows} onOpen={open} filters={filters} setFilters={setFilters} fileStamp={fileStamp} />
          ) : (
            <Board rows={rows} onOpen={open} />
          )}
        </div>
      </main>
      <Footer />
      {openRow && data && <Drawer row={openRow} columns={data.columns} onClose={close} />}
    </>
  );
}
