# Discovery 031 · Stage 1 — historical data feasibility

**Result: STAGE1_PASS.** Every required input was obtained from Binance's official public archive, inside the permitted observation boundary, with publisher checksums. No paid data was used.

## Acquisition

| Input | Source | Coverage | Records |
|---|---|---|---|
| 1h OHLCV + quote volume, all USDT-margined perps incl. delisted and `…SETTLED` contracts | data.binance.vision monthly (2020-10…2024-11) + daily (2024-12-01…29) | 2020-10-01 00:00 → 2024-12-29 23:00 UTC | 373 instruments, 6,734,500 hourly rows |
| Funding settlements | data.binance.vision monthly + REST `fundingRate` (Dec 2024, `endTime` < 2024-12-30) | same | 370 instruments |
| EUR conversion | Binance spot EURUSDT 1d | 2020-10-01 → 2024-12-29 | 1,551 days, 0 missing |
| FX cross-check | ECB EUR/USD reference | 2020-10-01 → 2024-12-27 | mean \|diff\| 0.36%, max 2.1% (timing differences) |
| Spread evidence | USD-M bookTicker, 4 development dates × 6 liquidity ranks | 00:00–01:00 UTC | 24 symbol-days |
| Lot step / min notional | `exchangeInfo` snapshot 2026-11-27 | metadata only | 272 of 291 traded symbols; others rule-based |

28,169 archives passed `.CHECKSUM` verification, plus 344 REST responses and 24 bookTicker days. Hashes are listed in `data/meta/archive_sha256.tsv` and `DATA_MANIFEST.json`. **No observation at or after 2024-12-30 00:00 UTC was requested**, so the MoneyZG reserve warm-up and all 2025–2026 reserves are untouched. The parser asserts the boundary rather than filtering it.

## Integrity

| Check | Result |
|---|---|
| Duplicate hourly bars | 0 (0 conflicting) |
| Misaligned timestamps | 0 |
| Missing hours inside instrument spans | 15,988 of 6.73M (0.24%). Execution in a missing hour is not simulated, and positions are marked at the last price, counted as 840 position-hours in the primary development run |
| Zero-volume hours | 268,613, mostly post-settlement tails (see Addendum 1). No fill is possible in a zero-volume hour |
| Funding gaps > 9h inside a live span | 2 events, 2 instruments |
| Instruments without funding history | 3 `…SETTLED` contracts. They are never eligible because the rule requires ≥3 funding events, and no zero is substituted |
| 4h/1h funding intervals (2023–24) | Handled natively. The signal uses daily cumulative funding |
| Settled/delisted contracts | The archive keeps emitting flat zero-volume bars, sometimes for years (49 instruments). Corrected by Addendum 1 before any return was viewed |

## Universe coverage (signal days 2021-01-01 … 2024-12-29)

| Year | Eligible (min/median/max) | Universe B | Universe C | Universe A |
|---|---|---|---|---|
| 2021 | 76 / 111 / 129 | 76–79 | 51 | 22–26 |
| 2022 | 85 / 136 / 143 | 79 | 51 | 16–30 |
| 2023 | 141 / 179 / 231 | 79 | 51 | 30–38 |
| 2024 | 231 / 258 / 310 | 79 | 51 | 38–49 |

- B had 76–78 names on 24 days in January 2021 and 79 on the remaining 1,435. No day had fewer than 16 eligible names in any universe.
- **27 of the 77 legible published tickers never became eligible in 2021-01 → 2024-12.** 22 were first listed on Binance USD-M in 2025–2026 (e.g. HYPE, TRUMP, SYRUP, ASTER, WLFI, PUMP). Five were listed in December 2024, too late to reach 30 days of history (AERO, SPX, VIRTUAL, PENGU, FARTCOIN). MORPHO became eligible only on 2024-12-28. The published list appears to be a fixed present-day list. (Corrected 2026-11-27 after publication review; the original text said all 27 were absent before 2025.)
- Ticker reuse: Binance `LITUSDT` in 2021–24 was Litentry, while the 2026 vendor tile "LIT" may denote a different token. Universe A is therefore an approximation even as a descriptive diagnostic.

## Spread and depth evidence (execution hour, development dates)

From `results/stage1/spread_sample.csv`: the time-weighted median quoted full spread was 0.02–0.04 bp for BTC and ~0.6–6.6 bp for typical rank 10–79 names. Tick-constrained low-price tokens reached 12–16 bp (STMX, FLOW). Median top-of-book depth for rank 40–79 names was often only $200–$2,000 per side. One position at €10k × 0.65× is ≈$440, and at 1.3× ≈$880, so the thinnest names would partly walk the book. The Base 5 bp slippage assumption is plausible for the median name but optimistic for the tail. Adverse (10 bp) and Severe (20 bp) bracket it.

## Limitations

- Fills use the 00:00–01:00 UTC hourly VWAP (`quote_volume/volume`) as a proxy for a one-hour TWAP/VWAP execution. Intrahour path, queue position and market impact are not modeled beyond the slippage assumption.
- Positions are valued at the last-trade hourly close, not the mark price. A worst-hour stress (longs at the hourly low, shorts at the high) is reported as a pessimistic bound.
- Lot steps for 19 delisted instruments use a documented rule. The 5 USDT minimum notional is from the current snapshot. No order was skipped for minimum notional at either account size.
