# Discovery 031 · Minara CoinFull Prime — independent replication

**Status: STOP — FRAGILE_FACTOR_SELECTION** (2026-11-27). The drawdown and validation gates also fail. See `FINAL_REPORT.md`.

The study tests whether Minara's published five-factor, long-8/short-8 crypto perpetual strategy contains an executable edge for a €5k–€10k account. The test uses point-in-time Binance USD-M data from 2021–2024, executable hourly accounting, actual funding and explicit costs.

| Document | Content |
|---|---|
| `SOURCE_AUDIT.md` | What Minara disclosed, with URLs, hashes and extracts |
| `REPLICATION_SPEC.md` | Every parameter classified VERIFIED / INFERRED / ASSUMED / UNKNOWN |
| `PREREGISTRATION.md` | Frozen rules, gates and bounded orientation search (commit `e585108`, before data) |
| `ADDENDUM-1.md` | Delisting detection under the archive's zero-volume tail convention (before any return was viewed) |
| `DATA_MANIFEST.json`, `data/meta/archive_sha256.tsv` | Sources, boundaries and per-archive SHA-256 |
| `STAGE1_FEASIBILITY.md` | Coverage, integrity and spread evidence |
| `STAGE2_RESULTS.md` | Performance tables, universes, orientation search, diagnostics, benchmarks, bootstrap |
| `FACTOR_ATTRIBUTION.md` | ICs, correlations, ablations, funding versus price, concentration |
| `EXECUTION_FEASIBILITY.md` | Capital mechanics, costs and venue availability |
| `FINAL_REPORT.md` | Decision |
| `PUBLICATION_RIGHTS_REVIEW.md` | What is published, what is withheld and why |
| `results/` | Machine-readable summaries, daily/hourly equity, trade ledgers, per-symbol PnL, figures |

## Reproduce

```sh
uv venv .venv --python 3.11 && uv pip install --python .venv/bin/python numpy pandas scipy matplotlib pytest pyarrow
python3 scripts/list_symbols.py klines data/meta/symbols_klines.json   # name inventory (optional; committed)
python3 scripts/inventory.py                                            # per-symbol month lists
mkdir -p data/raw
python3 scripts/download_curl.py plan > /tmp/cfp.cfg && curl -s -Z --parallel-max 32 --retry 4 -f --remove-on-error -K /tmp/cfp.cfg
python3 scripts/download_curl.py verify                                 # publisher checksums
python3 scripts/download.py                                             # skips verified archives; fetches Dec-2024 funding via bounded REST
.venv/bin/python -I scripts/build_panel.py
.venv/bin/python -m pytest -q tests
.venv/bin/python scripts/coverage.py && .venv/bin/python scripts/spreads.py
.venv/bin/python scripts/run_period.py dev && .venv/bin/python scripts/run_period.py val
.venv/bin/python scripts/factor_analysis.py dev && .venv/bin/python scripts/factor_analysis.py val
.venv/bin/python scripts/robustness.py && .venv/bin/python scripts/figures.py && python3 scripts/manifest.py
```

`scripts/download.py` holds the hard observation boundary: nothing at or after 2024-12-30 00:00 UTC is requested, and the parser asserts it. Raw archives (`data/raw`) and derived panels (`data/cache`) are ignored by Git and regenerated from the commands above. Everything is deterministic (fixed seeds: random benchmarks 0–19, bootstrap 31).

## Code

- `cfp/signals.py`: daily bars, causal factors, universes, z-scores, long/short weights.
- `cfp/engine.py`: hourly-marked USDT-margined accounting (fills, tolerance, minimum notional, funding, delisting, margin, liquidation, attribution).
- `cfp/metrics.py`: CAGR, drawdowns, Sharpe/Sortino/Calmar, beta, EUR conversion, block bootstrap.
- `tests/test_engine.py`: 20 synthetic fixtures (prices, costs, funding sign and timing, flips, tolerance, delisting, liquidation, minimum notional, z-scores, ranking ties, funding window boundaries, signal and engine causality under future modification, MDD, EUR conversion).
