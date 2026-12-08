# Singularity Signals

A private, mobile-first web app that mirrors the **AI Tech Stocks Portfolio** Google Sheet live and sorts every stock into **Strong Buy / Buy / Accumulate / Hold / Trim / Sell / Watch / Review**.

- Every ticker, price, status, score and percentage comes from the sheet at request time (≤ 60 s cache). The production build contains **no stock data**.
- Column N "STOCK STATUS – AUTO UPDATED" is authoritative. The app adds one derived layer, the **Action** (status × Singularity score), labelled *derived* everywhere and explained on the Method page.
- Blank or unreadable cells show **—** with a warning icon. Nothing is ever estimated.
- Passcode-gated, `noindex`, $0 to run (Vercel Hobby).

## Stack
Vite + TypeScript + Preact (≈ 18 KB gzipped JS), CSS variables, Vercel Functions (`api/`), Vercel Routing Middleware (`middleware.ts`), papaparse.

```
api/                 Vercel Functions: portfolio, login, logout
middleware.ts        Passcode gate for pages + API (runs before the CDN cache)
config/rules.ts      ← thresholds, status list, action matrix, rationale text
src/lib/             Pure logic: normalise, columns, parse, rules, sheet, auth, view (unit-tested)
src/server/          Request handlers shared by Vercel and the local server
src/client/          Preact UI (Board, Table, Drawer, Method)
scripts/             serve (local prod server), live contract, guard, lighthouse, smoke, screenshots
tests/unit|e2e       Vitest + Playwright; tests/fixtures holds a SYNTHETIC sheet
docs/schema-discovered.md   The sheet's real headers and column letters
```

## Day-to-day operations (Vercel dashboard, no code changes)

### Change the spreadsheet (`SHEET_ID`) when the author rotates the link
1. Copy the new ID from the sheet URL: `https://docs.google.com/spreadsheets/d/<THIS_PART>/…`. The sheet must be shared as *Anyone with the link → Viewer*.
2. Vercel → your project **singularity-signals** → **Settings → Environment Variables** → edit `SHEET_ID` (Production) → Save.
3. **Deployments** → ⋯ on the latest production deployment → **Redeploy**. Env changes only apply to new deployments.
4. Optional: `SHEET_GID` forces a specific tab (otherwise the tab whose name contains "Current" is used).

### Change the passcode (`ACCESS_CODE`)
Same place: edit `ACCESS_CODE` → Save → Redeploy. Everyone is signed out automatically, because session cookies are signed with `SESSION_SECRET` + `ACCESS_CODE`. To force sign-out without changing the passcode, change `SESSION_SECRET` (any long random string, e.g. `openssl rand -hex 32`).

### Edit thresholds or the action matrix
Everything lives in `config/rules.ts`: `THRESHOLDS` (F_HIGH 50, F_NEG 0, F_DANGER −50, deep deviation −40 %, over target 100 %), `STATUSES`, `MATRIX`, rationale text, and the principles on the Method page. `RECOGNISE_DE_RISK` controls whether the sheet's extra `DE-RISK` status is mapped or sent to REVIEW. After editing: `npm test`, commit, deploy. The Method page updates itself from this file.

## Free-tier usage (Vercel Hobby)
- **Functions:** `/api/portfolio` makes 2 requests to Google per cache miss; responses are CDN-cached 60 s (`s-maxage=60, stale-while-revalidate=300`) and also held in memory, so a busy day is still only ~1–2 invocations per minute — far below Hobby's monthly invocation and CPU allowances.
- **Middleware:** one lightweight invocation per page/API request (HMAC check only).
- **Bandwidth:** ~25 KB per page load + ~60 KB JSON per poll (gzipped much less). No paid APIs, fonts or services.
- Hobby is for non-commercial personal use.

## Local development
```bash
npm install
npm run build && npm run serve                    # live data on http://localhost:4173 (passcode: local-test-code)
DATA_SOURCE=fixture npm run serve                 # synthetic fixture data
npm run lint && npm run typecheck && npm test     # unit tests + coverage
npm run test:e2e                                  # Playwright (fixture + live), 3 viewports, axe
npm run test:live                                 # live contract test against the real sheet
npm run test:guard                                # no stock data in dist/
node scripts/lighthouse.mjs http://localhost:4173 # Lighthouse mobile
SMOKE_URL=https://… ACCESS_CODE=… npm run smoke   # production smoke + data fidelity
```
Playwright and Lighthouse use the preinstalled Chrome via `$CHROME_PATH`.

## Deploy from the CLI
```bash
npx vercel@latest link --yes --project singularity-signals
printf '%s' "$ACCESS_CODE"    | npx vercel env add ACCESS_CODE production
printf '%s' "$SESSION_SECRET" | npx vercel env add SESSION_SECRET production
printf '%s' "$SHEET_ID"       | npx vercel env add SHEET_ID production
npx vercel@latest deploy --prod --yes
```

## Push this project to GitHub later
```bash
# from this folder, if it is its own repo:
gh repo create singularity-signals --private --source . --push
# or, if it lives inside another repo as a subfolder:
git subtree split --prefix singularity-signals -b ss-export
git push https://github.com/<you>/singularity-signals.git ss-export:main
# or from the bundle:  git clone singularity-signals.bundle singularity-signals
```
Then Vercel → Project → **Settings → Git** → Connect the repository (or `npx vercel git connect`), so every push deploys.

## Disclaimer
Not investment advice. Data mirrored live from the author's spreadsheet; statuses are the author's. 'Action' is a mechanical derivation – see Method. Source: patreon.com/Nadeem_Walayat
