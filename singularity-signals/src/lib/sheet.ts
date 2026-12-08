import { parsePortfolio } from './parse';
import type { PortfolioPayload, TabInfo } from './types';

export const DEFAULT_SHEET_ID = '1oJhfz-nVa8WCJ6vOTH3buAm9_ZGioSi4hPQQjauYHEE';

export type FetchLike = (url: string, init?: RequestInit) => Promise<Response>;

export class SheetError extends Error {
  constructor(message: string, readonly code: 'NOT_PUBLIC' | 'UPSTREAM' | 'SCHEMA') {
    super(message);
  }
}

const BASE = 'https://docs.google.com/spreadsheets/d/';

/** Parse the htmlview page for the document title and the tab list. */
export function parseHtmlMeta(html: string): { title: string | null; tabs: { name: string; gid: string }[] } {
  const t = /<title>([^<]*)<\/title>/i.exec(html);
  let title = t ? decodeEntities(t[1]).replace(/\s*-\s*Google (Drive|Sheets)\s*$/i, '').trim() : null;
  if (title === '') title = null;
  const tabs: { name: string; gid: string }[] = [];
  const seen = new Set<string>();
  const re = /\{name:\s*"((?:[^"\\]|\\.)*)",\s*pageUrl:\s*"[^"]*?gid(?:=|\\u003d)(\d+)/g;
  for (let m = re.exec(html); m; m = re.exec(html)) {
    if (seen.has(m[2])) continue;
    seen.add(m[2]);
    tabs.push({ name: decodeEntities(m[1].replace(/\\(.)/g, '$1')), gid: m[2] });
  }
  return { title, tabs };
}

function decodeEntities(s: string): string {
  return s
    .replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&#(\d+);/g, (_, n: string) => String.fromCharCode(Number(n)));
}

/** Pick the live portfolio tab: an explicit gid, else a tab named "…Current…", else the first tab. */
export function pickTab(tabs: { name: string; gid: string }[], gid?: string): { name: string; gid: string } {
  if (gid) return tabs.find((t) => t.gid === gid) ?? { name: `gid ${gid}`, gid };
  return tabs.find((t) => /current/i.test(t.name)) ?? tabs[0] ?? { name: 'Sheet1', gid: '0' };
}

async function getText(fetchImpl: FetchLike, url: string, timeoutMs: number): Promise<{ text: string; type: string }> {
  const res = await fetchImpl(url, { redirect: 'follow', signal: AbortSignal.timeout(timeoutMs), headers: { 'user-agent': 'singularity-signals/1.0' } });
  if (res.status === 401 || res.status === 403) throw new SheetError('The sheet is not shared publicly.', 'NOT_PUBLIC');
  if (!res.ok) throw new SheetError(`Google returned HTTP ${res.status}.`, 'UPSTREAM');
  return { text: await res.text(), type: res.headers.get('content-type') ?? '' };
}

/** Fetch the live sheet anonymously and normalise it into the API payload. */
export async function fetchPortfolio(opts: { sheetId: string; gid?: string; fetchImpl?: FetchLike; now?: () => Date; timeoutMs?: number }): Promise<PortfolioPayload> {
  const fetchImpl = opts.fetchImpl ?? fetch;
  const timeout = opts.timeoutMs ?? 9000;
  const id = encodeURIComponent(opts.sheetId);
  const meta = await getText(fetchImpl, `${BASE}${id}/htmlview`, timeout);
  if (/accounts\.google\.com\/(ServiceLogin|v3\/signin)/.test(meta.text) && !/\{name:/.test(meta.text)) {
    throw new SheetError('The sheet is not shared publicly.', 'NOT_PUBLIC');
  }
  const { title, tabs } = parseHtmlMeta(meta.text);
  const tab = pickTab(tabs, opts.gid);

  let csv: string;
  try {
    const r = await getText(fetchImpl, `${BASE}${id}/export?format=csv&gid=${encodeURIComponent(tab.gid)}`, timeout);
    if (/text\/html/i.test(r.type)) throw new SheetError('CSV export returned HTML.', 'NOT_PUBLIC');
    csv = r.text;
  } catch (e) {
    // Fallback endpoint (drops some mixed-type cells, so it is second choice).
    const r = await getText(fetchImpl, `${BASE}${id}/gviz/tq?tqx=out:csv&gid=${encodeURIComponent(tab.gid)}`, timeout).catch(() => { throw e; });
    if (/text\/html/i.test(r.type)) throw e;
    csv = r.text;
  }

  const parsed = parsePortfolio(csv, tab.name);
  if (parsed.headerRow < 0) throw new SheetError(parsed.warnings.join(' '), 'SCHEMA');
  return {
    fetchedAt: (opts.now ?? (() => new Date()))().toISOString(),
    sheetTitle: title,
    sheetId: opts.sheetId,
    tabs: (tabs.length ? tabs : [tab]).map((t) => ({ ...t, used: t.gid === tab.gid }) satisfies TabInfo),
    columns: parsed.columns,
    rows: parsed.rows,
    warnings: parsed.warnings,
  };
}
