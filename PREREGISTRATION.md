# Discovery 031 · Preregistration

Frozen 2026-11-27 UTC, before any strategy return, factor return or IC was computed. Only the source audit, symbol name inventory and data-coverage checks preceded this freeze. Any later change is an addendum recorded with its reason and is not applied retroactively to the primary result.

## 1. Observation boundary

- **Permitted market data:** 2020-10-01 00:00 to 2024-12-30 00:00 UTC exclusive. The MoneyZG BTCUSDT reserve warm-up begins 2024-12-30 06:20. Binance intrahour validation begins 2025-01-01, DAR(4) 2025-03-18, and Kraken, OKX and Hyperliquid reserves lie in 2025–2026. December 2024 klines are taken from daily files for Dec 1–29 only. December 2024 funding comes from the REST endpoint with `endTime` < 2024-12-30 00:00. No 2025–2026 market observation is downloaded.
- **Development:** signals 2021-01-01 to 2023-12-31. Terminal liquidation at the 2024-01-01 00:00 price, i.e. the close of the last 2023 hourly bar.
- **Historical validation:** a fresh account from 2024-01-01 00:00 to terminal liquidation at the close of the 2024-12-29 23:00 bar. Validation is run once for the frozen primary and, if selected, for one frozen orientation candidate. It is not used for tuning.
- **Reserved:** 2025-01-01 onward, including the vendor's 2025–2026 period and the post-publication window. Not opened.

## 2. Universes

- **Instrument set:** symbols matching `[0-9A-Z]+USDT` or `…USDTSETTLED` in the archive. Excluded: dated futures, non-USDT margin, stablecoin or fiat bases (USDC, BUSD, TUSD, USDP, DAI, FDUSD, USDE, USD1, EUR, AEUR, GBP), and index products (BTCDOM, DEFI, BLUEBIRD, FOOTBALL). The exclusion list is final except for an addendum identifying further non-crypto index or stable products from names alone.
- **A (descriptive):** the 77 legible published tickers (`universe/universe_A_published.csv`), subject to the eligibility rules. No liquidity ranking. Labeled look-ahead and survivorship biased.
- **B (primary):** eligible instruments ranked by trailing-30-day median daily quote volume (days D−30…D−1, valid days only). Top 79.
- **C (robustness):** the same as B, top 51.
- The current `exchangeInfo` listing is used only for lot step and minimum notional, never for eligibility.

## 3. Primary reconstruction (frozen)

Factors, standardization, timing, execution, tolerance and edge cases are as in `REPLICATION_SPEC.md`. Orientations: momentum +, MA-deviation +, funding −, volume volatility −, reversal − (`−R1`).

## 4. Accounting and execution

- Accounts: €5,000 and €10,000, converted to USDT at the Binance spot EURUSDT close of the day before the period starts. EUR results use the daily EURUSDT close. Constant-FX results use the start rate. ECB EUR/USD is a cross-check only.
- Exposure G ∈ {1.30, 0.65, 0.325}, each simulated in full. **G = 0.65 is the primary acceptance candidate.** 1.30 is the original reconstruction and 0.325 a sensitivity case. The relative tolerance is unchanged across G. The docs-literal absolute 8-point band diagnostic runs at G = 1.30 only.
- Costs per executed side (fee + spread/slippage): Low 4+1 = 5 bp, **Base 5+5 = 10 bp**, **Adverse 6+10 = 16 bp**, Severe 6+20 = 26 bp. They are charged on the actual traded notional at the fill price, including both legs of a flip.
- Lot step from current `exchangeInfo` if listed, otherwise the power of ten nearest to 0.1 USDT of notional at the first observed price. A non-exit order below 5 USDT notional is skipped. Full exits are exempt (reduce-only).
- Funding: `cash −= qty × P × rate` at each settlement. A long pays positive funding. P is the hourly close ending at the settlement. Missing funding events for held positions are counted and reported, not silently zeroed.
- Margin: maintenance = 5% × gross notional (an ASSUMED conservative uniform rate). Liquidation occurs if hourly-close equity ≤ maintenance, with an additional 1.25% fee. A worst-hour stress uses longs at the hourly low and shorts at the hourly high simultaneously.
- Daily MDD uses 00:00 UTC marks. Intraday MDD uses hourly closes.

## 5. Decision gates (Universe B, G = 0.65, primary VWAP execution)

| Gate | Requirement |
|---|---|
| G1 | Development net CAGR ≥ 8% in EUR **and** constant-FX, for €5k and €10k, Base costs |
| G2 | Development hourly MTM MDD ≤ 15%, Base costs |
| G3 | Development net CAGR > 0, Adverse costs |
| G4 | 2024 validation meets G1–G3 with the same frozen configuration |
| G5 | Not survivorship-dependent: B itself passes. A passing alone does not count |
| G6 | Not fragile (see §6) |

GO — INDEPENDENT_OOS_VALIDATION requires G1–G6. Otherwise the decision uses the first applicable STOP code, in this order: MATERIAL_ACCOUNTING_UNCERTAINTY, NEGATIVE_DEVELOPMENT_ECONOMICS (Base net ≤ 0), EXECUTION_COST_DOMINATED (gross ≥ 8% but Base fails), SURVIVORSHIP_DEPENDENT_EDGE (A passes, B fails), FRAGILE_FACTOR_SELECTION, INSUFFICIENT_ECONOMIC_EVIDENCE (positive but below the hurdles).

## 6. Bounded orientation investigation (development only)

- Funding, volume-volatility and reversal orientations are unresolved, giving 2³ = 8 combinations. Momentum + and MA-deviation + are not searched (source-supported).
- Configuration: Universe B, G = 0.65, €10k, Base costs, development period.
- **Selection criterion:** the highest development Sharpe of daily USDT net returns. Ties go to the primary.
- All 8 configurations are reported. At most one is frozen and taken to validation, and it is labeled "development-selected, not the primary reconstruction."
- **Fragile** if the selected configuration either (a) is the only one of 8 with Base net CAGR ≥ 8%, (b) has Adverse net CAGR ≤ 0, or (c) loses ≥ 50% of its Base development CAGR when any single factor is ablated.
- No search over horizons, holdings count, leverage, tolerance, universe size or factor weights.
- Volume-volatility alternatives (coefficient of variation of quote volume; catalog-literal std of base volume) are evaluated **only** as standalone-factor diagnostics.

## 7. Diagnostics and benchmarks (reported, not selected on)

Zero tolerance; docs-literal absolute tolerance (G = 1.3); fill one hour later (01:00–02:00 VWAP); vendor-convention fill at the signal close; Universes A and C; single-factor portfolios; leave-one-factor-out ablations; factor rank IC and factor correlations; per-asset contribution and results excluding the top 5 contributors; by year and BTC regime; BTC and equal-weight-market beta; long and short legs; funding versus price PnL. Benchmarks: BTCUSDT perpetual 1× long; equal-weight eligible B long-only (daily, relative tolerance); cash (0%); simple cross-sectional momentum (15-day return only); simple funding-ranked long-short (funding factor only); 20 random-ranking portfolios with seeds 0–19 (`numpy.random.default_rng(seed)`). All trading benchmarks use the same execution, cost and funding engine. Uncertainty: stationary block bootstrap of daily returns, mean block 20 days, 5,000 replications, seed 31.
