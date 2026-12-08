import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { COOKIE_NAME, RateLimiter, signToken } from '../../src/lib/auth';
import { gate, isPublicPath } from '../../src/server/gate';
import { createLoginHandler, createLogoutHandler } from '../../src/server/login';
import { CACHE_HEADER, createPortfolioHandler } from '../../src/server/portfolio';
import type { PortfolioPayload } from '../../src/lib/types';

const csv = readFileSync(join(__dirname, '../fixtures/sheet.csv'), 'utf8');
const html = readFileSync(join(__dirname, '../fixtures/htmlview.html'), 'utf8');
const env = { ACCESS_CODE: 'letmein', SESSION_SECRET: 's'.repeat(64), SHEET_ID: 'FIXTURE' };

async function authedReq(url = 'https://x/api/portfolio', init: RequestInit = {}) {
  const t = await signToken(env.SESSION_SECRET, env.ACCESS_CODE, Date.now() / 1000);
  return new Request(url, { ...init, headers: { cookie: `${COOKIE_NAME}=${t}` } });
}

function sheetFetch(state: { fail: boolean; calls: number }) {
  return async (url: string) => {
    state.calls++;
    if (state.fail) throw new Error('network down');
    if (url.includes('htmlview')) return new Response(html, { headers: { 'content-type': 'text/html' } });
    return new Response(csv, { headers: { 'content-type': 'text/csv' } });
  };
}

describe('/api/portfolio', () => {
  it('401 without a session', async () => {
    const h = createPortfolioHandler({ env, fetchImpl: sheetFetch({ fail: false, calls: 0 }) });
    const res = await h(new Request('https://x/api/portfolio'));
    expect(res.status).toBe(401);
    expect(res.headers.get('cache-control')).toBe('no-store');
  });

  it('500 when not configured; 405 for POST', async () => {
    const h = createPortfolioHandler({ env: {} });
    expect((await h(await authedReq())).status).toBe(500);
    const h2 = createPortfolioHandler({ env });
    expect((await h2(new Request('https://x/api/portfolio', { method: 'POST' }))).status).toBe(405);
  });

  it('returns live data with cache headers, caches 60 s, then serves stale on failure', async () => {
    const state = { fail: false, calls: 0 };
    let t = Date.parse('2026-12-08T12:00:00Z');
    const h = createPortfolioHandler({ env, fetchImpl: sheetFetch(state), now: () => t });
    const res = await h(await authedReq());
    expect(res.status).toBe(200);
    expect(res.headers.get('cache-control')).toBe(CACHE_HEADER);
    expect(res.headers.get('x-robots-tag')).toBe('noindex, nofollow');
    const body = (await res.json()) as PortfolioPayload;
    expect(body.rows).toHaveLength(31);
    expect(body.stale).toBeUndefined();
    expect(Object.keys(body)).toEqual(expect.arrayContaining(['fetchedAt', 'sheetTitle', 'tabs', 'rows', 'warnings']));

    t += 30_000;
    await h(await authedReq());
    expect(state.calls).toBe(2); // cached: no new upstream calls

    t += 60_000;
    state.fail = true;
    const stale = await h(await authedReq());
    expect(stale.status).toBe(200);
    expect(stale.headers.get('cache-control')).toBe('no-store');
    const sb = (await stale.json()) as PortfolioPayload;
    expect(sb.stale).toBe(true);
    expect(sb.staleAgeSec).toBe(90);
    expect(sb.rows).toHaveLength(31);
  });

  it('502 with no last-good copy; 503 for a private sheet', async () => {
    const h = createPortfolioHandler({ env, fetchImpl: sheetFetch({ fail: true, calls: 0 }) });
    const res = await h(await authedReq());
    expect(res.status).toBe(502);
    const h2 = createPortfolioHandler({ env, fetchImpl: async () => new Response('', { status: 403 }) });
    const r2 = await h2(await authedReq());
    expect(r2.status).toBe(503);
    expect(((await r2.json()) as { code: string }).code).toBe('NOT_PUBLIC');
  });
});

describe('/api/login and /api/logout', () => {
  const post = (body: string, type = 'application/json', ip = '1.1.1.1') =>
    new Request('https://x/api/login', { method: 'POST', body, headers: { 'content-type': type, 'x-forwarded-for': ip } });

  it('accepts the right code (JSON or form) and sets a secure cookie', async () => {
    const h = createLoginHandler({ env });
    const res = await h(post(JSON.stringify({ code: 'letmein' })));
    expect(res.status).toBe(200);
    const c = res.headers.get('set-cookie')!;
    expect(c).toMatch(/ss_session=v1\./);
    expect(c).toMatch(/HttpOnly/);
    expect(c).toMatch(/Secure/);
    expect(c).toMatch(/SameSite=Lax/);
    expect((await h(post('code=letmein', 'application/x-www-form-urlencoded'))).status).toBe(200);
  });

  it('rejects a wrong code, malformed bodies, and GET', async () => {
    const h = createLoginHandler({ env });
    expect((await h(post(JSON.stringify({ code: 'nope' })))).status).toBe(401);
    expect((await h(post('{bad json'))).status).toBe(401);
    expect((await h(post(JSON.stringify({ code: 5 })))).status).toBe(401);
    expect((await h(new Request('https://x/api/login'))).status).toBe(405);
    expect((await createLoginHandler({ env: {} })(post('{}'))).status).toBe(500);
  });

  it('rate-limits repeated attempts per IP', async () => {
    const h = createLoginHandler({ env, limiter: new RateLimiter(2, 60_000) });
    await h(post('{"code":"a"}', 'application/json', '9.9.9.9'));
    await h(post('{"code":"b"}', 'application/json', '9.9.9.9'));
    const res = await h(post('{"code":"letmein"}', 'application/json', '9.9.9.9'));
    expect(res.status).toBe(429);
    expect(res.headers.get('retry-after')).toBeTruthy();
  });

  it('logout clears the cookie', async () => {
    const res = await createLogoutHandler({ secureCookie: false })(new Request('https://x/api/logout', { method: 'POST' }));
    expect(res.headers.get('set-cookie')).toMatch(/Max-Age=0/);
    expect((await createLogoutHandler()(new Request('https://x/api/logout'))).status).toBe(405);
  });
});

describe('gate (middleware)', () => {
  it('public paths pass', () => {
    for (const p of ['/login', '/api/login', '/robots.txt', '/assets/x.js', '/favicon.svg']) expect(isPublicPath(p)).toBe(true);
    expect(isPublicPath('/')).toBe(false);
  });
  it('redirects pages to /login and 401s APIs without a session', async () => {
    const page = await gate(new Request('https://x/table'), env);
    expect(page?.status).toBe(302);
    expect(page?.headers.get('location')).toBe('/login');
    const api = await gate(new Request('https://x/api/portfolio'), env);
    expect(api?.status).toBe(401);
    expect(await gate(new Request('https://x/login'), env)).toBeNull();
  });
  it('lets an authed request through', async () => {
    expect(await gate(await authedReq('https://x/'), env)).toBeNull();
  });
});
