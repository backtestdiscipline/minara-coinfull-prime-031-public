# Discovery 031 · Replication specification

Status key: **VERIFIED** = explicitly documented by Minara; **INFERRED** = reasonably supported by Minara evidence; **ASSUMED** = chosen by this study for reconstruction; **UNKNOWN** = unresolved. Evidence citations refer to `SOURCE_AUDIT.md`.

## Replication class

**Exact replication is not feasible.** The strategy code is encrypted, two universe tickers are illegible, three factor orientations, the volume-volatility formula, the funding aggregation, the fill timing, the cost settings and the tolerance unit are undisclosed. This study delivers:

1. **Structural reconstruction (Universe A, descriptive only):** the published 77-ticker basket with the disclosed architecture and documented engine semantics where available. It is look-ahead and survivorship biased by construction.
2. **Independently investable point-in-time implementation (Universes B and C):** the same mechanism on causally selected liquid Binance USDT perpetuals, with executable accounting. **This is the decision-relevant object.**

Neither is described as an exact replication.

## Parameter table

| # | Parameter | Value used | Status | Basis |
|---|---|---|---|---|
| 1 | Venue/data | Binance USD-M USDT-margined perpetuals | VERIFIED | Article; docs "Crypto: Binance Futures data" |
| 2 | Universe size | 79 | VERIFIED | Article, Fig. 2 |
| 3 | Universe membership | 77 legible tickers (A); 2 unknown | INFERRED (77) / UNKNOWN (2) | Fig. 2 |
| 4 | Membership over time | Fixed present-day list | INFERRED | 79 traded symbols = universe size; 2025 listings present |
| 5 | Universe selection rule | "round-trip cost and real liquidity" | VERIFIED (wording) / UNKNOWN (formula) | Article |
| 6 | Long/short count | 8 / 8 | VERIFIED | Article |
| 7 | Weighting | Equal | VERIFIED | Article |
| 8 | Gross exposure | 1.3× (0.65 long, 0.65 short) | VERIFIED gross; equal legs INFERRED | Article; equal weights, 8 per side |
| 9 | Rebalance frequency/time | Daily at 00:00 UTC | VERIFIED | Docs: "rebalances on UTC interval boundaries" |
| 10 | Factor combination | Equal-weight mean of 5 z-scores | VERIFIED | Article |
| 11 | Momentum horizons | 4, 8, 15 days | VERIFIED | Article |
| 12 | Momentum return definition | `C(t)/C(t−h) − 1` | ASSUMED | Custom factor, formula undisclosed (catalog momentum entries use log returns) |
| 13 | Momentum normalization | z each horizon, average, re-z composite | ASSUMED | "return z-scores" VERIFIED; averaging and re-standardization ASSUMED |
| 14 | MA deviation | `C/SMA20 − 1`, positive orientation | INFERRED | Catalog `ma20_reversion` is the negative; article says it was used in the momentum direction |
| 15 | Funding signal | 3-day mean funding | VERIFIED (name) | Article |
| 16 | Funding aggregation | Sum of settled rates in `[t−72h, t)` ÷ 3 (average daily cumulative funding) | ASSUMED | Catalog "mean(funding, last 3d)" on a daily field of unknown aggregation; daily cumulative is invariant to 8h/4h interval changes |
| 17 | Funding orientation | Negative (low funding → long) | INFERRED (catalog default) / UNKNOWN (CoinFull) | Catalog `funding_rate_3d_mean = −mean(...)`; article: both directions tested |
| 18 | Volume-volatility formula | Sample std of ln(daily quote volume) over the 10 days to t | ASSUMED | Catalog `a191_vol_std_10d = std(volume,10d)` is not scale-free across assets; log quote volume is scale-free |
| 19 | Volume-volatility orientation | Negative (steadier volume → long) | ASSUMED / UNKNOWN (CoinFull) | Catalog's related `crypto_zoo_ltw_stdprcvol` notes steadier dollar volume "historically outperforms"; Chordia–Subrahmanyam–Anshuman (2001) |
| 20 | Reversal | `−(C(t)/C(t−1) − 1)` | ASSUMED / UNKNOWN (CoinFull) | Catalog `f_1_day_reversal`; article: "direction that survived" |
| 21 | Standardization | Cross-sectional z, population std, over eligible set | INFERRED ("z-scored") / ASSUMED (ddof, set) | Article |
| 22 | Winsorization | None | ASSUMED | Not mentioned |
| 23 | Signal timestamp | 00:00 UTC using daily bars through the prior day and funding settled strictly before 00:00 | ASSUMED | Daily boundary VERIFIED |
| 24 | Execution timestamp/price | VWAP of 00:00–01:00 UTC hour after the signal | ASSUMED | Vendor fill convention UNKNOWN; likely same-bar close (diagnostic) |
| 25 | Rebalance tolerance | 8% | VERIFIED (value) | Article |
| 26 | Tolerance semantics | Relative: retained same-side position resized only if \|current − target\| > 8% of \|target\| notional; entries, exits and flips always trade | ASSUMED | Docs describe an absolute weight-point band ("0.3–0.5%"). At 1.3×/16 = 8.125% target weight, an 8-point absolute band nearly freezes positions and leaves stale losers unexited. That is inconsistent with the observed ≈1.29× gross. UNKNOWN; the docs-literal absolute band is a diagnostic |
| 27 | Sizing equity | Mark-to-market equity at signal time | ASSUMED | UNKNOWN |
| 28 | Fees | Scenarios 4/5/6/6 bp per side | ASSUMED | Minara default 2 bp is Binance Regular maker; Binance Regular taker 5 bp |
| 29 | Slippage | Scenarios 1/5/10/20 bp per side | ASSUMED | Vendor setting UNKNOWN |
| 30 | Funding cash flows | Settled at actual Binance rates and timestamps | ASSUMED (vendor toggle UNKNOWN) | Engine toggle exists |
| 31 | Initial capital (vendor) | $10,000 | INFERRED | Fig. 1 final $549,867 at +5,398.67% |
| 32 | Live venue (vendor) | Hyperliquid or Lighter | VERIFIED (platform) / UNKNOWN (this strategy) | Docs |

## Event ordering within each UTC day D (signal time t = D 00:00)

1. Funding events with timestamp exactly `t` settle on positions held through `t`, priced at the hourly close ending at `t`.
2. Equity `E_t` is marked at the hourly closes ending at `t`, equal to the close of daily bar D−1.
3. The eligible universe and factors are computed from daily bars through D−1 and funding events with timestamps `< t`.
4. Target quantities are set from `E_t` and the reference price (close of D−1), rounded toward zero to the lot step.
5. Orders fill at the 1h VWAP `quote_volume/volume` of the D 00:00–01:00 bar. Costs are charged on executed notional.
6. Positions are marked hourly. Funding events at 08:00 and 16:00 (or the 4h schedule when applicable) settle on held quantities.

No order uses the daily close that generated its signal as its fill price, except in the explicitly labeled vendor-convention diagnostic.

## Deterministic edge-case handling

- **Zero cross-sectional variance or fewer than 2 finite values** in a factor: that factor's z is 0 for all names.
- **Missing observations:** a name is ineligible on day D unless the 20 most recent daily bars are valid, closes exist at all needed lags, and at least 3 funding events fall in `[t−72h, t)`. Valid daily bar: ≥20 of 24 hourly bars, including the 23:00 bar.
- **Ties:** sort by (score, symbol) lexicographically. Longs take the 8 highest, shorts the 8 lowest.
- **Extreme observations:** no winsorization or clipping.
- **New listings:** ineligible until 30 completed valid daily bars exist.
- **Delistings and suspensions:** a name with no valid D−1 bar is ineligible. If a held name has no fill bar, its order is not executed. If its price series ends, the position is force-closed at its last available hourly close with costs. Prices are never forward-filled for execution. Valuation carries the last price, and such hours are counted and reported.
- **Fewer than 16 eligible names:** target is flat. Days with 16–78 (B) or 16–50 (C) eligible names trade normally and are reported separately.
- **Warm-up:** the study downloads from 2020-10-01. The first signal is 2021-01-01 00:00 UTC.
