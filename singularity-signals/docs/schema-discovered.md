# Discovered sheet schema

Discovered 8 Dec 2026 from the live sheet `1oJhfz-nVa8WCJ6vOTH3buAm9_ZGioSi4hPQQjauYHEE`.

**Sheet title:** `AI Tech Stocks Portfolio -7th Dec 2026- Nadeem Walayat - MarketOracle.co.uk`

## Endpoints tried

| Endpoint | Result |
|---|---|
| `gviz/tq?tqx=out:csv&sheet=<TAB>` | 200, but **drops mixed-type cells** (e.g. most header text in percent-typed columns is blank). Fallback only. |
| `gviz/tq?tqx=out:json` | 200 (136 KB). Typed values; header labels empty. Not used. |
| `export?format=csv&gid=<GID>` | 200 after redirect (36 KB). **Formatted text exactly as displayed. Primary source.** |
| `htmlview` | 200 (78 KB). Used for the document title and tab list (name + gid). |

## Tabs (name → gid)

- `AI Tech Stocks Port - Current` → `0` — **portfolio (used)**
- `Port Charts` → `577863816`
- `10X Brigade` → `32545786`
- `Test` → `1211147697`
- `Investing Guide` → `846353991`
- `Stocks Briefs` → `839457393`
- `CI18` → `1922904478`
- `Real Secret` → `1711071375`
- `Cryptos` → `2125578091`
- `Big Picture` → `624762711`
- `New Buyers` → `1679315466`
- `EGFs` → `64136847`
- `18th Nov 26` → `487512420`
- `30th Sept 26` → `2113015871`
- `31st May 26` → `1668641139`
- `27th Mar 26` → `1219842258`
- `31st Dec 25` → `1313914825`
- `5th Nov 2025` → `128027186`
- `31st Aug 25` → `536134718`
- `27th June 25` → `138514687`
- `7th April` → `645825959`
- `31st Dec 2024` → `1790599160`
- `30th Sept 24` → `736313320`
- `31st July 2024` → `899349103`
- `29th May 24` → `475377348`
- `30th Mar 24` → `2132554597`
- `Port 2nd Feb 24` → `1088711788`
- `Port 15th Nov 23` → `1799497882`
- `Port 30th Sep 23` → `381004937`
- `Port - 31st Aug 23` → `1161198883`
- `Port - 6th June 23` → `582983500`

All portfolio groups the brief mentions (primaries, secondaries, funds, medium/high risk, crypto, UK listings) are **sections inside the single tab `AI Tech Stocks Port - Current`**, not separate tabs. Other tabs are charts, guides, the 10X Brigade sub-portfolio (duplicated as a section of the Current tab), and dated historical snapshots, so only the Current tab is read. `SHEET_GID` can override the choice.

## Header row (row 2), verbatim

Row 1 is a title/banner row; row 2 is the header; rows 3–4 hold "last updated" dates/times per column; row 5 is the first section label (`PRIMARY`) and carries the `From`/`To` sub-headers of the buying range (a two-column, effectively merged header J:K). Sections later in the sheet repeat partial header rows (rows 57–58, 105, 111, 118) with the **same column positions**.

| Col | Header |
|---|---|
| A | *(blank)* |
| B | Stock |
| C | Hard cash % of Target. patrons ignore negative numbers, for my personal use |
| D | Shares Held at Cur Price % of Target Cash |
| E | Cur Value - % of Port |
| F | Singularity Impact - From +100% to -100% |
| G | Target for Patrons to Aim for (My actual depends on valuation and price action i.e opps) |
| H | Share Dilution % |
| I | Ticker / Charts Link |
| J | BUYING RANGE |
| K | *(blank)* — continuation of BUYING RANGE ("To") |
| L | % from Top of Buying Range |
| M | Last Price |
| N | STOCK STATUS - AUTO UPDATED |
| O | When to Trim |
| P | *(blank)* |
| Q | % Change 30th Sep |
| R | % Change YTD USD |
| S | % Devia -tion from ATH |
| T | Drawdown 2021-22 |
| U | 2021-22 Deviation vs Curremt |
| V | Market Cap billions |
| W | Fund Holders |
| X | Earnings Growth Factor |
| Y | EGF !2M |
| Z | EGF Dir of Travel |
| AA | EGF Dir of Travel |
| AB | EGF Dir of Travel |
| AC | EGF Dir of Travel |
| AD | Fundamentals |
| AE | P/E Ratio |
| AF | P/E percent of range |
| AG | Forward PE Percent of Range |
| AH | PE Range Average |
| AI | PE range - EGF = Valuation |
| AJ | P/E Ratio - Mid Dec 21 & 2024 highs |
| AK | P/E Ratio - 4th Oct 22 |
| AL | STRATEGY |
| AM | *(blank)* |
| AN | Trend Status |
| AO | Stock Price Fair Value |
| AP | Next Earnings Rep |
| AS | End of Prev Month |
| AT | 31/12/25 |
| AU | Stock |
| AV | % invested |
| AW | forward PE range percent |
| AX | forward PE range price, to generate current PE percent of range |
| AY | HC |
| AZ | Last Price |
| BA | Last 4 Q EPS |
| BB | EGF Before Earnings Season - Live |
| BC | EGF Before Earnings Season - Live |
| BD | EGF Before Earnings Season - Live |
| BE | EGF Before Earnings Season - Next |
| BF | ATH |

## Mapping used (by header text; letters only as fallback)

| Key | Header matched | Col | Article hint | Note |
|---|---|---|---|---|
| name | Stock | B | – | |
| ticker | Ticker / Charts Link | I | ? | Often blank or multi-token (e.g. `GOOG 0HD6 YS`); first token shown. |
| price | Last Price | M | ? | |
| hardCashPct | Hard cash % of Target… | C | C | ✓ |
| sharesHeldPct | Shares Held at Cur Price % of Target Cash | D | D | ✓ (blank on many rows) |
| singularity | Singularity Impact - From +100% to -100% | F | F | ✓ |
| status | STOCK STATUS - AUTO UPDATED | N | N | ✓ |
| deviationFromHigh | % Devia -tion from ATH | **S** | Q | Article letter is stale; Q is `% Change 30th Sep`. |
| bearExpectation | Drawdown 2021-22 | **T** | R | No explicit "expected bear-market drop" column exists; the 2021-22 drawdown is the closest and is labelled with its real header. |
| buyRangeHigh / Low | BUYING RANGE (From / To) | J / K | ? | |
| egf1 / egf2 | Earnings Growth Factor / EGF !2M | X / Y | ? | |
| dir1 / dir2 | EGF Dir of Travel (1st, 2nd) | Z / AA | ? | Four such columns exist (Z–AC); first two used. |
| pe / peRange1 / peRange2 | P/E Ratio / P/E percent of range / Forward PE Percent of Range | AE / AF / AG | ? | |

## Status values seen (column N)

`GETTING LUCKY BUYS`, `NEAR BUY`, `HOLD`, `NEAR TRIM`, `TRIM TARGET`, `DEEP VALUE BUY` (singular), `BUY ZONE`, `BACKUP THE TRUCK` (one word), `DE-RISK` (not in the article's eight), and blanks.
