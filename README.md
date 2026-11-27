# Minara CoinFull Prime — independent replication (Discovery 031)

Minara publishes a five-factor crypto strategy, CoinFull Prime, that ranks 79 Binance perpetuals daily, goes long the top 8 and short the bottom 8 at 1.3× gross, and reports +5,699.9% (106.2% CAGR, −28.9% maximum drawdown) for 2021-01-01 to 2026-08-11. This study asked whether the disclosed mechanism holds an executable edge for a €5,000–€10,000 account with an 8% annual return hurdle and a 15% drawdown limit.

**Result.** The answer was no: `STOP — FRAGILE_FACTOR_SELECTION`. The test used a point-in-time Binance USD-M universe (top 79 by trailing liquidity) at 0.65× gross, 10 bp per side, first-hour VWAP fills and actual funding.
- 2021–2023 returned +21.7% a year at constant FX, but with a 48% drawdown. All of it came from 2021 (+143%); 2022 lost 36% and 2023 gained 16%.
- 2024 validation, opened once, lost 9.4% with a 39% drawdown.
- No tested exposure met the 15% drawdown limit.
- Funding is the only load-bearing factor (ablating it removes 78% of the return). Two of the five disclosed factors predict with the wrong sign.
- 2025–2026 observations were reserved and not opened.

Read the [publication](https://backtestdiscipline.com/research/minara-coinfull-prime/), the [final report](FINAL_REPORT.md) and the [frozen preregistration](PREREGISTRATION.md).

## How the study is organised

| Stage | Records |
| --- | --- |
| Source recovery | [SOURCE_AUDIT.md](SOURCE_AUDIT.md), [REPLICATION_SPEC.md](REPLICATION_SPEC.md), [universe/](universe/) |
| Freeze (before any data) | [PREREGISTRATION.md](PREREGISTRATION.md) |
| Data | [STAGE1_FEASIBILITY.md](STAGE1_FEASIBILITY.md), [DATA_MANIFEST.json](DATA_MANIFEST.json), [data/meta/](data/meta/), [ADDENDUM-1.md](ADDENDUM-1.md) |
| Results | [STAGE2_RESULTS.md](STAGE2_RESULTS.md), [FACTOR_ATTRIBUTION.md](FACTOR_ATTRIBUTION.md), [EXECUTION_FEASIBILITY.md](EXECUTION_FEASIBILITY.md), [results/](results/) (aggregate record: [results/publication/result.json](results/publication/result.json)) |
| Decision | [FINAL_REPORT.md](FINAL_REPORT.md), [STATUS.md](STATUS.md), [PUBLICATION_RIGHTS_REVIEW.md](PUBLICATION_RIGHTS_REVIEW.md) |
| Code and tests | [cfp/](cfp/), [scripts/](scripts/), [tests/](tests/); reproduction steps in [STUDY_README.md](STUDY_README.md) |

The study was designed, implemented and run with an AI coding agent under my direction. No third party audited it.

## What is not included

This is a fresh public snapshot of the private study repository at commit `e798de2e981af0ba3781a915f8df723c1d659748`, not its Git history. Every file is byte-identical to that commit except three. This `README.md` is new, and the study's own README is included unchanged as `STUDY_README.md`. `LICENSE` and `NOTICE` are added.

**Withheld files.**
- Minara's copyrighted material (`sources/`: the article HTML, figures, strategy-page payload, factor-catalog extracts and documentation copies). `SOURCE_AUDIT.md` lists their URLs and SHA-256 hashes.
- Raw provider payloads: `data/meta/exchangeInfo_2026-11-27.json`, `data/meta/venues/`, `data/meta/ecb_eurusd.csv`.
- Trade ledgers with fill prices: `results/*/trades_*.csv.gz`.
- Binance archives and derived price panels (`data/raw`, `data/cache`). These were never tracked; the scripts re-download them from data.binance.vision and verify the publisher checksums listed in `data/meta/archive_sha256.tsv`.

**Rerunning.** The pipeline in `STUDY_README.md` regenerates every result from public Binance archives. The archive hashes pin the inputs. `exchangeInfo` is needed only for lot steps; download it yourself or let the rule-based fallback apply. Expect small differences if you skip it.
