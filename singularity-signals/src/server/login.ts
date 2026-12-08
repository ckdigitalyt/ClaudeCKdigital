import { clearCookie, RateLimiter, safeEqual, sessionCookie, signToken, type GateEnv } from '../lib/auth';

const HEADERS = { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow' };

export interface LoginDeps {
  env: GateEnv;
  now?: () => number;
  limiter?: RateLimiter;
  /** Set false only for local http testing. */
  secureCookie?: boolean;
}

function clientKey(request: Request): string {
  const fwd = request.headers.get('x-forwarded-for') ?? request.headers.get('x-real-ip') ?? 'local';
  return fwd.split(',')[0].trim();
}

async function readCode(request: Request): Promise<string | null> {
  const type = request.headers.get('content-type') ?? '';
  try {
    if (type.includes('application/json')) {
      const body = (await request.json()) as { code?: unknown };
      return typeof body.code === 'string' ? body.code : null;
    }
    const form = new URLSearchParams(await request.text());
    return form.get('code');
  } catch {
    return null;
  }
}

export function createLoginHandler(deps: LoginDeps) {
  const now = deps.now ?? Date.now;
  const limiter = deps.limiter ?? new RateLimiter(8, 15 * 60_000);
  const secure = deps.secureCookie ?? true;

  return async function handler(request: Request): Promise<Response> {
    if (request.method !== 'POST') {
      return new Response(JSON.stringify({ error: 'Method not allowed' }), { status: 405, headers: { ...HEADERS, allow: 'POST' } });
    }
    const { ACCESS_CODE, SESSION_SECRET } = deps.env;
    if (!ACCESS_CODE || !SESSION_SECRET) {
      return new Response(JSON.stringify({ error: 'Server is not configured.' }), { status: 500, headers: HEADERS });
    }
    const key = clientKey(request);
    const wait = limiter.hit(key, now());
    if (wait > 0) {
      return new Response(JSON.stringify({ error: `Too many attempts. Try again in ${Math.ceil(wait / 60)} min.` }), {
        status: 429,
        headers: { ...HEADERS, 'retry-after': String(wait) },
      });
    }
    const code = (await readCode(request)) ?? '';
    if (!(await safeEqual(code.trim(), ACCESS_CODE))) {
      return new Response(JSON.stringify({ error: 'Incorrect passcode.' }), { status: 401, headers: HEADERS });
    }
    limiter.reset(key);
    const token = await signToken(SESSION_SECRET, ACCESS_CODE, now() / 1000);
    return new Response(JSON.stringify({ ok: true }), { status: 200, headers: { ...HEADERS, 'set-cookie': sessionCookie(token, secure) } });
  };
}

export function createLogoutHandler(deps: { secureCookie?: boolean } = {}) {
  return async function handler(request: Request): Promise<Response> {
    if (request.method !== 'POST') {
      return new Response(JSON.stringify({ error: 'Method not allowed' }), { status: 405, headers: { ...HEADERS, allow: 'POST' } });
    }
    return new Response(JSON.stringify({ ok: true }), { status: 200, headers: { ...HEADERS, 'set-cookie': clearCookie(deps.secureCookie ?? true) } });
  };
}
