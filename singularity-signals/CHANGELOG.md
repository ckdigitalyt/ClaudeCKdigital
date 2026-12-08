# Changelog

## Iteration 1
- Discovery: sheet is public; `export?format=csv` chosen; schema written to `docs/schema-discovered.md`.
- Added `config/rules.ts`, normalisation, action matrix, header-based column mapping, parser, sheet fetcher, HMAC session tokens, API handlers and middleware gate.
- Tests: 269 unit tests passing (0 → 269); coverage 99% statements on `src/lib`.
- Open: UI, e2e, deploy.

## Iteration 2
- UI: login page, Board, Table (sort/filter/CSV), detail drawer, Method page; light/dark/auto theme; skeleton, empty, error and stale states.
- Local prod-like server (`scripts/serve.ts`) sharing the Vercel gate + handlers; `vercel.json` security headers.
- E2E: 45 Playwright tests (fixture ×3 viewports + live ×3) incl. axe — 0 → 45 passing.
- Fixes found by tests: browser honoured `stale-while-revalidate` on the API (client now fetches with `cache: 'no-store'`); axe label/scroll-region/contrast issues.
- Visual fixes from screenshots: live indicator overlapped brand at 360 px; long group names squeezed card titles; sticky header too tall on phones (now static < 560 px).

## Iteration 3
- Lint (eslint + typescript-eslint), no-hardcode guard ✔, live contract ✔ (87 rows, 93.1 % recognised status + numeric F), Lighthouse mobile 100/100/100 on `/` and `/login` (local), smoke script.
- Open: production deploy + smoke (needs Vercel login and passcode), GitHub repo.

## Iteration 4 — production
- Vercel login (device flow), project `singularity-signals` linked; `SHEET_ID`, `SESSION_SECRET`, `ACCESS_CODE` set as Production env vars (never written to disk).
- Fix: middleware crashed on Vercel's Node runtime (loaded as CJS) → `runtime: 'edge'`.
- Fix: API functions crashed the same way → pre-bundled by esbuild into self-contained `api/*.mjs`.
- Deploys blocked because commit author wasn't a Vercel team member → deploy commits authored as the owner (user-approved).
- Production smoke: 13/13 (gate, noindex, login, freshness 0 s, anonymous + tampered cookie refused, data fidelity 10/10 API and 10/10 rendered UI). Lighthouse production 100/100/100 on `/` and `/login`.
- Observed: Vercel CDN returns `x-vercel-cache: MISS` for the authed API, so freshness/caching comes from the function's 60 s in-memory cache; no CDN leak possible.
- Open: private GitHub repo `singularity-signals` (session GitHub access cannot create repos — waiting on user); `git bundle` created as fallback.
