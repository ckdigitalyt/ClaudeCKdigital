/**
 * Passcode gate primitives. Web Crypto only, so the same code runs in
 * Vercel Routing Middleware (edge) and Node functions.
 */
export const COOKIE_NAME = 'ss_session';
export const SESSION_TTL_SEC = 30 * 24 * 60 * 60;

const enc = new TextEncoder();

function toHex(buf: ArrayBuffer): string {
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

async function hmacHex(key: string, message: string): Promise<string> {
  const k = await crypto.subtle.importKey('raw', enc.encode(key), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return toHex(await crypto.subtle.sign('HMAC', k, enc.encode(message)));
}

async function sha256(s: string): Promise<Uint8Array> {
  return new Uint8Array(await crypto.subtle.digest('SHA-256', enc.encode(s)));
}

/** Constant-time string comparison (hashes both sides so lengths never leak). */
export async function safeEqual(a: string, b: string): Promise<boolean> {
  const [x, y] = await Promise.all([sha256(a), sha256(b)]);
  let diff = 0;
  for (let i = 0; i < x.length; i++) diff |= x[i] ^ y[i];
  return diff === 0;
}

/**
 * The signing key mixes in the passcode, so changing ACCESS_CODE signs
 * everyone out automatically.
 */
function signingKey(secret: string, accessCode: string): string {
  return `${secret}\u0000${accessCode}`;
}

export async function signToken(secret: string, accessCode: string, nowSec: number, ttlSec = SESSION_TTL_SEC): Promise<string> {
  const exp = Math.floor(nowSec + ttlSec);
  const payload = `v1.${exp}`;
  return `${payload}.${await hmacHex(signingKey(secret, accessCode), payload)}`;
}

export async function verifyToken(token: string | null | undefined, secret: string, accessCode: string, nowSec: number): Promise<boolean> {
  if (!token || !secret || !accessCode) return false;
  const m = /^v1\.(\d{1,12})\.([0-9a-f]{64})$/.exec(token);
  if (!m) return false;
  const exp = Number(m[1]);
  const expected = await hmacHex(signingKey(secret, accessCode), `v1.${exp}`);
  const ok = await safeEqual(expected, m[2]);
  return ok && exp > nowSec;
}

export function parseCookies(header: string | null | undefined): Record<string, string> {
  const out: Record<string, string> = {};
  if (!header) return out;
  for (const part of header.split(';')) {
    const i = part.indexOf('=');
    if (i < 0) continue;
    const k = part.slice(0, i).trim();
    if (!k || k in out) continue;
    try {
      out[k] = decodeURIComponent(part.slice(i + 1).trim());
    } catch {
      out[k] = part.slice(i + 1).trim();
    }
  }
  return out;
}

export function sessionCookie(token: string, secure: boolean, maxAge = SESSION_TTL_SEC): string {
  return `${COOKIE_NAME}=${token}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${maxAge}${secure ? '; Secure' : ''}`;
}

export function clearCookie(secure: boolean): string {
  return `${COOKIE_NAME}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0${secure ? '; Secure' : ''}`;
}

export interface GateEnv {
  ACCESS_CODE?: string;
  SESSION_SECRET?: string;
}

/** True when the request carries a valid session cookie. */
export async function isAuthed(request: Request, env: GateEnv, nowSec = Date.now() / 1000): Promise<boolean> {
  const token = parseCookies(request.headers.get('cookie'))[COOKIE_NAME];
  return verifyToken(token, env.SESSION_SECRET ?? '', env.ACCESS_CODE ?? '', nowSec);
}

/** Best-effort in-memory rate limiter (per instance). */
export class RateLimiter {
  private hits = new Map<string, number[]>();
  constructor(private readonly max: number, private readonly windowMs: number) {}

  /** Records an attempt; returns seconds to wait if the key is over the limit, else 0. */
  hit(key: string, nowMs: number): number {
    const list = (this.hits.get(key) ?? []).filter((t) => nowMs - t < this.windowMs);
    if (list.length >= this.max) {
      this.hits.set(key, list);
      return Math.ceil((this.windowMs - (nowMs - list[0])) / 1000);
    }
    list.push(nowMs);
    this.hits.set(key, list);
    if (this.hits.size > 5000) this.hits.delete(this.hits.keys().next().value as string);
    return 0;
  }

  reset(key: string): void {
    this.hits.delete(key);
  }
}
