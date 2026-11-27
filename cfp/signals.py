"""Daily bars, causal factors, point-in-time universes and target weights.

Convention: a panel indexed by *signal date* D holds information available at D 00:00 UTC,
i.e. computed from daily bars through D-1 and funding settled strictly before D 00:00.
"""
import numpy as np, pandas as pd

EXCLUDED_BASES = {"USDC", "BUSD", "TUSD", "USDP", "DAI", "FDUSD", "USDE", "USD1", "EUR", "AEUR", "GBP",
                  "BTCDOM", "DEFI", "BLUEBIRD", "FOOTBALL"}

def base_of(sym):
    s = sym
    while s.endswith("SETTLED"):
        s = s[: -len("SETTLED")]
    return s[:-4] if s.endswith("USDT") else s

def excluded(sym):
    return base_of(sym) in EXCLUDED_BASES

def daily_bars(h_close, h_qvol, min_hours=20):
    """Daily close (= 23:00 hourly close) and quote volume; NaN where the day is invalid."""
    day = h_close.index.floor("D")
    present = h_close.notna()
    nh = present.groupby(day).sum()
    last_hour_ok = present[h_close.index.hour == 23]
    last_hour_ok.index = last_hour_ok.index.floor("D")
    last_hour_ok = last_hour_ok.reindex(nh.index).fillna(False).astype(bool)
    valid = (nh >= min_hours) & last_hour_ok
    close = h_close[h_close.index.hour == 23].copy()
    close.index = close.index.floor("D")
    close = close.reindex(nh.index).where(valid)
    qvol = h_qvol.groupby(day).sum(min_count=1).where(valid)
    return close, qvol, valid

def funding_window(fund, hour_index, symbols, hours=72):
    """Sum and count of funding settlements in [D-72h, D) for every day D (signal-dated)."""
    rate = fund.pivot_table(index="time", columns="symbol", values="rate", aggfunc="first")
    rate = rate.reindex(index=hour_index, columns=symbols)
    s = rate.rolling(hours, min_periods=1).sum()
    c = rate.notna().astype(float).rolling(hours, min_periods=1).sum()
    # value at hour row (D-1h) covers hours (D-72h .. D-1h]; settlement stamps are hour-floored -> [D-72h, D)
    pick = s.index[s.index.hour == 23]
    S = s.loc[pick]; C = c.loc[pick]
    S.index = S.index.floor("D") + pd.Timedelta(days=1)
    C.index = C.index.floor("D") + pd.Timedelta(days=1)
    return S, C

def raw_factors(close, qvol, valid, fsum, fcnt, base_volume=None):
    """Raw factor inputs, re-indexed to signal date (bar date + 1 day)."""
    lc = close
    f = {}
    for h in (1, 4, 8, 15):
        f[f"R{h}"] = lc / lc.shift(h) - 1.0
    sma = lc.rolling(20, min_periods=20).mean()
    f["MADEV"] = lc / sma - 1.0
    lq = np.log(qvol.where(qvol > 0))
    f["VOLVOL"] = lq.rolling(10, min_periods=10).std(ddof=1)
    f["VOLCV"] = qvol.rolling(10, min_periods=10).std(ddof=1) / qvol.rolling(10, min_periods=10).mean()
    if base_volume is not None:
        f["VOLSTD_BASE"] = base_volume.where(valid).rolling(10, min_periods=10).std(ddof=1)
    f["LIQ"] = qvol.rolling(30, min_periods=1).median()
    f["VALID20"] = valid.astype(float).rolling(20, min_periods=20).sum()
    f["HIST"] = valid.astype(float).cumsum()
    out = {}
    for k, v in f.items():
        v = v.copy(); v.index = v.index + pd.Timedelta(days=1)
        out[k] = v
    idx = out["R1"].index
    out["FUND"] = (fsum / 3.0).reindex(idx)
    out["FUNDCNT"] = fcnt.reindex(idx)
    return out

def eligible(F):
    req = ["R1", "R4", "R8", "R15", "MADEV", "VOLVOL", "FUND"]
    ok = (F["VALID20"] >= 20) & (F["HIST"] >= 30) & (F["FUNDCNT"] >= 3)
    for k in req:
        ok &= np.isfinite(F[k])
    cols = [c for c in ok.columns if not excluded(c)]
    ok = ok[cols].reindex(columns=F["R1"].columns, fill_value=False)
    return ok.fillna(False).astype(bool)

def select_universe(F, elig, kind, a_list=None, n=79):
    if kind == "A":
        m = elig.copy()
        m.loc[:, [c for c in m.columns if c not in set(a_list)]] = False
        return m
    liq = F["LIQ"].where(elig)
    # rank by liquidity desc, ties by symbol name (columns are sorted)
    r = liq.rank(axis=1, ascending=False, method="first")
    return (r <= n) & elig

def zscore_rows(X, mask):
    X = X.where(mask)
    mu = X.mean(axis=1)
    sd = X.std(axis=1, ddof=0)
    cnt = X.notna().sum(axis=1)
    Z = X.sub(mu, axis=0).div(sd, axis=0)
    bad = (sd <= 0) | sd.isna() | (cnt < 2)
    Z.loc[bad] = 0.0
    return Z.where(mask)

def composite(F, uni, orient=(1, 1, -1, -1, -1), use=(1, 1, 1, 1, 1), volvol_key="VOLVOL"):
    """Equal-weight mean of the five standardized factors; orient applies to the raw inputs.
    orient order: momentum, madev, funding, volvol, reversal(R1; -1 = conventional reversal)."""
    zs = []
    if use[0]:
        m = sum(zscore_rows(orient[0] * F[f"R{h}"], uni) for h in (4, 8, 15)) / 3.0
        zs.append(zscore_rows(m, uni))
    if use[1]:
        zs.append(zscore_rows(orient[1] * F["MADEV"], uni))
    if use[2]:
        zs.append(zscore_rows(orient[2] * F["FUND"], uni))
    if use[3]:
        zs.append(zscore_rows(orient[3] * F[volvol_key], uni))
    if use[4]:
        zs.append(zscore_rows(orient[4] * F["R1"], uni))
    return sum(zs) / len(zs)

def long_short_weights(score, uni, gross, k=8, min_names=16):
    """Signed target weights (fraction of equity): +gross/(2k) top k, -gross/(2k) bottom k.
    Ties: (score, symbol) lexicographic; columns are sorted so 'first' ranking implements it."""
    S = score.where(uni)
    n = S.notna().sum(axis=1)
    top = S.rank(axis=1, ascending=False, method="first") <= k
    # bottom: lowest score; ties -> later symbol first so that the ordering is the exact reverse
    bot = S.iloc[:, ::-1].rank(axis=1, ascending=True, method="first").iloc[:, ::-1] <= k
    w = pd.DataFrame(0.0, index=S.index, columns=S.columns)
    w[top] = gross / (2 * k)
    w[bot] = -gross / (2 * k)
    w.loc[n < min_names] = 0.0
    return w, n
