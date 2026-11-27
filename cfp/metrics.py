import numpy as np, pandas as pd

def max_drawdown(eq):
    eq = np.asarray(eq, dtype=float)
    peak = np.maximum.accumulate(eq)
    return float(np.max(1.0 - eq / peak)) if len(eq) else np.nan

def cagr(first, last, days):
    if first <= 0 or days <= 0:
        return np.nan
    if last <= 0:
        return -1.0
    return (last / first) ** (365.0 / days) - 1.0

def sharpe(r, periods=365):
    r = pd.Series(r).dropna()
    return float(r.mean() / r.std(ddof=1) * np.sqrt(periods)) if r.std(ddof=1) > 0 else np.nan

def sortino(r, periods=365):
    r = pd.Series(r).dropna()
    dd = np.sqrt(np.mean(np.minimum(r, 0.0) ** 2))
    return float(r.mean() / dd * np.sqrt(periods)) if dd > 0 else np.nan

def beta(r, m):
    d = pd.concat([pd.Series(r), pd.Series(m)], axis=1).dropna()
    v = d.iloc[:, 1].var(ddof=1)
    return float(d.cov().iloc[0, 1] / v) if v > 0 else np.nan

def eur_series(usdt_daily, fx_close):
    """usdt_daily indexed by mark time D 00:00; FX close of day D-1 is the rate at D 00:00 (USDT per EUR)."""
    rate = fx_close.copy(); rate.index = rate.index + pd.Timedelta(days=1)
    rate = rate.reindex(usdt_daily.index).ffill()
    return usdt_daily / rate, rate

def stationary_bootstrap_cagr(r, n=5000, mean_block=20, seed=31):
    r = np.asarray(pd.Series(r).dropna(), dtype=float)
    T = len(r); rng = np.random.default_rng(seed); p = 1.0 / mean_block
    out = np.empty(n)
    for b in range(n):
        idx = np.empty(T, dtype=int); i = rng.integers(T)
        for t in range(T):
            if t > 0 and rng.random() < p:
                i = rng.integers(T)
            idx[t] = i; i = (i + 1) % T
        g = np.prod(1.0 + r[idx])
        out[b] = g ** (365.0 / T) - 1.0 if g > 0 else -1.0
    return out

def summarize(res, fx_close, btc_daily_ret=None, label=""):
    hourly = res["hourly"]
    daily = hourly["equity"][hourly.index.hour == 0]
    start_mark = pd.Series([res["initial"]], index=[hourly.index[0] - pd.Timedelta(hours=1)])
    daily = pd.concat([start_mark, daily])
    daily.iloc[-1] = res["final"] if daily.index[-1] == hourly.index[-1] else daily.iloc[-1]
    if daily.index[-1] != hourly.index[-1]:
        daily = pd.concat([daily, pd.Series([res["final"]], index=[hourly.index[-1]])])
    days = (daily.index[-1] - daily.index[0]).total_seconds() / 86400
    eur, rate = eur_series(daily, fx_close)
    const = daily / rate.iloc[0]
    r = daily.pct_change().dropna()
    out = dict(label=label, start=str(daily.index[0]), end=str(daily.index[-1]), days=days,
               initial_usdt=res["initial"], final_usdt=res["final"],
               initial_eur=float(eur.iloc[0]), final_eur=float(eur.iloc[-1]),
               total_return_usdt=res["final"] / res["initial"] - 1,
               cagr_usdt=cagr(res["initial"], res["final"], days),
               cagr_eur=cagr(eur.iloc[0], eur.iloc[-1], days),
               cagr_constfx=cagr(const.iloc[0], const.iloc[-1], days),
               mdd_daily=max_drawdown(daily.values), mdd_hourly=max_drawdown(np.r_[res["initial"], hourly["equity"].values]),
               mdd_stress=max_drawdown(np.r_[res["initial"], np.minimum(hourly["equity"].values, hourly["stress_equity"].values)]),
               mdd_daily_eur=max_drawdown(eur.values),
               sharpe=sharpe(r), sortino=sortino(r),
               price_long=res["price_long"], price_short=res["price_short"], funding=res["funding"],
               funding_long=res["funding_long"], funding_short=res["funding_short"],
               costs=res["costs"], liq_fee=res["liq_fee"], traded=res["traded"], orders=res["orders"],
               avg_gross=float(hourly["gross"].mean()), avg_long=float(hourly["long"].mean()), avg_short=float(hourly["short"].mean()),
               max_margin_util=float(hourly["margin_util"].replace(np.inf, np.nan).max()),
               liquidated=res["liquidated"], forced=res["forced"], unfilled=res["unfilled"],
               skipped_min_notional=res["skipped_min_notional"], ffill_position_hours=res["ffill_position_hours"],
               recon_error=res["recon_error"], attrib_error=res["attrib_error"])
    out["calmar"] = out["cagr_usdt"] / out["mdd_daily"] if out["mdd_daily"] > 0 else np.nan
    avg_eq = float(daily.mean())
    out["turnover_per_year_x_equity"] = res["traded"] / avg_eq / (days / 365.0)
    if btc_daily_ret is not None:
        out["beta_btc"] = beta(r, btc_daily_ret.reindex(r.index))
    return out, daily, eur, const
