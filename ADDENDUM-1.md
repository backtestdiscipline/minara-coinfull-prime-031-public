# Addendum 1 · Delisting detection (technical correction)

Recorded 2026-11-27, after the first plumbing run on real data and **before any return, CAGR, drawdown or factor statistic was viewed**. The run printed only reconciliation, order and fill counts.

**Finding.** The preregistration force-closes a held position "if its price series ends". The Binance archive does not end the kline series of a settled or delisted USD-M contract. It continues to emit flat bars with zero volume, sometimes for years (e.g. SRMUSDT after 2022-11-15, FTTUSDT, BTCSTUSDT, TOMOUSDT). Forty-nine instruments show a zero-volume terminal tail longer than 24 hours. In the plumbing run, 411 of 507 unfilled orders were a stuck SRMUSDT position that could never trade.

**Correction.** The series end is the last hour with positive traded volume, provided no later hour in the permitted window has traded volume. A position is force-closed at that hour's close, with costs, as the settlement proxy. Instruments trading within the final 24 hours of the window are treated as live. Eligibility is unchanged and already excludes such contracts, since log quote volume is undefined on zero-volume days.

**Effect on intent.** This implements the preregistered rule as intended under the archive's actual convention. No parameter, factor, universe rule, gate or cost assumption changes. Zero-volume hours that are not terminal still leave orders unfilled for retry the next day.
