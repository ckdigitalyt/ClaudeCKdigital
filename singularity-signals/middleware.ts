import { next } from '@vercel/functions';
import { gate } from './src/server/gate';

/**
 * Vercel Routing Middleware (framework-agnostic). Runs before the CDN cache,
 * so cached HTML and API responses are never served without a valid session.
 */
export const config = {
  matcher: ['/((?!assets/|login|robots\\.txt|favicon\\.svg|theme-init\\.js).*)'],
  runtime: 'edge',
};

export default async function middleware(request: Request): Promise<Response> {
  const blocked = await gate(request, { ACCESS_CODE: process.env.ACCESS_CODE, SESSION_SECRET: process.env.SESSION_SECRET });
  return blocked ?? next();
}
