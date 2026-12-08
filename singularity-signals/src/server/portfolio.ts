import { isAuthed, type GateEnv } from '../lib/auth';
import { DEFAULT_SHEET_ID, fetchPortfolio, SheetError, type FetchLike } from '../lib/sheet';
import type { PortfolioPayload } from '../lib/types';

export interface PortfolioDeps {
  env: GateEnv & { SHEET_ID?: string; SHEET_GID?: string };
  fetchImpl?: FetchLike;
  now?: () => number;
  /** In-process cache lifetime; mirrors the CDN s-maxage. */
  cacheMs?: number;
}

const JSON_HEADERS = { 'content-type': 'application/json; charset=utf-8', 'x-robots-tag': 'noindex, nofollow' };

export const CACHE_HEADER = 'public, s-maxage=60, stale-while-revalidate=300';

/** Creates the /api/portfolio handler with a module-level last-good copy. */
export function createPortfolioHandler(deps: PortfolioDeps) {
  const now = deps.now ?? Date.now;
  const cacheMs = deps.cacheMs ?? 60_000;
  let lastGood: { payload: PortfolioPayload; at: number } | null = null;
  let inflight: Promise<PortfolioPayload> | null = null;

  async function load(): Promise<PortfolioPayload> {
    inflight ??= fetchPortfolio({
      sheetId: deps.env.SHEET_ID || DEFAULT_SHEET_ID,
      gid: deps.env.SHEET_GID || undefined,
      fetchImpl: deps.fetchImpl,
      now: () => new Date(now()),
    }).finally(() => {
      inflight = null;
    });
    return inflight;
  }

  return async function handler(request: Request): Promise<Response> {
    if (request.method !== 'GET' && request.method !== 'HEAD') {
      return new Response(JSON.stringify({ error: 'Method not allowed' }), { status: 405, headers: { ...JSON_HEADERS, allow: 'GET' } });
    }
    if (!deps.env.ACCESS_CODE || !deps.env.SESSION_SECRET) {
      return new Response(JSON.stringify({ error: 'Server is missing ACCESS_CODE or SESSION_SECRET.' }), { status: 500, headers: { ...JSON_HEADERS, 'cache-control': 'no-store' } });
    }
    if (!(await isAuthed(request, deps.env, now() / 1000))) {
      return new Response(JSON.stringify({ error: 'Unauthorised' }), { status: 401, headers: { ...JSON_HEADERS, 'cache-control': 'no-store' } });
    }

    if (lastGood && now() - lastGood.at < cacheMs) {
      return json(lastGood.payload, CACHE_HEADER);
    }
    try {
      const payload = await load();
      lastGood = { payload, at: now() };
      return json(payload, CACHE_HEADER);
    } catch (err) {
      const message = err instanceof SheetError ? err.message : 'Could not reach Google Sheets.';
      if (lastGood) {
        const staleAgeSec = Math.round((now() - new Date(lastGood.payload.fetchedAt).getTime()) / 1000);
        return json({ ...lastGood.payload, stale: true, staleAgeSec, error: message }, 'no-store');
      }
      const status = err instanceof SheetError && err.code === 'NOT_PUBLIC' ? 503 : 502;
      return new Response(JSON.stringify({ error: message, code: err instanceof SheetError ? err.code : 'UPSTREAM' }), {
        status,
        headers: { ...JSON_HEADERS, 'cache-control': 'no-store' },
      });
    }
  };
}

function json(body: unknown, cache: string): Response {
  return new Response(JSON.stringify(body), { status: 200, headers: { ...JSON_HEADERS, 'cache-control': cache, vary: 'Cookie' } });
}
