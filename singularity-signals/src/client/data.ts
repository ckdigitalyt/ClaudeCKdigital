import { useCallback, useEffect, useRef, useState } from 'preact/hooks';
import type { PortfolioPayload } from '../lib/types';

const CACHE_KEY = 'ss:payload:v1';
export const POLL_MS = 60_000;

export type LiveState = 'loading' | 'live' | 'stale' | 'error';

export interface PortfolioState {
  data: PortfolioPayload | null;
  state: LiveState;
  error: string | null;
  /** True while showing the localStorage copy before the first network response. */
  fromCache: boolean;
  refresh: () => void;
}

function readCache(): PortfolioPayload | null {
  try {
    const raw = localStorage.getItem(CACHE_KEY);
    if (!raw) return null;
    const p = JSON.parse(raw) as PortfolioPayload;
    return Array.isArray(p.rows) && typeof p.fetchedAt === 'string' ? p : null;
  } catch {
    return null;
  }
}

function writeCache(p: PortfolioPayload): void {
  try {
    localStorage.setItem(CACHE_KEY, JSON.stringify(p));
  } catch {
    /* storage full or disabled — fine */
  }
}

export function clearCache(): void {
  try {
    localStorage.removeItem(CACHE_KEY);
  } catch {
    /* ignore */
  }
}

/** Fetches /api/portfolio, polls every 60 s while visible, and keeps a last-good copy. */
export function usePortfolio(): PortfolioState {
  const [data, setData] = useState<PortfolioPayload | null>(() => readCache());
  const [state, setState] = useState<LiveState>('loading');
  const [error, setError] = useState<string | null>(null);
  const [fromCache, setFromCache] = useState<boolean>(() => readCache() !== null);
  const lastFetch = useRef(0);
  const busy = useRef(false);
  const hasData = useRef(data !== null);

  const load = useCallback(async () => {
    if (busy.current) return;
    busy.current = true;
    lastFetch.current = Date.now();
    try {
      const res = await fetch('/api/portfolio', { credentials: 'same-origin', cache: 'no-store', headers: { accept: 'application/json' } });
      if (res.status === 401) {
        clearCache();
        location.replace('/login');
        return;
      }
      const body = (await res.json().catch(() => null)) as (PortfolioPayload & { error?: string }) | null;
      if (!res.ok || !body || !Array.isArray(body.rows)) {
        throw new Error(body?.error ?? `Server returned HTTP ${res.status}`);
      }
      setData(body);
      hasData.current = true;
      setFromCache(false);
      if (body.stale) {
        setState('stale');
        setError(body.error ?? 'The spreadsheet could not be reached.');
      } else {
        setState('live');
        setError(null);
        writeCache(body);
      }
    } catch (e) {
      const msg = e instanceof Error ? e.message : 'Network error';
      setError(msg);
      setState(hasData.current ? 'stale' : 'error');
    } finally {
      busy.current = false;
    }
  }, []);

  useEffect(() => {
    void load();
    const id = window.setInterval(() => {
      if (document.visibilityState === 'visible') void load();
    }, POLL_MS);
    const onVis = () => {
      if (document.visibilityState === 'visible' && Date.now() - lastFetch.current > POLL_MS / 2) void load();
    };
    document.addEventListener('visibilitychange', onVis);
    return () => {
      window.clearInterval(id);
      document.removeEventListener('visibilitychange', onVis);
    };
  }, [load]);

  return { data, state, error, fromCache, refresh: () => void load() };
}

/** Re-renders the calling component every `ms`. */
export function useNow(ms = 1000): number {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const id = window.setInterval(() => setNow(Date.now()), ms);
    return () => window.clearInterval(id);
  }, [ms]);
  return now;
}
