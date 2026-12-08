import { ACTIONS, BANDS, GROUPS, MATRIX, PRINCIPLES, RECOGNISE_DE_RISK, STATUSES, THRESHOLDS } from '../../config/rules';
import { columnsLabel } from '../lib/labels';
import type { PortfolioPayload } from '../lib/types';

export function Method({ data }: { data: PortfolioPayload | null }) {
  const statuses = STATUSES.filter((s) => !s.extra || RECOGNISE_DE_RISK);
  return (
    <>
      <div class="page-head">
        <div>
          <h1 class="page-title">Method</h1>
          <p class="page-desc">
            Everything on screen is mirrored live from the author's spreadsheet. The app adds exactly one derived layer — the <strong>Action</strong> — using the rules below.
          </p>
        </div>
      </div>

      <section class="panel" aria-labelledby="m-matrix">
        <h2 id="m-matrix">Action matrix <span class="derived" style={{ color: 'var(--muted)', marginLeft: 6 }}>derived</span></h2>
        <p>Status (sheet column N, the author's — authoritative) × Singularity impact (column F). An unrecognised or blank status, or a missing/invalid F, always gives <strong>REVIEW</strong>: nothing is inferred.</p>
        <div class="matrix-wrap" tabIndex={0} role="region" aria-label="Action matrix, scrollable">
          <table class="matrix">
            <thead>
              <tr>
                <th scope="col">Status \ F</th>
                {BANDS.map((b) => <th scope="col" key={b.key}>{b.label}<small>{b.short}</small></th>)}
              </tr>
            </thead>
            <tbody>
              {statuses.map((s) => (
                <tr key={s.key}>
                  <th scope="row" class="st">{s.rank}. {s.label}{s.extra ? ' *' : ''}</th>
                  {BANDS.map((b) => {
                    const a = ACTIONS[MATRIX[s.key][b.key]];
                    return <td key={b.key} data-g={a.group}>{a.label}</td>;
                  })}
                </tr>
              ))}
              <tr>
                <th scope="row" class="st">Unrecognised status or missing F</th>
                <td data-g="review" colSpan={4}>{ACTIONS.REVIEW.label}</td>
              </tr>
            </tbody>
          </table>
        </div>
        {RECOGNISE_DE_RISK && (
          <p style={{ marginTop: 8 }}>
            * <strong>De-Risk</strong> is not one of the article's eight statuses, but the sheet uses it for its “Stocks to De-Risk – AI Danger Zone!” section. Because it is the author's own instruction, it maps to “DE-RISK on rallies” in every band.
          </p>
        )}
      </section>

      <section class="panel" aria-labelledby="m-groups">
        <h2 id="m-groups">Board groups</h2>
        <table class="simple">
          <thead><tr><th scope="col">Group</th><th scope="col">Actions</th><th scope="col">Meaning</th></tr></thead>
          <tbody>
            {GROUPS.map((g) => (
              <tr key={g.key}>
                <td data-g={g.key}><span class="dot" style={{ display: 'inline-block', marginRight: 6 }} aria-hidden="true" />{g.label}</td>
                <td>{Object.values(ACTIONS).filter((a) => a.group === g.key).map((a) => a.label).join(' · ')}</td>
                <td style={{ color: 'var(--muted)' }}>{g.blurb}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section class="panel" aria-labelledby="m-rank">
        <h2 id="m-rank">Status rank — the author's order of buy importance</h2>
        <ol class="rank">
          {statuses.map((s) => <li key={s.key}><span class="pill" data-tone={s.tone}>{s.label}</span></li>)}
        </ol>
        <p style={{ marginTop: 12 }}>Matching is case-, spacing-, punctuation- and plural-insensitive (the sheet writes “BACKUP THE TRUCK” and “DEEP VALUE BUY”). Anything else is shown exactly as written, with a warning.</p>
      </section>

      <section class="panel" aria-labelledby="m-principles">
        <h2 id="m-principles">Portfolio rules (from the article)</h2>
        <ul class="principles">
          {PRINCIPLES.map((p) => <li key={p.title}><strong>{p.title}</strong><span>{p.body}</span></li>)}
        </ul>
      </section>

      <section class="panel" aria-labelledby="m-chips">
        <h2 id="m-chips">Thresholds & chips</h2>
        <p>Chips are display hints only — they never change the Action.</p>
        <table class="simple">
          <tbody>
            <tr><th scope="row">Strong tailwind</th><td>F ≥ {THRESHOLDS.F_HIGH}%</td></tr>
            <tr><th scope="row">Headwind</th><td>F &lt; {THRESHOLDS.F_NEG}%</td></tr>
            <tr><th scope="row">AI danger zone</th><td>F ≤ {THRESHOLDS.F_DANGER}%</td></tr>
            <tr><th scope="row">Over target</th><td>Shares held % of target (D) &gt; {THRESHOLDS.OVER_TARGET}%</td></tr>
            <tr><th scope="row">Cash &lt; 0</th><td>Hard cash % of target (C) is negative — shares held (D) is highlighted, as the article advises</td></tr>
            <tr><th scope="row">Deep deviation</th><td>% deviation from all-time high ≤ {THRESHOLDS.DEEP_DEVIATION}%</td></tr>
          </tbody>
        </table>
        <p style={{ marginTop: 8 }}>Thresholds live in <code>config/rules.ts</code>.</p>
      </section>

      <section class="panel" aria-labelledby="m-data">
        <h2 id="m-data">Data source & fidelity</h2>
        <p>
          Fetched server-side from Google Sheets on request (cached at most 60 s). Prices, statuses and scores are shown as the sheet's own text. Blank or unreadable cells show “—” with a warning; no value is ever estimated or filled in.
        </p>
        {data ? (
          <>
            <table class="simple" style={{ marginBottom: 12 }}>
              <tbody>
                <tr><th scope="row">Sheet</th><td>{data.sheetTitle ?? '—'}</td></tr>
                <tr><th scope="row">Tab read</th><td>{data.tabs.find((t) => t.used)?.name ?? '—'} ({data.tabs.length} tabs in the file)</td></tr>
                <tr><th scope="row">Last fetched</th><td>{new Date(data.fetchedAt).toLocaleString()}</td></tr>
                <tr><th scope="row">Stocks</th><td>{data.rows.length}</td></tr>
              </tbody>
            </table>
            <h3 class="h3">Column mapping (matched by header text)</h3>
            <div class="matrix-wrap" tabIndex={0} role="region" aria-label="Column mapping, scrollable">
              <table class="simple">
                <thead><tr><th scope="col">Field</th><th scope="col">Column</th><th scope="col">Sheet header</th><th scope="col">Matched by</th></tr></thead>
                <tbody>
                  {data.columns.map((c) => (
                    <tr key={c.key}>
                      <td>{columnsLabel[c.key as keyof typeof columnsLabel] ?? c.key}</td>
                      <td>{c.letter ?? '—'}</td>
                      <td>{c.header ?? '—'}</td>
                      <td>{c.via}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {data.warnings.length > 0 && (
              <>
                <h3 class="h3" style={{ marginTop: 16 }}>Sheet warnings</h3>
                <ul class="warn-list">{data.warnings.map((w) => <li key={w}>{w}</li>)}</ul>
              </>
            )}
          </>
        ) : null}
      </section>
    </>
  );
}
