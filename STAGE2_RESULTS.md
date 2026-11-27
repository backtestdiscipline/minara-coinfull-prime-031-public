# Discovery 031 · Stage 2 — economic reconstruction results

All figures come from `results/{dev,val}/summary.csv`, produced by `scripts/run_period.py`. The configuration is the frozen primary (momentum +, MA-deviation +, funding −, volume-volatility −, reversal −), Universe B unless stated, relative 8% tolerance, and fills at the 00:00–01:00 UTC hourly VWAP. Each period starts a fresh account. Accounting reconciles to within 1e-9 USDT on every run (`recon_error`, `attrib_error`). The bounded orientation search selected the primary itself (§4), so no other candidate exists.

## 1. Required performance table — primary, Universe B

### Development 2021-01-01 → 2024-01-01 (3.0 years)

| Metric | 1.30× €10k Base | **0.65× €10k Base** | **0.65× €5k Base** | 0.65× €10k Adverse | 0.325× €10k Base |
|---|---:|---:|---:|---:|---:|
| Initial equity (EUR) | 10,000 | 10,000 | 5,000 | 10,000 | 10,000 |
| Terminal equity (EUR) | 31,157 | **19,971** | **10,014** | 14,195 | 15,300 |
| Total net return (USDT) | +181.1% | +80.2% | +80.7% | +28.1% | +38.0% |
| CAGR, EUR | 46.1% | **25.9%** | **26.1%** | 12.4% | 15.2% |
| CAGR, constant FX | 41.1% | **21.7%** | **21.8%** | 8.6% | 11.3% |
| Max drawdown, daily | 74.7% | **48.2%** | **47.9%** | 57.0% | 26.9% |
| Max drawdown, hourly | 79.7% | 49.2% | 49.0% | 57.5% | 27.4% |
| Worst-hour stress MDD (bound) | 94.1% | 59.1% | 58.9% | 61.3% | 32.8% |
| Sharpe / Sortino (daily, 365) | 0.93 / 1.42 | 0.90 / 1.37 | 0.91 / 1.37 | 0.45 / 0.67 | 0.91 / 1.38 |
| Calmar | 0.55 | 0.45 | 0.46 | 0.15 | 0.42 |
| BTC beta (daily) | −0.07 | −0.03 | −0.03 | −0.03 | −0.02 |
| Long-side price PnL (USDT) | +27,755 | +14,854 | +7,456 | +14,410 | +7,286 |
| Short-side price PnL | +13,756 | +431 | +222 | +170 | −589 |
| Funding PnL | +22,649 | +6,930 | +3,456 | +5,769 | +2,675 |
| Trading costs (fees + slippage) | 42,076 | 12,439 | 6,215 | 16,927 | 4,735 |
| Turnover (× avg equity per year) | 389 | 193 | 193 | 194 | 96 |
| Executed orders | 16,614 | 16,422 | 16,455 | 16,449 | 16,376 |
| Average gross exposure | 1.300 | 0.649 | 0.648 | 0.649 | 0.323 |
| Max maintenance-margin utilization (5% MMR) | 26.3% | 7.5% | 7.5% | 7.5% | 3.1% |
| Break-even cost per side (CAGR = 0 / = 8%) | 18.9 / 16.9 bp | **20.2 / 16.3 bp** | — | — | — |

The initial USDT balance is the EUR amount × EURUSDT on 2020-12-31. EUR CAGR exceeds constant-FX CAGR because the euro weakened against USDT over the period. No liquidation, no minimum-notional skip, 40 unfilled orders (zero-volume first hour, retried) and 5 forced delisting closes occurred.

### Validation 2024-01-01 → 2024-12-30 (opened once, frozen primary)

| Metric | 1.30× €10k Base | **0.65× €10k Base** | **0.65× €5k Base** | 0.65× €10k Adverse | 0.325× €10k Base |
|---|---:|---:|---:|---:|---:|
| Terminal equity (EUR) | 8,115 | **9,534** | **4,773** | 8,536 | 10,057 |
| CAGR, EUR | −18.9% | **−4.7%** | **−4.5%** | −14.7% | +0.6% |
| CAGR, constant FX | −22.9% | **−9.4%** | **−9.3%** | −18.9% | −4.4% |
| Max drawdown, daily / hourly | 64.3% / 65.6% | **38.8% / 39.9%** | 38.7% / 39.8% | 44.1% / 45.1% | 21.4% / 22.1% |
| Sharpe / Sortino | −0.33 / −0.46 | −0.31 / −0.43 | −0.31 / −0.42 | −0.80 / −1.07 | −0.34 / −0.46 |
| BTC beta | −0.12 | −0.06 | −0.06 | −0.06 | −0.03 |
| Long / short price PnL (USDT) | −2,497 / +1,502 | −1,168 / +1,074 | −576 / +535 | −1,144 / +918 | −566 / +599 |
| Funding PnL | +1,180 | +736 | +368 | +692 | +409 |
| Trading costs | 2,698 | 1,673 | 835 | 2,541 | 925 |
| Turnover (× equity / yr) | 376 | 187 | 187 | 187 | 93 |
| Executed orders | 5,448 | 5,369 | 5,373 | 5,366 | 5,322 |
| Frictionless CAGR (const FX) | +12.9% | +9.5% | — | — | +4.9% |
| Break-even cost per side | — | ≈5 bp (interpolated between 0 and 5 bp runs) | — | — | — |

Monthly returns: `results/{dev,val}/monthly_returns_primary_B_G0.65_c10_10k.csv`. 49% of development months and 33% of validation months were positive (constant FX).

## 2. Calendar-year profile (fresh €10k account each year, 0.65×)

| Year | Frictionless | Base 10 bp | Adverse 16 bp | Base MDD | Funding PnL | Long / short price PnL |
|---|---:|---:|---:|---:|---:|---:|
| 2021 | +199% | **+143%** | +116% | 11.2% | +2,609 | +22,554 / −3,158 |
| 2022 | −23% | **−36%** | −43% | 40.3% | +475 | −5,995 / +3,140 |
| 2023 | +39% | **+16%** | +4% | 16.0% | +1,739 | +4,458 / −2,521 |
| 2024 (validation) | +10% | **−9%** | −19% | 38.8% | +736 | −1,168 / +1,074 |

The entire multi-year development return is a 2021 phenomenon. Excluding 2021, the strategy failed the 8% hurdle at Base in 2022 and 2024 and failed the drawdown limit in 2022, 2023 and 2024.

## 3. Universe and survivorship comparison (0.65×, Base)

| Universe | Dev CAGR (const FX) | Dev MDD | Val CAGR (const FX) | Val MDD | Frictionless dev / val |
|---|---:|---:|---:|---:|---:|
| A — published 77 tickers, as available | −0.4% | 42.8% | +2.2% | 20.7% | +14.7% / +20.6% |
| **B — PIT top-79 liquidity (primary)** | **+21.7%** | **48.2%** | **−9.4%** | **38.8%** | +47.5% / +9.5% |
| C — PIT top-51 liquidity | +36.6% | 29.9% | −10.0% | 36.6% | +63.1% / +7.4% |

Retrospective selection did not help in development: Universe A did worst. This is unlike the vendor's curve. In 2024 Universe A was the only one positive after costs (+2.2%), still far below the hurdle. The published basket's apparent 2024–2026 strength cannot be assessed without opening reserved data.

## 4. Bounded orientation investigation (development, B, 0.65×, €10k)

| Funding | Vol-vol | Reversal | Base CAGR | Adverse CAGR | MDD | Sharpe |
|---|---|---|---:|---:|---:|---:|
| **−** | **−** | **− (primary)** | **21.7%** | **8.6%** | **48.2%** | **0.90** |
| − | + | − | 17.6% | 5.9% | 55.8% | 0.70 |
| − | − | + | −11.4% | −23.7% | 62.9% | −0.29 |
| − | + | + | −19.5% | −29.4% | 64.1% | −0.59 |
| + | − | − | −19.5% | −28.7% | 56.2% | −0.69 |
| + | + | − | −14.3% | −22.3% | 53.7% | −0.36 |
| + | − | + | −29.7% | −39.2% | 72.6% | −1.10 |
| + | + | + | −29.1% | −37.8% | 72.3% | −0.95 |

The preregistered criterion (highest development Sharpe) selects the primary. Only the two negative-funding, negative-reversal configurations are profitable. Every positive-funding configuration loses. The candidate remains a single structure, and its validation result is reported in §1.

## 5. Execution and tolerance diagnostics (0.65× unless stated)

| Variant | Dev CAGR (const FX) | Dev MDD | Val CAGR | Val MDD |
|---|---:|---:|---:|---:|
| Primary (1h VWAP 00:00–01:00, 8% relative tolerance, 10 bp) | 21.7% | 48.2% | −9.4% | 38.8% |
| Zero tolerance | 21.4% | 48.6% | −10.0% | 38.9% |
| Fill one hour later (01:00–02:00 VWAP) | 28.6% | 42.5% | −8.8% | 38.4% |
| Fill at the signal close (vendor-style), 10 bp | 13.4% | 52.7% | −8.7% | 39.3% |
| Fill at the signal close, **2 bp** (Minara engine default fee) | 32.5% | 42.7% | +6.0% | 33.0% |
| 1.3×, docs-literal absolute 8-point band | 83.7% | 59.3% | −32.7% | 70.5% |
| 1.3×, vendor-style close fill, 2 bp | 65.7% | 69.2% | +6.5% | 56.2% |

- The 8% tolerance barely matters (it saves 1.5% of turnover), consistent with Minara's own remark.
- The docs-literal absolute band leaves losing longs unexited: average gross rose to 2.87× against the 1.3× target. It is not a plausible reading of the published ≈1.29× average exposure.
- Under Minara's engine default of 2 bp with same-close fills, the reconstruction looks far better (1.3×: +65.7%/yr in development), which illustrates how much the headline numbers depend on cost assumptions.

## 6. Benchmarks (identical engine, costs and funding; constant FX)

| Benchmark | Dev CAGR | Dev MDD | Val CAGR | Val MDD |
|---|---:|---:|---:|---:|
| Cash | 0% | 0% | 0% | 0% |
| BTCUSDT perp 1× long | −2.6% | 80.5% | +97.4% | 30.0% |
| Equal-weight Universe B long 1× | +18.1% | 87.4% | −11.0% | 63.3% |
| Simple momentum (15-day) long-short 0.65× | +11.7% | 40.4% | −16.1% | 26.9% |
| Simple funding-ranked long-short 0.65× | **+31.8%** | 27.4% | **−16.5%** | 38.1% |
| Random ranking, 20 seeds, 0.65× | −36.7% mean (−43.6% to −25.3%) | 75.9% mean | −35.1% mean (−48.0% to −11.1%) | 37.0% mean |

The random-ranking benchmark shows the cost of the turnover alone: about −35%/yr at Base. The primary clears it by ~58 points in development and ~26 points in 2024. The ranking therefore carries real cross-sectional information. That information is not large enough to pay for the turnover with the drawdown control required.

## 7. Uncertainty (stationary block bootstrap, mean block 20 days, 5,000 reps, seed 31; constant-FX daily returns)

| Series | CAGR p05 | p50 | p95 | P(CAGR ≥ 8%) | P(CAGR > 0) |
|---|---:|---:|---:|---:|---:|
| Dev, 0.65× Base | −8.4% | 21.4% | 63.2% | 0.75 | 0.87 |
| Dev, 0.65× Adverse | −18.2% | 8.4% | 45.5% | 0.51 | 0.68 |
| Val, 0.65× Base | −46.2% | −11.0% | 58.9% | 0.29 | 0.37 |
| Val, 0.65× Adverse | −51.9% | −20.3% | 42.5% | 0.20 | 0.26 |

The development bootstrap resamples blocks across a sample dominated by 2021, so it overstates the reliability of the positive mean. The calendar-year table is the more honest summary.

## 8. Comparison with Minara's published statistics

Minara's equity curve (Figure 4, read visually) shows ≈$10k → ≈$75–80k over 2021–2023 at 1.3×, i.e. ≈+95%/yr. The closest reconstruction, Universe A at 1.3× with Base costs, returned −3.8%/yr (frictionless +27%). Universe B at 1.3× returned +41% at Base, and +66% with the vendor-style 2 bp same-close assumption. For 2024 Minara shows ≈+125%. Our reconstructions range from −23% (B, Base) to +42% (A, frictionless). The periods match, but the universe, orientations, fill timing and costs cannot be matched, so the gap is not attributable to a single cause. The reconstruction does reproduce three qualitative features: a large 2021 gain, a flat-to-negative 2022–2023, and a daily fill count of the same order (≈15/day here against 24,413 fills over 5.6 years ≈ 12/day for Minara).
