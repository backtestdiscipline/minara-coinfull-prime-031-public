# Discovery 031 · Publication rights review

Prepared 2026-11-27 UTC for the backtestdiscipline.com article `research/minara-coinfull-prime/` and the public snapshot `backtestdiscipline/minara-coinfull-prime-031-public`. The operator requested publication on 2026-11-27.

## Sources and terms

| Source | Use in study | Publication position |
|---|---|---|
| Binance Vision public archive (klines, funding, bookTicker) and the `fundingRate` REST endpoint | All market inputs | The Binance Vision Dataset Terms (26 Aug 2026) permit derived data with attribution, and require CC BY-NC-SA 4.0 for redistributed derivative work. **No raw or reconstructed price, funding or quote series is published.** Raw archives were never tracked in Git. Fill-price trade ledgers are withheld. |
| Binance `exchangeInfo` snapshot | Lot steps only | Raw API payload: withheld. |
| Hyperliquid `info/meta` and Lighter `orderBooks` snapshots | Venue overlap counts | Raw API payloads: withheld. Only counts and symbol overlaps are published. |
| ECB euro reference rates | FX cross-check | Reusable with attribution. The file is withheld from the snapshot for simplicity; the query URL is in `DATA_MANIFEST.json`. |
| Minara article, figures, strategy-page HTML, factor catalog, documentation repo (no licence) | Source audit | Copyrighted third-party material. **Withheld**: `sources/raw/`, `sources/images/`, `sources/docs_extract/`, `sources/article_text.txt`, `sources/factor_catalog_*.json`, `sources/engine_strings_extract.json`. `SOURCE_AUDIT.md` keeps URLs, SHA-256 hashes and short attributed quotations for criticism and review. The article quotes Minara's published statistics and short phrases only, with links to the originals, and does not reproduce Minara images. |
| News reports on Binance in France | Venue note | Cited by URL with the claim marked unverified. |

## Published or public-snapshot files that contain market-derived data

| File | Content | Position |
|---|---|---|
| `results/{dev,val}/summary.csv`, `results/robustness/*.csv/json`, `results/publication/result.json` | Aggregate account statistics | Derived analytics, CC BY-NC-SA 4.0 |
| `results/{dev,val}/daily_*.csv`, `hourly_*.csv.gz` | Simulated portfolio equity, exposure and margin series | Portfolio aggregates. No instrument price is recoverable from them. CC BY-NC-SA 4.0 |
| `results/{dev,val}/per_symbol_*.csv` | Per-instrument PnL, funding and cost totals | Aggregates, no prices |
| `results/stage1/*.csv/json` | Coverage counts, instrument first and last dates, funding-gap counts, spread statistics in the execution hour | Aggregate statistics |
| `results/{dev,val}/factor_ic_*.csv`, `factor_correlations.csv` | Rank correlations | Statistics |
| `results/figures/*` | Equity and drawdown charts | Derived figures |

**Withheld from the public snapshot:** `results/*/trades_*.csv.gz` (fill prices), `data/meta/exchangeInfo_*.json`, `data/meta/venues/`, `data/meta/ecb_eurusd.csv`, and all Minara materials listed above. `data/raw` and `data/cache` were never tracked.

## Privacy

Tracked files were scanned for private filesystem paths, e-mail addresses and credentials before publication. The public snapshot is a fresh history authored under the publication identity.
