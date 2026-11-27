"""Attribution, robustness and uncertainty for the frozen primary (Universe B, G=0.65, Base and Adverse).
Descriptive only; nothing here selects or alters a configuration.
"""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from cfp import signals as S, engine as E, metrics as M, study as ST

OUT = os.path.join(ST.ROOT, "results", "robustness"); os.makedirs(OUT, exist_ok=True)
P, fund, fx = ST.load(); B = ST.build(P, fund); F, U = B["F"], B["U"]
btc = ST.btc_daily_returns(P)
syms = sorted(set(B["elig"].columns[B["elig"].any()]) | {"BTCUSDT"})
mkt, _ = ST.market(P, fund, syms)
def rate0(d0): return fx[fx.index < d0].iloc[-1]
def run(w, period, cost=10.0, G=0.65, label=""):
    w = ST.period_weights(w, period)
    res = E.run(mkt, w, E.Config(cost_bps=cost, initial_usdt=10000 * rate0(period[0])), period[0], period[1], record_trades=False)
    s, daily, eur, const = M.summarize(res, fx, btc, label=label)
    return s, daily, res
wP = S.long_short_weights(S.composite(F, U["B"], ST.PRIMARY), U["B"], 0.65)[0]
rows = []
# 1. calendar-year attribution (fresh EUR 10k account each year, so years are comparable)
years = [(pd.Timestamp(f"{y}-01-01", tz="UTC"), pd.Timestamp(f"{y+1}-01-01", tz="UTC")) for y in (2021, 2022, 2023)] + [ST.VAL]
for (a, b) in years:
    for cost in (0.0, 10.0, 16.0):
        s, _, _ = run(wP, (a, b), cost, label=f"year_{a.year}_c{cost:g}")
        rows.append(s)
# 2. exclusion of top-5 development contributors (removed from eligibility before ranking)
ps = pd.read_csv(os.path.join(ST.ROOT, "results", "dev", "per_symbol_primary_B_G0.65_c10_10k.csv"), index_col=0)
top5 = ps.sort_values("net", ascending=False).index[:5].tolist()
el2 = B["elig"].copy(); el2[top5] = False
U2 = S.select_universe(F, el2, "B", n=79)
w2 = S.long_short_weights(S.composite(F, U2, ST.PRIMARY), U2, 0.65)[0]
for per, nm in [(ST.DEV, "dev"), (ST.VAL, "val")]:
    s, _, _ = run(w2, per, 10.0, label=f"exclude_top5_{nm}_c10"); rows.append(s)
# 3. funding-only sleeve and other benchmarks in validation (descriptive, post hoc, not GO-eligible)
wf = S.long_short_weights(S.zscore_rows(-F["FUND"], U["B"]), U["B"], 0.65)[0]
for cost in (10.0, 16.0):
    s, _, _ = run(wf, ST.VAL, cost, label=f"bench_funding_val_c{cost:g}"); rows.append(s)
wb = pd.DataFrame({"BTCUSDT": 1.0}, index=U["B"].index)
s, dbtc, _ = run(wb, ST.VAL, 10.0, label="bench_btc_val_c10"); rows.append(s)
ew = U["B"].astype(float); ew = ew.div(ew.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)
s, dew_val, _ = run(ew, ST.VAL, 10.0, label="bench_ew_val_c10"); rows.append(s)
wm = S.long_short_weights(S.zscore_rows(F["R15"], U["B"]), U["B"], 0.65)[0]
s, _, _ = run(wm, ST.VAL, 10.0, label="bench_mom15_val_c10"); rows.append(s)
rnd = []
for seed in range(20):
    rs = pd.DataFrame(np.random.default_rng(seed).random(U["B"].shape), index=U["B"].index, columns=U["B"].columns)
    s, _, _ = run(S.long_short_weights(rs, U["B"], 0.65)[0], ST.VAL, 10.0, label=f"bench_random{seed:02d}_val_c10"); rnd.append(s)
rows += rnd
pd.DataFrame(rows).to_csv(os.path.join(OUT, "robustness_summary.csv"), index=False)
# 4. bootstrap, regime, market beta, worst days on the saved primary daily series
out = {"top5_dev_contributors_excluded": top5}
for per, nm in [("dev", ST.DEV), ("val", ST.VAL)]:
    for cost in ("10", "16"):
        f = os.path.join(ST.ROOT, "results", per, f"daily_primary_B_G0.65_c{cost}_10k.csv")
        d = pd.read_csv(f, index_col=0, parse_dates=True)
        r = d.equity_constfx_eur.pct_change().dropna()
        bs = M.stationary_bootstrap_cagr(r.values, n=5000, mean_block=20, seed=31)
        out[f"{per}_c{cost}_bootstrap_cagr_constfx"] = {"p05": float(np.quantile(bs, .05)), "p50": float(np.quantile(bs, .5)),
                                                         "p95": float(np.quantile(bs, .95)), "prob_ge_8pct": float((bs >= .08).mean()),
                                                         "prob_gt_0": float((bs > 0).mean())}
        if cost == "10":
            ru = d.equity_usdt.pct_change().dropna()
            bt = btc.reindex(ru.index)
            c = P["close"]["BTCUSDT"]; c = c[c.index.hour == 23]; c.index = c.index.floor("D") + pd.Timedelta(days=1)
            reg = (c / c.shift(60) - 1).reindex(ru.index).shift(1)   # BTC 60-day trend known at the start of the day
            out[f"{per}_regime_mean_daily_bps"] = {"btc_60d_up": float(ru[reg > 0].mean() * 1e4), "btc_60d_down": float(ru[reg <= 0].mean() * 1e4),
                                                  "days_up": int((reg > 0).sum()), "days_down": int((reg <= 0).sum())}
            out[f"{per}_worst_day"] = {"date": str(ru.idxmin().date()), "ret": float(ru.min())}
            out[f"{per}_best_day"] = {"date": str(ru.idxmax().date()), "ret": float(ru.max())}
            out[f"{per}_beta_btc"] = M.beta(ru, bt)
json.dump(out, open(os.path.join(OUT, "robustness.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
cols = ["label", "cagr_constfx", "cagr_eur", "mdd_daily", "sharpe", "price_long", "price_short", "funding", "costs"]
print(pd.DataFrame(rows)[cols].round(3).to_string(index=False))
