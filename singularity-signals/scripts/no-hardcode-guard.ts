/** Fails if any fixture/stock ticker appears in the production build (dist/). */
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const dist = join(__dirname, '..', 'dist');
const TICKERS = ['NVDA', 'ASML', 'PATH', 'KLAC', 'MSFT', 'AVGO', 'LRCX', 'AMAT', 'AMZN', 'AAPL', 'CCJ', 'FSLR', 'JBL', 'CRUS', 'BIDU', 'INTU', 'ADBE', 'IIPR', 'COIN', 'MSTR', 'NVIDIA', 'Takeda', 'Coinbase', 'Cirrus Logic'];
const files: string[] = [];
const walk = (d: string) => { for (const f of readdirSync(d)) { const p = join(d, f); if (statSync(p).isDirectory()) walk(p); else files.push(p); } };
walk(dist);
const hits: string[] = [];
for (const f of files) {
  const text = readFileSync(f, 'utf8');
  for (const t of TICKERS) {
    // Whole-word, case-sensitive: catches data, not CSS like "path" or "<path".
    if (new RegExp(`(^|[^A-Za-z0-9_])${t}([^A-Za-z0-9_]|$)`).test(text)) hits.push(`${f.replace(dist, 'dist')}: ${t}`);
  }
}
if (hits.length) {
  console.error('✘ No-hardcode guard FAILED — stock data found in the build:\n' + hits.join('\n'));
  process.exit(1);
}
console.log(`✔ No-hardcode guard passed: ${files.length} files in dist/, none contain any of ${TICKERS.length} fixture tickers/names.`);
