/** Live contract test against the real sheet. Prints a schema diff on failure. */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { REQUIRED_KEYS } from '../src/lib/columns';
import { DEFAULT_SHEET_ID, fetchPortfolio } from '../src/lib/sheet';

(async () => {
  const sheetId = process.env.SHEET_ID || DEFAULT_SHEET_ID;
  const p = await fetchPortfolio({ sheetId, gid: process.env.SHEET_GID });
  const failures: string[] = [];
  const byKey = new Map(p.columns.map((c) => [c.key, c]));
  for (const k of REQUIRED_KEYS) if (byKey.get(k)?.via !== 'header') failures.push(`required column "${k}" not found by header (via: ${byKey.get(k)?.via})`);
  if (p.rows.length < 20) failures.push(`only ${p.rows.length} data rows (need ≥ 20)`);
  const recognised = p.rows.filter((r) => r.status.canonical !== 'UNRECOGNISED' && r.status.canonical !== 'MISSING').length;
  const numericF = p.rows.filter((r) => r.singularity.value !== null).length;
  const good = p.rows.filter((r) => r.status.canonical !== 'UNRECOGNISED' && r.status.canonical !== 'MISSING' && r.singularity.value !== null).length;
  const pct = (n: number) => ((n / Math.max(1, p.rows.length)) * 100).toFixed(1);
  if (good / p.rows.length < 0.9) failures.push(`only ${pct(good)}% of rows have a recognised status AND numeric F (need ≥ 90%)`);

  const counts: Record<string, number> = {};
  for (const r of p.rows) counts[r.action.group] = (counts[r.action.group] ?? 0) + 1;
  console.log(`Sheet: ${p.sheetTitle}\nTab: ${p.tabs.find((t) => t.used)?.name}\nRows: ${p.rows.length} · recognised status ${pct(recognised)}% · numeric F ${pct(numericF)}% · both ${pct(good)}%`);
  console.log('Counts per Action group:', counts);
  if (p.warnings.length) console.log('Sheet warnings:\n  - ' + p.warnings.join('\n  - '));

  if (failures.length) {
    console.error('\n✘ LIVE CONTRACT FAILED (possible upstream drift):\n  - ' + failures.join('\n  - '));
    const doc = readFileSync(join(__dirname, '../docs/schema-discovered.md'), 'utf8');
    console.error('\nSchema diff (key: expected per docs/schema-discovered.md → found now):');
    for (const c of p.columns) {
      const exp = new RegExp(`\\| ${c.key}[^|]*\\|[^|]*\\| \\**([A-Z]+)\\**`).exec(doc)?.[1] ?? '?';
      const mark = exp !== '?' && exp !== c.letter ? '≠' : ' ';
      console.error(`  ${mark} ${c.key.padEnd(18)} ${exp.padEnd(3)} → ${(c.letter ?? 'MISSING').padEnd(3)} ${c.header ?? ''}`);
    }
    process.exit(1);
  }
  console.log('\n✔ Live contract passed.');
})().catch((e) => {
  console.error('✘ Live contract could not run:', e);
  process.exit(1);
});
