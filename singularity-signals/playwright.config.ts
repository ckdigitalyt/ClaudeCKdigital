import { defineConfig } from '@playwright/test';

const chrome = process.env.CHROME_PATH || undefined;
const FIX = 4175;
const LIVE = 4176;
const code = 'e2e-pass-123';
const secret = 'e2e-secret-'.padEnd(64, 'z');
const vps = [{ name: '360', width: 360, height: 800 }, { name: '768', width: 768, height: 1024 }, { name: '1440', width: 1440, height: 900 }];
const serve = (port: number, extra: string) =>
  ({ command: `${extra} PORT=${port} ACCESS_CODE=${code} SESSION_SECRET=${secret} CACHE_MS=0 npx tsx scripts/serve.ts`, port, reuseExistingServer: false, timeout: 30_000 });

export default defineConfig({
  testDir: 'tests/e2e',
  fullyParallel: false,
  workers: 1,
  retries: 0,
  reporter: [['list']],
  timeout: 45_000,
  use: { launchOptions: { executablePath: chrome }, trace: 'off', screenshot: 'only-on-failure' },
  webServer: [serve(FIX, 'DATA_SOURCE=fixture'), ...(process.env.SKIP_LIVE ? [] : [serve(LIVE, 'DATA_SOURCE=live')])],
  projects: [
    ...vps.map((v) => ({ name: `fixture-${v.name}`, testMatch: /app\.spec\.ts/, use: { baseURL: `http://localhost:${FIX}`, viewport: { width: v.width, height: v.height } } })),
    ...(process.env.SKIP_LIVE ? [] : vps.map((v) => ({ name: `live-${v.name}`, testMatch: /live\.spec\.ts/, use: { baseURL: `http://localhost:${LIVE}`, viewport: { width: v.width, height: v.height } } }))),
  ],
});
export const E2E_CODE = code;
