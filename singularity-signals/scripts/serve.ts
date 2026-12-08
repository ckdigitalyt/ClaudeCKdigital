/**
 * Local production-like server: serves dist/, runs the same gate as the Vercel
 * middleware, and mounts the API handlers.
 *   DATA_SOURCE=fixture  → read tests/fixtures instead of Google (local tests only)
 *   PORT, ACCESS_CODE, SESSION_SECRET, CACHE_MS
 * Test hook (local only): POST /__test/upstream?fail=1|0 toggles a simulated upstream outage.
 */
import { createServer, type IncomingMessage, type ServerResponse } from 'node:http';
import { readFileSync, existsSync, statSync } from 'node:fs';
import { extname, join, normalize } from 'node:path';
import { gate } from '../src/server/gate';
import { createLoginHandler, createLogoutHandler } from '../src/server/login';
import { createPortfolioHandler } from '../src/server/portfolio';
import { RateLimiter } from '../src/lib/auth';

const root = join(__dirname, '..');
const dist = join(root, 'dist');
const port = Number(process.env.PORT ?? 4173);
const env = {
  ACCESS_CODE: process.env.ACCESS_CODE ?? 'local-test-code',
  SESSION_SECRET: process.env.SESSION_SECRET ?? 'local-secret-'.padEnd(64, 'x'),
  SHEET_ID: process.env.SHEET_ID,
  SHEET_GID: process.env.SHEET_GID,
};
const fixture = process.env.DATA_SOURCE === 'fixture';
let upstreamFails = false;

const realFetch: typeof fetch = (input, init) => fetch(input, init);
const fixtureFetch = async (url: string): Promise<Response> => {
  if (url.includes('htmlview')) return new Response(readFileSync(join(root, 'tests/fixtures/htmlview.html'), 'utf8'), { headers: { 'content-type': 'text/html' } });
  return new Response(readFileSync(join(root, 'tests/fixtures/sheet.csv'), 'utf8'), { headers: { 'content-type': 'text/csv' } });
};
const fetchImpl = async (url: string, init?: RequestInit): Promise<Response> => {
  if (upstreamFails) throw new Error('Simulated upstream outage');
  return fixture ? fixtureFetch(url) : realFetch(url, init);
};

const portfolio = createPortfolioHandler({ env, fetchImpl, cacheMs: Number(process.env.CACHE_MS ?? 60_000) });
const login = createLoginHandler({ env, limiter: new RateLimiter(Number(process.env.LOGIN_MAX ?? 50), 15 * 60_000) });
const logout = createLogoutHandler();

const vercel = JSON.parse(readFileSync(join(root, 'vercel.json'), 'utf8')) as { headers: { source: string; headers: { key: string; value: string }[] }[] };
function staticHeaders(pathname: string): Record<string, string> {
  const out: Record<string, string> = {};
  for (const rule of vercel.headers) {
    const re = new RegExp(`^${rule.source.replace(/\(\.\*\)/g, '(.*)')}$`);
    if (re.test(pathname)) for (const h of rule.headers) out[h.key.toLowerCase()] = h.value;
  }
  return out;
}

const TYPES: Record<string, string> = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.svg': 'image/svg+xml', '.txt': 'text/plain; charset=utf-8', '.json': 'application/json', '.png': 'image/png',
};

function toRequest(req: IncomingMessage, body: Buffer): Request {
  const headers = new Headers();
  for (const [k, v] of Object.entries(req.headers)) if (typeof v === 'string') headers.set(k, v);
  return new Request(`http://localhost:${port}${req.url}`, { method: req.method, headers, body: ['GET', 'HEAD'].includes(req.method ?? 'GET') ? undefined : new Uint8Array(body) });
}

async function send(res: ServerResponse, r: Response, extra: Record<string, string> = {}): Promise<void> {
  const h: Record<string, string | string[]> = { ...extra };
  r.headers.forEach((v, k) => { h[k] = v; });
  const cookies = r.headers.getSetCookie();
  if (cookies.length) h['set-cookie'] = cookies;
  res.writeHead(r.status, h);
  res.end(Buffer.from(await r.arrayBuffer()));
}

function resolveFile(pathname: string): string | null {
  if (pathname === '/login') return join(dist, 'login.html');
  const p = normalize(join(dist, decodeURIComponent(pathname)));
  if (!p.startsWith(dist)) return null;
  if (existsSync(p) && statSync(p).isFile()) return p;
  if (pathname.startsWith('/assets/') || pathname.startsWith('/api/')) return null;
  return join(dist, 'index.html');
}

createServer(async (req, res) => {
  try {
    const chunks: Buffer[] = [];
    for await (const c of req) chunks.push(c as Buffer);
    const request = toRequest(req, Buffer.concat(chunks));
    const url = new URL(request.url);

    if (url.pathname === '/__test/upstream') {
      upstreamFails = url.searchParams.get('fail') === '1';
      res.writeHead(200, { 'content-type': 'application/json' });
      res.end(JSON.stringify({ upstreamFails }));
      return;
    }
    const sh = staticHeaders(url.pathname);
    const blocked = await gate(request, env);
    if (blocked) return void (await send(res, blocked, sh));
    if (url.pathname === '/api/portfolio') return void (await send(res, await portfolio(request), sh));
    if (url.pathname === '/api/login') return void (await send(res, await login(request), sh));
    if (url.pathname === '/api/logout') return void (await send(res, await logout(request), sh));

    const file = resolveFile(url.pathname);
    if (!file || !existsSync(file)) {
      res.writeHead(404, { ...sh, 'content-type': 'text/plain' });
      res.end('Not found');
      return;
    }
    res.writeHead(200, { ...sh, 'content-type': TYPES[extname(file)] ?? 'application/octet-stream' });
    res.end(readFileSync(file));
  } catch (e) {
    res.writeHead(500, { 'content-type': 'text/plain' });
    res.end(String(e));
  }
}).listen(port, () => {
  console.log(`Singularity Signals on http://localhost:${port} (${fixture ? 'fixture' : 'live'} data)`);
});
