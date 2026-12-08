import { isAuthed, type GateEnv } from '../lib/auth';

/** Paths reachable without a session. Everything else needs the cookie. */
export function isPublicPath(pathname: string): boolean {
  return (
    pathname === '/login' ||
    pathname === '/login.html' ||
    pathname === '/api/login' ||
    pathname === '/api/logout' ||
    pathname === '/robots.txt' ||
    pathname === '/favicon.svg' ||
    pathname === '/theme-init.js' ||
    pathname.startsWith('/assets/')
  );
}

/**
 * Shared gate logic for Vercel Routing Middleware and the local server.
 * Returns a Response to short-circuit, or null to continue.
 */
export async function gate(request: Request, env: GateEnv): Promise<Response | null> {
  const url = new URL(request.url);
  if (isPublicPath(url.pathname)) return null;
  if (await isAuthed(request, env)) return null;
  const headers = { 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow' };
  if (url.pathname.startsWith('/api/')) {
    return new Response(JSON.stringify({ error: 'Unauthorised' }), { status: 401, headers: { ...headers, 'content-type': 'application/json' } });
  }
  return new Response(null, { status: 302, headers: { ...headers, location: '/login' } });
}
