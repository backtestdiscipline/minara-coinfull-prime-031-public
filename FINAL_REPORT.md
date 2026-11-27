# Discovery 031 · Final report — Minara CoinFull Prime independent replication

**Decision: STOP — FRAGILE_FACTOR_SELECTION** (first applicable preregistered code). The drawdown gate (G2) and the validation gate (G4) fail independently, and each alone would suffice to stop. Reserved 2025–2026 observations were not opened. No live trading is warranted.

## 1. Registration and duplicate check

Registered as Discovery 031 in the research workspace. Discoveries 029 and 030 were occupied. No prior study, candidate decision or reservation covers cross-sectional multi-factor long-short crypto portfolios. The nearest are the closed multi-asset trend-following audit (time-series), Coinbase volume-confirmed momentum (single-asset) and the closed funding-carry candidates (cross-venue, not cross-sectional). Permitted market window: 2020-10-01 → 2024-12-30 00:00 UTC exclusive, ending before the MoneyZG BTCUSDT reserve warm-up (2024-12-30 06:20). All other reserves lie in 2025–2026.

## 2. What was recovered from Minara

From the article, figures, strategy-page payload and the public documentation repo (`SOURCE_AUDIT.md`):

- **Disclosed and confirmed:** Binance perpetual data; 79 names; daily ranking at UTC boundaries; long 8 / short 8; equal weight; 1.3× gross; 8% tolerance; five equally weighted z-scored factors; MA deviation used in the momentum direction.
- **Universe:** 77 of 79 tickers legible from the treemap. It appears to be a fixed present-day list: 27 of them could not enter a 2021–2024 test (22 listed only in 2025–2026, 5 in December 2024).
- **Factor catalog definitions:** `std(volume,10d)`, `−mean(funding,3d)`, `−(close−MA20)/MA20`, `−R1`.
- **Engine defaults:** a 2 bp "binance_perp tier 0" fee, which is Binance's maker rate, not taker; per-fill slippage and funding toggles; tolerance defined as an absolute target-versus-current weight difference.
- **Live routing:** Hyperliquid or Lighter, not Binance.
- **Inconsistent headline statistics:** 106.2% / 104.25% / 99.3% annualized across the article, Figure 1 and today's OG card. The OG card implies only ≈+1.3% since the 2026-08-11 figure.
- **Not disclosed:** final orientations of funding, volume volatility and reversal; the exact volume-volatility formula; funding aggregation; fill timing; cost settings; the code itself (TEE-encrypted).

## 3. Replication status

Exact replication is not feasible. The study delivers (a) a structural reconstruction on the published basket (Universe A, descriptive, survivorship-biased) and (b) an independently investable point-in-time implementation (Universes B and C), which is decision-relevant. All assumptions are classified in `REPLICATION_SPEC.md` and frozen in `PREREGISTRATION.md` (commit `e585108`, before any data or return).

## 4. Data

28,169 checksum-verified Binance archives covering 373 USDT perps, including delisted ones, plus funding for 370 instruments, EURUSDT FX, an ECB cross-check and a bookTicker spread sample. There were zero duplicates and zero misaligned bars, 0.24% missing hours and 2 funding gaps. One data-convention defect was found (settled contracts emit flat zero-volume bars) and corrected by Addendum 1 before any return was viewed. Stage 1: PASS (`STAGE1_FEASIBILITY.md`).

## 5. Frozen specification (primary)

Universe B: top 79 by trailing 30-day median quote volume among eligible USDT perps (≥30 days of history, complete signals, stable and index products excluded). Factors:

- `z(mean z(R4,R8,R15))`
- `z(C/SMA20−1)`
- `z(−3-day daily-cumulative funding)`
- `z(−std ln quote volume, 10d)`
- `z(−R1)`

Signals at 00:00 UTC from data before 00:00. Fills at the 00:00–01:00 hourly VWAP. Relative 8% tolerance. Actual funding and hourly marking. Costs of 5/10/16/26 bp per side.

## 6. Performance, Universe B (constant-FX EUR; EUR in brackets)

| | 1.30× | **0.65× (acceptance candidate)** | 0.325× |
|---|---:|---:|---:|
| Dev 2021–23 CAGR, Base | 41.1% (46.1%) | **21.7% (25.9%)** | 11.3% (15.2%) |
| Dev CAGR, Adverse | 11.9% | **8.6%** | 5.1% |
| Dev MDD daily / hourly | 74.7% / 79.7% | **48.2% / 49.2%** | 26.9% / 27.4% |
| Val 2024 CAGR, Base | −22.9% (−18.9%) | **−9.4% (−4.7%)** | −4.4% (+0.6%) |
| Val CAGR, Adverse | −38.5% | **−18.9%** | −9.6% |
| Val MDD daily | 64.3% | **38.8%** | 21.4% |
| Sharpe dev / val | 0.93 / −0.33 | 0.90 / −0.31 | 0.91 / −0.34 |

Results for €5k and €10k agree within 0.3 points. By calendar year (fresh account, 0.65×, Base): **2021 +143%, 2022 −36%, 2023 +16%, 2024 −9%**.

## 7. Gross versus net

Frictionless 0.65× returns were +47.5%/yr in development and +9.5% in 2024. Turnover is ≈190× equity per year (≈15 orders/day), so each basis point of per-side cost is a drag of ≈1.9% of equity per year (≈2.2–2.7 points of CAGR in development). Break-even per-side cost is 20.2 bp in development but **≈5 bp in 2024**. The bookTicker spread sample (four 2023 development dates) shows median half-spreads of ~1–3 bp and thin top-of-book depth for the lower half of the universe.

## 8. Funding versus price

The strategy is a **mixture dominated by a funding-carry sleeve**. Funding cash flows were 31% of gross development PnL. The funding factor alone earned +31.8%/yr (Base) with 27% MDD in development, and removing it cuts the composite to 4.8%. Momentum and MA deviation have significantly **negative** one-day ICs in every year (development t ≈ −10). Removing either one *improves* the composite. Volume volatility (−) and reversal carry positive IC, but the composite's one-day IC is ≈0. The funding sleeve itself lost 16.5% in 2024. Development profits concentrate in five 2021 longs (LUNA, GALA, SOL, TRB, RUNE). Excluding them gives a CAGR of 4.8%.

## 9. Survivorship comparison (0.65×, Base)

| Universe | Dev CAGR | Val CAGR |
|---|---:|---:|
| A (published list, as available) | −0.4% | +2.2% |
| B (PIT top-79) | +21.7% | −9.4% |
| C (PIT top-51) | +36.6% | −10.0% |

The development result is not survivorship-driven: the retrospective list did worst. The vendor's large 2024–2026 gains on its 2026 basket cannot be examined without the reserved period, and its universe contains 27 names that could not enter a 2021–2024 test (22 listed in 2025–2026, 5 in December 2024).

## 10. Accounts of €5,000 and €10,000

Positions are ≈$250 (€5k) and ≈$500 (€10k) at 0.65×. Median orders are $401 and $801. No order fell below the 5 USDT minimum. Margin utilization stayed at most 7.5% and nothing was liquidated. Capital size is not the constraint; turnover cost and drawdown are.

## 11. Execution-cost sensitivity (0.65×, €10k, constant FX)

| Per-side cost | 0 | 5 bp | 10 bp | 16 bp | 26 bp |
|---|---:|---:|---:|---:|---:|
| Dev CAGR | 47.5% | 34.0% | 21.7% | 8.6% | −10.6% |
| Val CAGR | 9.5% | −0.1% | −9.4% | −18.9% | −33.0% |

Delaying fills by one hour slightly helped (dev 28.6%, val −8.8%). Fills at the signal close were worse at equal cost.

## 12. Drawdown and margin

Development MDD at 0.65× is 48% (hourly 49%, worst-hour stress bound 59%), with a 20-month drawdown from Dec 2021 to Aug 2023. Even 0.325× has 27% in development and 21% in 2024. **No preregistered exposure meets the 15% limit in either period.** Margin is not binding (no liquidation; max utilization 7.5% at 0.65×, 26% at 1.3×).

## 13. Live execution feasibility

Secondary reports state that Binance closed all trading for French users on 2026-07-01 (unverified against primary text). Hyperliquid lists 64 and Lighter at most 43 of the end-2024 Universe B names. Their funding mechanics differ, they lack 2021–2024 history, and lawful access for this account was not established. The edge is Binance-funding-specific and does not transfer by assumption. No credible deployment route exists (`EXECUTION_FEASIBILITY.md`).

## 14. Remaining uncertainties

- Minara's exact orientations, volume-volatility formula and cost settings remain unknown. A configuration closer to Minara's might differ. The bounded 8-way search contained no positive-funding configuration that worked.
- Hourly-VWAP fills are a proxy, and slippage for the thinnest names may exceed Base.
- 2025–2026 behavior (the vendor's strongest period) is unexamined by design, and the reserves stay sealed.
- Valuation uses last-trade rather than mark prices, and a uniform 5% maintenance-margin rate is assumed.

## 15. Gate evaluation and decision

| Gate | Result |
|---|---|
| G1 Dev net CAGR ≥ 8% (EUR and constant FX, €5k and €10k, Base) | PASS (21.7–26.1%) |
| G2 Dev MDD ≤ 15% | **FAIL (48.2% daily, 49.2% hourly)** |
| G3 Dev Adverse net > 0 | PASS (8.6%) |
| G4 Validation meets G1–G3 | **FAIL (−9.4% Base, −18.9% Adverse, MDD 38.8%)** |
| G5 Not survivorship-dependent | PASS (Universe A worst) |
| G6 Not fragile | **FAIL: criterion (c), ablating funding loses 78% of Base CAGR** |

Preregistered order of STOP codes:

1. MATERIAL_ACCOUNTING_UNCERTAINTY: no. Reconciliation is exact to 1e-9 and the synthetic tests pass.
2. NEGATIVE_DEVELOPMENT_ECONOMICS: no. Development Base net is +21.7%.
3. EXECUTION_COST_DOMINATED: not the cause. The drawdown failure persists frictionless (34% development, 32% validation).
4. SURVIVORSHIP_DEPENDENT_EDGE: no.
5. **FRAGILE_FACTOR_SELECTION: yes.**

**STOP — FRAGILE_FACTOR_SELECTION.** The disclosed mechanism contains real cross-sectional information. It beats random rankings by ~26–58 points per year. But that information is a Binance funding-carry effect concentrated in the 2021 bull market. Two of the five disclosed factors work against it, it vanished after costs in 2024, and its drawdowns are three times the 15% limit at the reduced-risk exposure. It does not satisfy the capital, return and risk requirements, and independent OOS testing is not justified.

## Corrections

2026-11-27, after the publication review: §2, §7 and §9 previously said all 27 unavailable published tickers were absent before 2025. Five were listed in December 2024, too late to qualify; no result changes. §7's spread sample is from 2023 development dates, not 2024. The per-basis-point cost figure is a drag on equity, not on CAGR.
