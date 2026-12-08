# SINGLE PROMPT — paste everything below this line as the first message of a Claude Code cloud session

You are building, testing and deploying a complete website **by yourself, in a loop**. The only things you ask me for are the approvals and passcode in Section 2A, plus anything you are truly blocked on. I am on a phone and will check in occasionally. Record every assumption in `DECISIONS.md`.

## STEP 0 — Persist these instructions
Before anything else, save this entire message verbatim to `./CLAUDE.md` in your working directory. Re-read it whenever your context is compacted or you lose track. There is **no Git remote** in this session, so keep everything in the working directory, `git init` locally, and commit after every iteration so you can roll back.

---

## 1. What to build
A simple, elegant, mobile-first web app called **"Singularity Signals"**. It sorts stocks into **Strong Buy / Buy / Accumulate / Hold / Trim / Sell / Watch / Review**, using live data from a Google Sheet and the principles below (from Nadeem Walayat's article "AI Singularity Reckoning – Tech Stocks", Dec 2026).

### Non-negotiables
1. **Live data only.** Every ticker, price, status, score and percentage on screen comes from the Google Sheet at request time (max 60 s cache). **Zero hard-coded stock data** in the production build. Test fixtures live only in `/tests/fixtures`.
2. **Never invent a value.** For a blank, unparseable or missing cell, show "—" with a warning icon. Never estimate a value or fill it from the article or from memory.
3. **The sheet's Column N "STOCK STATUS – AUTO UPDATED" is authoritative.** The app adds exactly one derived layer, the "Action" (Section 4). It is labelled "derived" wherever it appears, and its rules are shown on a Method page.
4. **$0 cost:** Vercel Hobby (free), free npm packages only, system fonts or free fonts, no paid APIs.
5. **Private by default.** The sheet comes from a paid newsletter, so the site sits behind a passcode gate (Section 6). It is also blocked from search engines: `robots.txt` disallows everything, plus `X-Robots-Tag: noindex, nofollow` and a meta noindex.
6. **Footer on every page:** "Not investment advice. Data mirrored live from the author's spreadsheet; statuses are the author's. 'Action' is a mechanical derivation – see Method. Source: patreon.com/Nadeem_Walayat"

## 2. Environment facts (this is an Anthropic cloud VM)
- I have done **no manual setup** beyond giving this environment network access. You handle the logins and secrets yourself, as Section 2A describes.
- First, check connectivity with `curl -sI` to `docs.google.com`, `registry.npmjs.org`, `vercel.com` and `github.com`. If any is blocked, tell me in chat the exact host and that I must add it (or switch the environment's network access to Full) at claude.ai/code. Meanwhile keep working on whatever doesn't need it.

## 2A. Logins — YOU drive them, I only approve on my phone
**Rules:** never ask me for a password. Never write a token to a file, log or commit. If you do the device-login flows below, the CLIs store their own credentials in the VM's home directory, which is fine.

**Vercel (I already have an account):**
1. Run `npx vercel@latest login` in the background, redirecting its output to a temp file. Read the file until a device URL and code appear, e.g. `https://vercel.com/oauth/device?user_code=XXXX-XXXX`.
2. Post this to me in chat: "Open this link on your phone, sign in to Vercel, approve code XXXX-XXXX, then reply 'done'." Then **wait for my reply**.
3. Verify with `npx vercel whoami`. If the code expired, repeat once.
4. **Fallback only if device login doesn't work in this VM:** ask me to create a Vercel token (vercel.com → Account Settings → Tokens, 7-day expiry) and paste it in chat. Use it only through `--token "$VERCEL_TOKEN"` exported in the shell for this session, never write it to disk, and remind me to revoke it at the end.

**Site passcode:** ask me in chat for the passcode I want for the site, giving the options "choose one" or "generate one for me". Generate `SESSION_SECRET` yourself with `openssl rand -hex 32`. Store both only as Vercel env vars (Section 9) and as shell variables for testing.

**GitHub (I already have an account) — do this after the first successful production deploy:**
1. First try the session's built-in GitHub access: `gh auth status`, then `gh repo create singularity-signals --private --source . --push`.
2. If that fails (not authenticated, or the repo can't be created), run `gh auth login --hostname github.com --git-protocol https --web` in the background. Capture the one-time code and the URL `https://github.com/login/device`, post both to me in chat, and wait for "done". Then create the private repo and push.
3. If GitHub still can't be reached or pushed to, don't block: keep the `git bundle` from Section 11, tell me what failed, and carry on.
4. After a push works, connect the Vercel project to the GitHub repo (`npx vercel git connect`) so future pushes deploy automatically. If that needs approval in the Vercel dashboard, give me the exact link.
- **Browser:** use the preinstalled Chrome at `$CHROME_PATH` for Playwright (`launchOptions.executablePath`) and Lighthouse (`--chrome-path`). **Do not run `playwright install`.**
- Node 22 is on PATH.

## 3. Data source
- Spreadsheet ID (env var `SHEET_ID` on Vercel; default `1oJhfz-nVa8WCJ6vOTH3buAm9_ZGioSi4hPQQjauYHEE`)
- The author rotates this link every few months, so changing it must need no code change: only the Vercel env var plus a redeploy. Document this in the README.

### 3.1 Discovery (FIRST, before any UI code)
1. With `curl`, try these endpoints in order and record which work in `DECISIONS.md`:
   - `https://docs.google.com/spreadsheets/d/<ID>/gviz/tq?tqx=out:csv&sheet=<TAB>`
   - `https://docs.google.com/spreadsheets/d/<ID>/gviz/tq?tqx=out:json` (strip the `setResponse(` wrapper)
   - `https://docs.google.com/spreadsheets/d/<ID>/export?format=csv&gid=<GID>` (follow redirects)
   - `https://docs.google.com/spreadsheets/d/<ID>/htmlview` (parse the HTML tables as a last resort; it also lists the tab names and gids)
2. List **all tabs**. Identify the portfolio tabs (primaries, secondaries, medium/high risk, crypto, funds/ETFs, UK). Record the sheet title; it contains the sheet's date, e.g. "AI Tech Stocks Portfolio – 7th Dec 2026".
3. Write the header row(s) **verbatim**, with column letters, to `docs/schema-discovered.md`. Note any merged or multi-row headers.
4. Map columns **by header text (fuzzy, case-insensitive)**, with letters only as a fallback:

| Key | Expected header (per article) | Letter hint |
|---|---|---|
| ticker | Ticker / Stock | ? |
| price | Current price | ? |
| hardCashPct | Hard cash % invested of target | C |
| sharesHeldPct | Shares Held at Cur Price % of Target | D |
| singularity | Singularity Impact (+100% … −100%) | F |
| status | STOCK STATUS – AUTO UPDATED | N |
| deviationFromHigh | % off high | Q |
| bearExpectation | expected bear-market drop | R |
| buyRangeHigh / buyRangeLow | Buying range | ? |
| egf1, egf2 / peRange1, peRange2 / dir1, dir2 / pe | EGFs, PE ranges, direction, PE | ? |

5. If the sheet is not anonymously readable, **stop** and write `BLOCKED.md` explaining that it must be shared as "anyone with link – viewer". Never attempt any login.

## 4. Decision logic (encode exactly; thresholds live in `config/rules.ts`)
**Status rank (the author's order of buy importance):**
1 Back up the Truck · 2 Getting Lucky Buys · 3 Deep Value Buys · 4 Buy Zone · 5 Near Buy · 6 HOLD · 7 Near Trim · 8 Trim Target

**Article principles to encode:**
- Column N plus Column F together form the primary indicator. Strongest buys are buy statuses with a high positive Singularity score.
- Negative-score stocks are de-risked by trimming into rallies with limit orders, never panic-sold. They are bought only on deep dips, in smaller size.
- Each stock is judged on its own (ignore the index). Use limit orders only, no stops, no margin or leveraged ETFs, and keep cash to buy deep deviations. Show these as a rules panel on the Method page.

**Action matrix** (F = Singularity %, defaults F_HIGH=50, F_NEG=0, F_DANGER=−50):

| Status \ F | F ≥ 50 | 0 ≤ F < 50 | −50 < F < 0 | F ≤ −50 |
|---|---|---|---|---|
| Back up the Truck / Getting Lucky Buys / Deep Value Buys | STRONG BUY | BUY | BUY SMALL (trade only) | BUY SMALL (trade only) |
| Buy Zone | BUY | BUY | BUY SMALL (trade only) | WATCH |
| Near Buy | ACCUMULATE (light) | WATCH | WATCH | WATCH |
| HOLD | HOLD | HOLD | HOLD (de-risk bias) | DE-RISK on rallies |
| Near Trim | HOLD (prepare to trim) | TRIM (light) | TRIM | SELL into strength |
| Trim Target | TRIM (keep core) | TRIM | SELL into strength | SELL / EXIT into strength |
| Unrecognised status or missing F | REVIEW (nothing inferred) | | | |

**Board grouping:** Strong Buy · Buy (incl. Buy Small) · Accumulate · Hold (incl. de-risk variants) · Trim · Sell/Exit · Watch · Review.
Each Action shows a one-line rationale from templates. Example: "Buy-zone status + strong singularity tailwind (author's 'prime radiant' combo)."

**Display chips (never change the Action):**
- Exposure: show D. If C is negative, highlight D, as the article advises. Mark ">100% of target" as Over target.
- Deviation from high (Q) ≤ −40% → "Deep deviation".

**Normalisation (pure, unit-tested functions):**
- Parse `"95%"`, `"-80%"`, Unicode minus `"−45 %"` and `"(12%)"` to numbers.
- Parse currencies `$`/`€`/`£` to `{value, currency}`, never converting them.
- Match status case-insensitively and whitespace-insensitively to the 8 canonical values; anything else becomes `UNRECOGNISED`, shown raw with a warning.
- F outside [−100, 100] becomes null plus a warning.
- Skip blank and section-header rows but keep the section/tab as `group`. Keep duplicate tickers across tabs.

## 5. Architecture (Vercel, free)
- **Vite + TypeScript + Preact** (or vanilla TS) and CSS variables. Bundle < 150 KB gzipped.
- **`/api/portfolio`** is a Vercel Function (Node runtime). It fetches the sheet server-side, parses it with `papaparse`, normalises it, and returns `{fetchedAt, sheetTitle, tabs, rows, warnings}`.
  - Headers: `Cache-Control: public, s-maxage=60, stale-while-revalidate=300`.
  - Keep a module-level last-good copy. On upstream failure, return it with `stale:true` and its age.
- **Client:** polls every 60 s while the tab is visible and shows "Live · updated 23 s ago". It caches the last good payload in localStorage (wrapped in try/catch) for an instant first paint, and shows an amber banner when data is stale.
- `vercel.json`: security headers, `X-Robots-Tag`, SPA rewrites.

## 6. Passcode gate (free, works on Hobby)
- Login page asks for a passcode. A `POST /api/login` compares it to env `ACCESS_CODE` in constant time.
- On success it sets an HttpOnly, Secure, SameSite=Lax cookie holding an HMAC-SHA256 token (signed with `SESSION_SECRET`) with a 30-day expiry.
- `/api/portfolio` returns 401 without a valid cookie. Protect the HTML too with Vercel Routing Middleware (`middleware.ts`). Check the current Vercel docs to confirm it works for a non-Next.js Vite project; if not, gate the data API and render the login screen client-side, and note it in DECISIONS.md.
- Rate-limit login attempts (best-effort, in memory) and add a logout button.

## 7. UI / UX
- **Pages:** Board (default), Table, Stock drawer (detail), Method.
- **Card:** ticker, price, status pill, Singularity diverging bar from −100 to +100 with the number printed (colour is never the only cue), exposure %, deviation %, Action plus rationale.
- **Table:** sortable and filterable by Action, Status, F range, group and search, with a sticky header and CSV export of the current view.
- **Header:** live dot, last updated, sheet version/date, counts per Action.
- **Style:** calm neutral palette with semantic green/amber/red, automatic light/dark themes, system font stack, tabular numerals, 8-px grid, 12-px radii, subtle shadows. Phone-first at 360 px, scaling up to a desktop board.
- **Accessibility:** WCAG AA contrast, keyboard navigation, ARIA labels, `prefers-reduced-motion` respected.
- **States:** loading skeletons, empty filter, error, stale banner, per-row warnings with a tooltip.

## 8. Tests (must exist and pass)
- **Unit (Vitest), ≥ 90% coverage of `/src/lib`:** every normalisation edge case; a **table-driven matrix test covering 8 statuses × 4 F bands plus unrecognised/missing (34+ cases)**; parser handling of section rows, duplicates, fuzzy headers, letter fallback, and a missing column producing a warning rather than a crash; gate token sign/verify/expiry/tamper.
- **Live contract test (`npm run test:live`):** the required headers are found, there are ≥ 20 data rows, and ≥ 90% of rows have a recognised status and numeric F. On failure, print a schema diff (that signals upstream drift).
- **E2E (Playwright, $CHROME_PATH)** at 360×800, 768×1024 and 1440×900, against a local server running the built app plus the API handler, with `DATA_SOURCE=fixture` and with live data:
  - login works and a wrong code is rejected
  - every API row appears exactly once on Board and in Table
  - filters, sort, drawer, theme and CSV export work
  - the stale banner appears when upstream is mocked to fail
- **No-hardcode guard:** build for production and grep `dist/` for fixture tickers (NVDA, ASML, PATH, KLAC …). None may be found.
- **axe-core:** zero serious or critical issues. **Lighthouse mobile:** Performance ≥ 90, Accessibility ≥ 95, Best Practices ≥ 95.
- **Data-fidelity:** for 10 random live rows, the rendered status, F and price must match the raw CSV cell text exactly.

## 9. Deployment (Vercel CLI, after the Section 2A login)
- Use `npx vercel@latest ... --yes` (add `--token "$VERCEL_TOKEN"` only if the token fallback was used). Create and link the project `singularity-signals` on first deploy.
- Set the production env vars `SHEET_ID`, `ACCESS_CODE` and `SESSION_SECRET`, piping values from shell variables (`printf '%s' "$ACCESS_CODE" | npx vercel env add ACCESS_CODE production`). Never echo the values.
- Preview deploys may sit behind Vercel's own deployment protection. **Do not disable it.** Run E2E locally and run the final smoke test against the production URL.
- Final: `npx vercel deploy --prod --token "$VERCEL_TOKEN" --yes`. Then run the smoke test against production: the login page loads, login with `$ACCESS_CODE` works, `/api/portfolio` returns `fetchedAt` < 60 s old, and the data-fidelity check passes.

## 10. The loop — work like this until Section 11 passes (max 15 iterations)
1. **Plan:** update `TODO.md` with the next smallest increment.
2. **Build** it.
3. **Test:** `npm run lint && npm run typecheck && npm test && npm run test:e2e`. Run `test:live` every 3rd iteration and at the end.
4. **Look:** take Playwright screenshots (3 viewports × light/dark) into `screenshots/iter-N/`, open the PNGs and critique them against Section 7 (alignment, spacing, contrast, truncation, overflow, hierarchy). List 3–5 concrete fixes.
5. **Fix** failures first, then the visual issues.
6. **Log** to `CHANGELOG.md` (what changed, which tests went from failing to passing, open issues) and `git commit`.
7. From iteration 4 onward, deploy a preview each iteration, and post a 3-line progress note in chat with the URL.

If the same test fails 3 iterations in a row, stop patching: write the diagnosis in DECISIONS.md and change approach.

**Increment order:** discovery + schema doc → normalise + tests → rules matrix + tests → API function + cache + stale fallback → passcode gate → Table → Board → drawer + Method → responsive/themes/a11y polish → performance/Lighthouse → production deploy + smoke test.

## 11. Exit criteria (all true, then stop)
- [ ] All unit, e2e, a11y, Lighthouse and live contract tests pass
- [ ] No-hardcode guard passes
- [ ] Production is deployed on `*.vercel.app`; the passcode gate is active; robots noindex is set
- [ ] Production smoke test plus data-fidelity check pass on live data
- [ ] README covers: how to change `SHEET_ID` or `ACCESS_CODE` in the Vercel dashboard and redeploy, how to edit thresholds, which free-tier limits are used, and how to push this project to GitHub later
- [ ] Code pushed to my private GitHub repo `singularity-signals` and linked to Vercel; if that failed, `git bundle create singularity-signals.bundle --all` exists and you have told me why
- [ ] Final message to me: production URL, a summary of the test results, counts per Action from live data, any warnings about the sheet's schema, and the known limitations
