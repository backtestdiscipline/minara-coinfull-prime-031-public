# Discovery 031 · Source audit — Minara CoinFull Prime

Retrieval date: 2026-11-27 UTC. Only publicly served pages, images and the public GitHub documentation were read. No login, private API, strategy code or follower-only view was accessed. The strategy code is stated to be encrypted and run inside a TEE (`technology/data-security.md`), so the exact implementation is not publicly recoverable.

## Retrieved artifacts

| Artifact | URL | Local copy | SHA-256 |
|---|---|---|---|
| Blog article (HTML) | https://minara.ai/blog/coinfull-prime-official-team-strategy/ | `sources/raw/blog.html` | `66cdc5d3…490e1` |
| Article text extract | (derived) | `sources/article_text.txt` | `8c969dbf…889c2` |
| Strategy page (HTML, Next.js payload) | https://minara.ai/app/strategy/detail/pub_1786434945558_g9mzox | `sources/raw/strategy_page.html` | `152529d6…65294` |
| Engine setting strings (extract) | (derived from strategy page payload) | `sources/engine_strings_extract.json` | `2f556b4d…a33` |
| Factor catalog, 516 entries (extract) | (derived from strategy page payload) | `sources/factor_catalog_full.json`, `factor_catalog_extract.json` | `81947e88…c81`, `d917f11b…4c` |
| Figure 1 — performance summary | https://minara.ai/blog/content/images/2026/08/figure-01-1.jpg | `sources/images/` | `8334e2cf…f50a` |
| Figure 2 — universe composition | …/figure-02-1.jpg | `sources/images/` | `77f1cb67…6ed2e` |
| Figure 3 — per-symbol realized PnL | …/figure-03-1.jpg | `sources/images/` | `3f2a1959…b957` |
| Figure 4 — equity curve 2021–2026 | …/figure-04-1.jpg | `sources/images/` | `4dcbfc16…f76c` |
| Strategy OG card (current stats) | https://api.minara.ai/api/og/strategy/pub_1786434945558_g9mzox?v=fb3eafb75265d2e6 | `sources/images/og_strategy.png` | `394ae035…d1b8` |
| Minara Documentation repo | https://github.com/Minara-AI/Documentation @ `53304a31d46046dd81db9a4ea77980b5fff2f57d` (2026-11-06) | `sources/docs_extract/` (4 files) | cross-sectional page `f0f17638…a55a9`; fees `b317c33c…64f2` |

Full hashes are in `DATA_MANIFEST.json`.

## Facts recovered

### Article (published 2026-08-12)

- "79-asset universe of liquid Binance perpetual futures … selected by round-trip cost and real liquidity, rather than simply by open interest ranking."
- "Each day, the strategy ranks the universe, goes long the top 8 assets, and goes short the bottom 8 assets. Positions are equal-weighted, with submitted gross exposure of 1.3x and an observed average exposure of roughly 1.29x."
- "8% rebalance tolerance, chosen after scanning tolerance levels from 0% to 12% … did less to reduce turnover than we first expected. Its larger effect was behavioral: it stopped the strategy from trimming its own winners too aggressively." The tolerance was therefore itself selected in-sample.
- Factors: "Each factor is z-scored, then the five normalized values are equally weighted":
  1. "4-day, 8-day, and 15-day return z-scores".
  2. "20-day moving-average deviation … useful here in the direction that behaved more like short-horizon momentum."
  3. "3-day average funding rate … largest marginal contributor in ablation tests."
  4. "10-day volume volatility: the next most useful contributor."
  5. "1-day reversal: used only in the direction that survived standalone raw-versus-flipped testing."
- "For every factor we used here, we tested both the raw and flipped direction before letting it into the final composite." The final directions of factors 3, 4 and 5 are not stated.
- Results 2021-01-01 to 2026-08-11: +5,699.9%, CAGR 106.2%, Sharpe 1.95, Sortino 3.44, MDD −28.9%, alpha 79.9%, beta 0.03, win rate 57.0%, profit factor 1.96. A 79-asset equal-weight buy-and-hold basket returned 120.8%.
- Coin50 (51 assets) was used as a second universe to reject changes; the article admits this "does not eliminate overfitting."
- The article refers to "the current drawdown" at publication.

### Figures

- **Figure 1** (different snapshot from the article text): +5,398.67% (final $549,867 from an implied $10,000), annual return 104.25%, MDD 28.71%, **24,413 total fills**, Sharpe 1.93, Calmar 3.63, alpha 78.98%, beta 0.03. Label "Coin Full 1D 1.3X, since 01/01/2021".
- **Figure 4** (equity curve, read visually, approximate): $10k at 2021-01 → ≈$55–60k by end-2021; roughly flat in 2022; ≈$75–80k at end-2023; a step up in March 2024, ≈$180k by end-2024; ≈$520k by end-2025; a peak near $670k in mid-2026 followed by a decline to ≈$540k. Most of the vendor's compounding falls in 2021 and 2024–2025.
- **Figure 2** treemap, "Trading volume by symbol, $362,299,204 total · 79 symbols". 77 tickers are legible: ZEC XMR UNI JTO DYDX CRV VVV AAVE TRX FARTCOIN EIGEN DASH PENDLE KAITO ZRO BCH LDO NEAR ETHFI SPX XPL ZORA WLD WIF ENA AERO STRK MORPHO HBAR ICP OP SUI XLM PAXG APT S TAO SYRUP TIA FIL ARB LTC PYTH BNB HYPE MON JUP STABLE VIRTUAL CC AVNT MET LIT 0G BONK SOL XRP BTC AVAX ADA DOT SKY ETH LINK WLFI PUMP ONDO DOGE FOGO ASTER TRUMP MEGA PENGU SEI SKR SHIB POL. Two tiles are not legible. Machine-readable list: `universe/universe_A_published.csv`.
- **Figure 3**: per-symbol realized PnL, "43/79 winners · +$330,547". The largest contributors are ZEC +$122k, PENGU +$87k, DASH +$62k, XLM +$56k and TAO +$52k. Most leading contributors are 2024–2025 listings or 2025 rallies.
- **OG card**, retrieved 2026-11-27: "Total return (70M) +5777.4%, Ann. return +99.3%, Win rate 44.3%, Sharpe 1.87, Max DD 28.7%". Compared with the 2026-08-11 article figure (+5,699.9%), the equity multiple moved from 57.999 to 58.774, about +1.3% in ≈3.5 post-publication months. Whether this segment is live, paper or backtest-replayed is not stated. The win rate definition evidently changed (57.0% → 44.3%).

### Engine semantics (strategy-page payload and documentation)

- **Fees**: "Taker fee … Default 2bps — binance_perp tier 0." Binance USD-M Regular-tier fees are 0.02% maker / 0.05% taker, so 2 bp equals the Regular *maker* rate. The fee and slippage settings actually used for CoinFull are not disclosed. Documentation: "Effective per-fill cost = taker fee + slippage (e.g. 2 bps fee + 3 bps slippage = 5 bps total)."
- **Funding**: "Perp funding charged to held positions (binance_perp only)" is a toggle. Whether it was enabled for CoinFull is not disclosed.
- **Rebalance tolerance**: "If an asset's new target weight differs from its current weight by less than this, the strategy holds the position as-is". The documented typical values are "0.3–0.5%", which reads as an absolute weight difference in percentage points. The UI tooltip says "when target weight changes by less than this percentage."
- **Timing**: "Crypto Universe trades 24/7. It rebalances on UTC interval boundaries (4h, daily, weekly, …)." The fill price convention (same close or next bar) is not disclosed.
- **Data**: "Crypto: Binance Futures data". Universes: "Constituents are resolved point-in-time per backtest window" is a generic UI note for dynamic universes. Exactly 79 symbols were traded over 5.6 years, equal to the universe size, and 2025–2026 listings are included. That is consistent with a **fixed, present-day 79-name list**, not a point-in-time list.
- **Live venue**: "Crypto routes through Lighter or Hyperliquid." Minara strategies are not executed on Binance. Minara Autopilot/Strategy fees are Hyperliquid crypto 0.030%/0.060% and Lighter 0.020%/0.020% (maker/taker), per `trade/trading-fees.md`.
- **Factor catalog** (library entries; whether CoinFull imports these or custom code is undisclosed):
  - `a191_vol_std_10d` "Volume Volatility (10-Day)": `std(volume, 10d)`, "Higher = more erratic trading volume". Same name and horizon as factor 4.
  - `funding_rate_3d_mean` "Average Funding (3-Day)": `−mean(funding, last 3d)`. The catalog default is already the negative orientation.
  - `ma20_reversion`: `−(close[-1] − MA20)/MA20`. The article says it was used in the momentum direction, i.e. `+(close − MA20)/MA20`.
  - `f_1_day_reversal` / `cz209_short_term_reversal`: `−(close[-1]/close[-2] − 1)`.
  - The 4/8/15-day momentum is described as a "custom" factor and has no catalog entry.

## Not publicly disclosed (searched, not found)

Exact universe list (2 tickers illegible) and whether it varies over time; final orientation of funding, volume volatility and reversal; the volume field (base or quote) and whether volume volatility is scale-normalized; momentum sub-normalization; the funding aggregation (per event or per day); fill-price timing; fee, slippage and funding toggles used for the published figures; the tolerance unit (absolute weight points or relative); the sizing equity reference; any live trade or fill record; and the live venue for CoinFull followers (Hyperliquid or Lighter).

## Source-quality assessment

- The published figures are an in-sample backtest from a strategy explicitly selected by scanning factor directions, the tolerance and universes over the whole 2021–2026 window. They are not validation evidence.
- The universe is a 2026 list containing many 2025 listings and 2025 outperformers (ZEC, DASH, XMR, TAO, HYPE). Universe A is therefore look-ahead and survivorship biased by construction.
- The default fee assumption (2 bp) is below any taker rate a retail account obtains on Binance (5 bp), Hyperliquid (4.5 bp base, plus Minara's markup to 6 bp) or Minara's Lighter route (2 bp plus slippage).
- The three snapshots of headline statistics disagree slightly (106.2% / 104.25% / 99.3% annualized). Comparisons below use only the article's 2021-01-01 start and the Figure 4 shape.
- The post-publication record shows ≈+1.3% over ≈3.5 months, from the OG card total-return figures only. This is not an audited live record.
