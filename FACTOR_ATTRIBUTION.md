# Discovery 031 · Factor and economic attribution

Sources: `results/{dev,val}/factor_ic_*.csv`, `factor_correlations.csv`, `summary.csv`, `per_symbol_*.csv` and `results/robustness/`. Universe B; portfolio figures are 0.65×, €10k, Base cost.

## 1. Rank information coefficients

The forward return is execution-consistent: 1h VWAP at D 00:00–01:00 to the same hour on D+1. Each factor is in its frozen orientation.

| Factor (orientation) | Dev mean IC | Dev t | Dev % days > 0 | 2021 | 2022 | 2023 | **Val 2024 IC** | Val t |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Momentum 4/8/15 (+) | −0.065 | −10.5 | 35% | −0.087 | −0.043 | −0.066 | −0.043 | −4.0 |
| MA20 deviation (+) | −0.061 | −9.7 | 38% | −0.084 | −0.041 | −0.059 | −0.032 | −2.9 |
| Funding 3d (−) | +0.005 | +1.2 | 51% | +0.033 | −0.015 | −0.003 | +0.029 | +3.5 |
| Volume volatility (−) | +0.068 | +14.8 | 67% | +0.066 | +0.073 | +0.065 | +0.023 | +2.8 |
| 1-day reversal (−R1) | +0.046 | +8.3 | 60% | +0.056 | +0.034 | +0.048 | +0.033 | +3.2 |
| **Composite** | **−0.001** | −0.2 | 49% | +0.012 | −0.005 | −0.010 | **−0.007** | −0.8 |

- The two "momentum-direction" factors Minara describes (custom momentum and MA deviation in its flipped direction) predict next-day relative returns with the **wrong sign** in every year of both periods. On liquid Binance perps, 1–15-day cross-sectional returns mean-revert at a one-day horizon.
- Volume volatility (negative) and 1-day reversal carry consistent positive information. Funding is weak at one day.
- The equal-weight composite has essentially zero one-day IC: two factors cancel the other three.

### Average cross-sectional rank correlations (development)

|  | mom | madev | fund(−) | volvol(−) | rev |
|---|---:|---:|---:|---:|---:|
| mom | 1 | **0.92** | 0.04 | −0.26 | −0.30 |
| madev | 0.92 | 1 | 0.05 | −0.33 | −0.25 |
| fund(−) | 0.04 | 0.05 | 1 | −0.02 | −0.04 |
| volvol(−) | −0.26 | −0.33 | −0.02 | 1 | −0.02 |
| rev | −0.30 | −0.25 | −0.04 | −0.02 | 1 |

This independently reproduces two Minara statements: momentum is "mostly redundant with the moving-average deviation signal" (ρ = 0.92), and funding is "the least correlated factor in the set".

## 2. Single-factor portfolios and ablations (development, 0.65×)

| Factor | Single, frictionless | Single, Base | Composite without it, Base |
|---|---:|---:|---:|
| Momentum | +15.7% | −2.3% | **+30.6%** (better) |
| MA deviation | +16.2% | +2.3% | **+27.9%** (better) |
| **Funding (−)** | **+50.4%** | **+31.8%** | **+4.8%** (−78%) |
| Volume volatility (−) | +11.0% | −2.6% | +19.2% |
| Reversal | +11.7% | −25.0% (turnover 399×/yr) | +14.8% |
| All five (primary) | +47.5% | +21.7% | — |

The single-factor momentum and MA portfolios are positive frictionless despite negative one-day ICs. Their holdings persist for days, and the multi-day drift of 2021 winners outweighed the one-day reversal. Volume-volatility alternatives, which were preregistered as standalone diagnostics only: the coefficient of variation (−) returned −6.1% and (+) −22.8%. The catalog-literal std of base volume (+) returned +14.0% and (−) −21.6%. The catalog-literal measure is not scale-free and mostly ranks tokens by unit price and size.

**Interpretation.** Funding is the only factor whose removal destroys the result, matching Minara's ablation claim. Two of the five disclosed factors subtract value. The preregistered fragility criterion (c), which flags a ≥50% CAGR loss when any single factor is ablated, is met.

## 3. Price versus funding (is it relative-price or carry?)

| Period | Long price | Short price | Funding cash flows | Costs | Net |
|---|---:|---:|---:|---:|---:|
| Dev 2021–23 (USDT, €10k start = 12,196 USDT) | +14,854 | +431 | **+6,930** | −12,439 | +9,776 |
| Val 2024 | −1,168 | +1,074 | **+736** | −1,673 | −1,031 |

Realized funding cash flows were 31% of gross development PnL (price 15,285 + funding 6,930). The funding *signal* also drives selection: the funding-only sleeve's PnL was 56% funding cash flow (+14,471 against +11,099 price). The strategy is a **mixture**. It holds a funding-carry core (long low-funding names, short crowded high-funding names), and the price component came overwhelmingly from the long side in the 2021 bull market. In 2024 funding cash flows stayed positive but could not cover costs.

## 4. Concentration

Top development contributors (net USDT): LUNA +4,632, GALA +3,531, SOL +2,580, TRB +1,988, RUNE +1,908. All are 2021 high-flyers held long. Worst: UNFI −3,715, STORJ −1,406, REN −1,377. **Removing the five top contributors from eligibility before ranking** cuts development CAGR from 21.7% to **4.8%**, with MDD 58%. In validation the same exclusion gives −0.2%. The development edge rests on a handful of 2021 names.

## 5. Regime, beta and tails

- BTC beta: −0.03 in development and −0.06 in 2024. Development beta to the equal-weight Universe B long basket is −0.04 (correlation −0.15). The book is market-neutral in the beta sense, matching Minara's 0.03.
- Regime, by the BTC 60-day trend known at the signal: the mean daily return was +15.6 bp in up-trend days and −4.2 bp in down-trend days in development. In 2024 it was +8.5 bp up and −21.6 bp down.
- Worst day −13.6% (2022-06-08, 0.65×). Worst 2024 day −5.4% (2024-02-28). The worst-hour stress bound puts 0.65× development drawdown at 59%. Maintenance-margin utilization peaked at 7.5% (0.65×) and 26% (1.3×). No liquidation occurred.
- Long and short exposure stayed balanced: average long 0.324×, short 0.325× at 0.65×.
