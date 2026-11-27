# Discovery 031 · Execution, capital and venue feasibility

## 1. Capital mechanics (Binance USD-M model, development figures)

| Item | €5k, 0.325× | €5k, 0.65× | €10k, 0.65× | €10k, 1.30× |
|---|---:|---:|---:|---:|
| Initial USDT (EURUSDT 1.2196 on 2020-12-31) | 6,098 | 6,098 | 12,196 | 12,196 |
| Target notional per position (16 positions) | ≈124 | ≈248 | ≈495 | ≈991 |
| Median executed order, USDT (p10–p90; equity grows over the period) | — | 401 (58–575) | 801 (118–1,154) | — |
| Orders skipped below the 5 USDT minimum | 0 | 0 | 0 | 0 |
| Executed orders per day (avg) | ≈15 | ≈15 | ≈15 | ≈15 |
| Turnover (× equity per year) | 96 | 193 | 193 | 389 |
| Cost drag at Base 10 bp/side (% of equity per year) | ≈9.6% | ≈19.3% | ≈19.3% | ≈38.9% |
| Cost drag at Adverse 16 bp/side | ≈15.4% | ≈30.9% | ≈30.9% | ≈62.2% |
| Max maintenance-margin utilization (5% MMR) | 3.1% | 7.5% | 7.5% | 26.3% |
| Liquidations | 0 | 0 | 0 | 0 |

Median orders at €10k (≈$800) exceed the median top-of-book depth of rank 40–79 names in the spread sample ($200–$2,000), so Base slippage is not conservative for the tail of the universe. Account size barely matters otherwise. €5k and €10k results agree to within 0.3 percentage points, because rounding and minimum-notional constraints never bind at these sizes. The binding constraint is **turnover**: roughly 40% of the book is replaced every day, so each basis point of per-side cost removes ~1.9%/yr of return at 0.65×. Collateral and margin are not a constraint at 0.65× or 0.325×. A daily automated rebalance of ~15 orders, funding monitoring and delisting handling are operationally modest, but they require an always-on execution process and API access to a perpetuals venue.

## 2. Venue availability for a France-resident retail account

| Venue | Contracts | Status for this account (2026-11-27) | Costs (retail, base tier) | Notes |
|---|---|---|---|---|
| **Binance USD-M** (historical data source) | All Universe B names | Secondary press reports state Binance stopped spot, margin and futures trading for French users from 2026-07-01 after missing the MiCA deadline (crypto.news, coingape, parameter.io). **Not verified against primary Binance or AMF text.** Treat as unavailable | Regular 2 bp maker / 5 bp taker | The backtest venue cannot be assumed deployable |
| **Hyperliquid** | 179 active perps. 64 of the 79 end-2024 Universe B names are listed now | On-chain, non-custodial. The legality of retail perpetuals access from France was not established here and is not circumvented | 1.5 bp maker / 4.5 bp taker. Minara's own route charges 3/6 bp | Hourly funding with different levels and caps than Binance. Thinner books on mid-tier alts. Smart-contract, oracle and ADL risk |
| **Lighter** | 246 markets (perp + spot). ≤43 Universe B names active | As Hyperliquid, unverified for France | 0 bp for standard accounts (published API fees). Minara route 2 bp | 2025 venue with no history overlapping the development or validation period |

No venue has both (a) verified lawful access for this account and (b) price and funding history overlapping 2021–2024 for the full universe. The strategy's development edge is concentrated in **Binance funding** (FACTOR_ATTRIBUTION §2–3). Funding on Hyperliquid and Lighter is set by different mechanisms, intervals and participant mixes, so the Binance funding sleeve cannot be assumed to transfer. The lower nominal fees on Lighter would not rescue the result. The 2024 break-even per-side cost was ≈5 bp *including* slippage, and the spread sample shows median half-spreads of ~1–3 bp before any impact.

## 3. What a deployable version would additionally require (not pursued)

Venue-specific funding and price history for the target venue, re-estimation of the funding factor there, verified lawful access, and a fresh prospective OOS window. None is justified, because the Binance reconstruction itself fails the drawdown and validation gates.
