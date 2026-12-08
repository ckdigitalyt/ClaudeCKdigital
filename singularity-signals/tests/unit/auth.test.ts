import { describe, expect, it } from 'vitest';
import { clearCookie, COOKIE_NAME, isAuthed, parseCookies, RateLimiter, safeEqual, sessionCookie, signToken, verifyToken } from '../../src/lib/auth';

const S = 'a'.repeat(64);
const CODE = 'open-sesame';
const NOW = 1_800_000_000;

describe('session tokens', () => {
  it('sign → verify round-trip', async () => {
    const t = await signToken(S, CODE, NOW);
    expect(t).toMatch(/^v1\.\d+\.[0-9a-f]{64}$/);
    expect(await verifyToken(t, S, CODE, NOW + 10)).toBe(true);
  });
  it('expires after 30 days', async () => {
    const t = await signToken(S, CODE, NOW);
    expect(await verifyToken(t, S, CODE, NOW + 30 * 86400 - 1)).toBe(true);
    expect(await verifyToken(t, S, CODE, NOW + 30 * 86400)).toBe(false);
  });
  it('rejects tampering', async () => {
    const t = await signToken(S, CODE, NOW);
    const [v, exp, sig] = t.split('.');
    expect(await verifyToken(`${v}.${Number(exp) + 9999}.${sig}`, S, CODE, NOW)).toBe(false);
    const flipped = sig.slice(0, -1) + (sig.endsWith('0') ? '1' : '0');
    expect(await verifyToken(`${v}.${exp}.${flipped}`, S, CODE, NOW)).toBe(false);
    expect(await verifyToken('garbage', S, CODE, NOW)).toBe(false);
    expect(await verifyToken('', S, CODE, NOW)).toBe(false);
    expect(await verifyToken(null, S, CODE, NOW)).toBe(false);
  });
  it('rejects a different secret or a changed passcode', async () => {
    const t = await signToken(S, CODE, NOW);
    expect(await verifyToken(t, 'b'.repeat(64), CODE, NOW)).toBe(false);
    expect(await verifyToken(t, S, 'new-code', NOW)).toBe(false);
    expect(await verifyToken(t, '', CODE, NOW)).toBe(false);
  });
});

describe('helpers', () => {
  it('safeEqual', async () => {
    expect(await safeEqual('abc', 'abc')).toBe(true);
    expect(await safeEqual('abc', 'abd')).toBe(false);
    expect(await safeEqual('abc', 'abcd')).toBe(false);
  });
  it('parseCookies', () => {
    expect(parseCookies('a=1; b=hello%20world; c; =x; a=2; d=%E0')).toEqual({ a: '1', b: 'hello world', d: '%E0' });
    expect(parseCookies(null)).toEqual({});
  });
  it('cookie attributes', () => {
    const c = sessionCookie('tok', true);
    expect(c).toContain(`${COOKIE_NAME}=tok`);
    for (const attr of ['HttpOnly', 'Secure', 'SameSite=Lax', 'Max-Age=2592000', 'Path=/']) expect(c).toContain(attr);
    expect(sessionCookie('tok', false)).not.toContain('Secure');
    expect(clearCookie(true)).toContain('Max-Age=0');
    expect(clearCookie(false)).not.toContain('Secure');
  });
  it('isAuthed reads the cookie header', async () => {
    const t = await signToken(S, CODE, NOW);
    const req = new Request('https://x/', { headers: { cookie: `${COOKIE_NAME}=${t}` } });
    expect(await isAuthed(req, { ACCESS_CODE: CODE, SESSION_SECRET: S }, NOW)).toBe(true);
    expect(await isAuthed(new Request('https://x/'), { ACCESS_CODE: CODE, SESSION_SECRET: S }, NOW)).toBe(false);
    expect(await isAuthed(req, {}, NOW)).toBe(false);
  });
});

describe('RateLimiter', () => {
  it('blocks after max attempts within the window, then recovers', () => {
    const rl = new RateLimiter(3, 60_000);
    expect(rl.hit('ip', 0)).toBe(0);
    expect(rl.hit('ip', 1)).toBe(0);
    expect(rl.hit('ip', 2)).toBe(0);
    expect(rl.hit('ip', 3)).toBe(60);
    expect(rl.hit('other', 3)).toBe(0);
    expect(rl.hit('ip', 60_001)).toBe(0);
    rl.reset('ip');
    expect(rl.hit('ip', 60_002)).toBe(0);
  });
  it('bounds memory', () => {
    const rl = new RateLimiter(1, 1000);
    for (let i = 0; i < 5002; i++) rl.hit(`k${i}`, 0);
    expect(rl.hit('k0', 0)).toBe(0); // evicted, so treated as fresh
  });
});
