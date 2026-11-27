import os, sys
import numpy as np, pandas as pd, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from cfp import engine as E, signals as S, metrics as M

T0 = pd.Timestamp("2021-01-01", tz="UTC")

def make_mkt(prices, days=5, funding=None, vwap=None, step=1e-6, last_hour=None, high=None, low=None):
    """prices: dict sym -> array of hourly closes of length 24*days + 24 (one warm day before T0)."""
    syms = sorted(prices)
    hours = pd.date_range(T0 - pd.Timedelta(days=1), periods=24 * (days + 1), freq="h")
    C = np.column_stack([np.asarray(prices[s], float) for s in syms])
    V = C.copy() if vwap is None else np.column_stack([np.asarray(vwap[s], float) for s in syms])
    F = np.full(C.shape, np.nan) if funding is None else funding
    lh = np.full(len(syms), -1) if last_hour is None else np.asarray(last_hour)
    return E.Market(hours=hours, symbols=syms, close=C, vwap=V, high=C if high is None else high,
                    low=C if low is None else low, funding=F, step=np.full(len(syms), step),
                    last_hour=lh, data_end=len(hours) - 1), hours

def w_df(rows, syms, days=5):
    idx = pd.date_range(T0, periods=days, freq="D")
    return pd.DataFrame(rows, index=idx, columns=syms)

def cfg(**k):
    base = dict(cost_bps=0.0, tolerance=0.0, tol_mode="none", min_notional=0.0, initial_usdt=10000.0)
    base.update(k); return E.Config(**base)

def test_single_long_price_move():
    p = np.r_[np.full(24, 100.0), np.full(24, 100.0), np.full(24 * 4, 110.0)]
    mkt, _ = make_mkt({"AAA": p})
    w = w_df([[0.5]] * 5, ["AAA"])
    res = E.run(mkt, w, cfg(), T0, T0 + pd.Timedelta(days=5))
    # 5000 USDT long at 100 -> 50 units; +10 each -> +500
    assert res["final"] == pytest.approx(10500.0)
    assert res["price_long"] == pytest.approx(500.0)
    assert abs(res["recon_error"]) < 1e-9 and abs(res["attrib_error"]) < 1e-9

def test_costs_on_entry_and_exit():
    p = np.full(24 * 6, 100.0)
    mkt, _ = make_mkt({"AAA": p})
    w = w_df([[0.5], [0.0], [0.0], [0.0], [0.0]], ["AAA"])
    res = E.run(mkt, w, cfg(cost_bps=10.0), T0, T0 + pd.Timedelta(days=5))
    # entry 5000 notional * 10bp = 5; exit ~ (49.95 units held -> notional 5000) ... entry qty from E=10000
    assert res["costs"] == pytest.approx(10.0, rel=1e-9)
    assert res["final"] == pytest.approx(10000.0 - 10.0)
    assert res["orders"] == 2

def test_funding_sign_long_pays_positive():
    p = np.full(24 * 6, 100.0)
    F = np.full((24 * 6, 1), np.nan)
    F[24 + 8, 0] = 0.001   # 08:00 on day 1 (after entry at 00:00 hour)
    mkt, _ = make_mkt({"AAA": p}, funding=F)
    res = E.run(mkt, w_df([[0.5]] * 5, ["AAA"]), cfg(), T0, T0 + pd.Timedelta(days=5))
    assert res["funding"] == pytest.approx(-5.0)        # 50 units * 100 * 0.001
    res2 = E.run(mkt, w_df([[-0.5]] * 5, ["AAA"]), cfg(), T0, T0 + pd.Timedelta(days=5))
    assert res2["funding"] == pytest.approx(5.0)

def test_funding_at_signal_time_uses_pretrade_position():
    p = np.full(24 * 6, 100.0)
    F = np.full((24 * 6, 1), np.nan); F[24, 0] = 0.01   # stamp exactly at T0 00:00: no position yet
    mkt, _ = make_mkt({"AAA": p}, funding=F)
    res = E.run(mkt, w_df([[0.5]] * 5, ["AAA"]), cfg(), T0, T0 + pd.Timedelta(days=5))
    assert res["funding"] == 0.0

def test_flip_charges_both_legs():
    p = np.full(24 * 6, 100.0)
    mkt, _ = make_mkt({"AAA": p})
    w = w_df([[0.5], [-0.5], [-0.5], [-0.5], [-0.5]], ["AAA"])
    res = E.run(mkt, w, cfg(cost_bps=10.0), T0, T0 + pd.Timedelta(days=5))
    t = res["trades"]
    assert t.iloc[1]["dqty"] == pytest.approx(-100.0, rel=1e-3)   # 50 -> -50 (approx: equity reduced by cost)
    assert t.iloc[1]["notional"] == pytest.approx(10000.0, rel=1e-3)

def test_relative_tolerance_holds_inside_band():
    # price drifts +5% -> current notional 5250 vs target ~5250*... within 8% -> no resize
    p = np.r_[np.full(48, 100.0), np.full(24 * 4, 105.0)]
    mkt, _ = make_mkt({"AAA": p})
    w = w_df([[0.5]] * 5, ["AAA"])
    r_tol = E.run(mkt, w, cfg(tolerance=0.08, tol_mode="relative"), T0, T0 + pd.Timedelta(days=5))
    r_none = E.run(mkt, w, cfg(), T0, T0 + pd.Timedelta(days=5))
    assert r_tol["orders"] == 2          # entry + terminal
    assert r_none["orders"] > 2          # resizes after drift

def test_relative_tolerance_trades_outside_band():
    p = np.r_[np.full(48, 100.0), np.full(24 * 4, 130.0)]
    mkt, _ = make_mkt({"AAA": p})
    r = E.run(mkt, w_df([[0.5]] * 5, ["AAA"]), cfg(tolerance=0.08, tol_mode="relative"), T0, T0 + pd.Timedelta(days=5))
    assert r["orders"] == 3              # entry, one trim, terminal

def test_absolute_tolerance_suppresses_small_exit():
    p = np.full(24 * 6, 100.0)
    mkt, _ = make_mkt({"AAA": p})
    w = w_df([[0.07], [0.0], [0.0], [0.0], [0.0]], ["AAA"])
    r = E.run(mkt, w, cfg(tolerance=0.08, tol_mode="absolute"), T0, T0 + pd.Timedelta(days=5))
    assert r["orders"] == 0               # 7% entry < 8-point band -> never opened

def test_delisting_forced_close():
    p = np.r_[np.full(48, 100.0), np.full(10, 90.0), np.full(24 * 6 - 58, np.nan)]
    mkt, _ = make_mkt({"AAA": p}, last_hour=[57])
    r = E.run(mkt, w_df([[0.5]] * 5, ["AAA"]), cfg(), T0, T0 + pd.Timedelta(days=5))
    assert r["forced"] == 1
    assert r["final"] == pytest.approx(10000 - 50 * 10)

def test_unfilled_when_no_vwap():
    p = np.full(24 * 6, 100.0); v = p.copy(); v[24] = np.nan
    mkt, _ = make_mkt({"AAA": p}, vwap={"AAA": v})
    r = E.run(mkt, w_df([[0.5]] * 5, ["AAA"]), cfg(), T0, T0 + pd.Timedelta(days=5))
    assert r["unfilled"] == 1 and r["trades"].iloc[0]["time"] == T0 + pd.Timedelta(days=1)

def test_liquidation():
    p = np.r_[np.full(48, 100.0), np.full(24 * 4, 2000.0)]
    mkt, _ = make_mkt({"AAA": p})
    r = E.run(mkt, w_df([[-1.0]] * 5, ["AAA"]), cfg(), T0, T0 + pd.Timedelta(days=5))
    assert r["liquidated"]

def test_min_notional_skip():
    p = np.full(24 * 6, 100.0)
    mkt, _ = make_mkt({"AAA": p})
    r = E.run(mkt, w_df([[0.0004]] * 5, ["AAA"]), cfg(min_notional=5.0), T0, T0 + pd.Timedelta(days=5))
    assert r["orders"] == 0 and r["skipped_min_notional"] == 5

def test_two_assets_long_short_neutral():
    a = np.r_[np.full(48, 100.0), np.full(96, 120.0)]
    b = np.r_[np.full(48, 50.0), np.full(96, 60.0)]
    mkt, _ = make_mkt({"AAA": a, "BBB": b})
    r = E.run(mkt, w_df([[0.5, -0.5]] * 5, ["AAA", "BBB"]), cfg(), T0, T0 + pd.Timedelta(days=5))
    assert r["final"] == pytest.approx(10000.0)          # both +20%
    assert r["price_long"] == pytest.approx(1000.0) and r["price_short"] == pytest.approx(-1000.0)

def test_future_prices_do_not_change_past_equity():
    rng = np.random.default_rng(0)
    p = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, 24 * 6)))
    mkt, _ = make_mkt({"AAA": p})
    w = w_df([[0.5], [-0.5], [0.3], [0.0], [0.4]], ["AAA"])
    r1 = E.run(mkt, w, cfg(cost_bps=10), T0, T0 + pd.Timedelta(days=5))
    p2 = p.copy(); p2[24 * 4:] *= 3
    mkt2, _ = make_mkt({"AAA": p2})
    r2 = E.run(mkt2, w, cfg(cost_bps=10), T0, T0 + pd.Timedelta(days=5))
    n = 24 * 3 - 1
    assert np.allclose(r1["hourly"]["equity"].values[:n], r2["hourly"]["equity"].values[:n])

def test_zscore_and_zero_variance():
    X = pd.DataFrame([[1.0, 2.0, 3.0], [5.0, 5.0, 5.0]], columns=list("abc"))
    m = pd.DataFrame(True, index=X.index, columns=X.columns)
    Z = S.zscore_rows(X, m)
    assert np.allclose(Z.iloc[0].values, [-1.224744871, 0.0, 1.224744871])
    assert (Z.iloc[1] == 0).all()

def test_long_short_ranking_ties():
    cols = [f"S{i:02d}" for i in range(20)]
    score = pd.DataFrame([np.r_[np.arange(18, dtype=float), 17.0, 0.0]], columns=cols)
    uni = pd.DataFrame(True, index=score.index, columns=cols)
    w, n = S.long_short_weights(score, uni, 1.3)
    assert (w.iloc[0] > 0).sum() == 8 and (w.iloc[0] < 0).sum() == 8
    assert w.iloc[0]["S17"] > 0 and w.iloc[0]["S18"] > 0     # tie at 17: both in top 8
    assert w.iloc[0][["S00", "S19"]].lt(0).all()
    assert w.iloc[0].abs().sum() == pytest.approx(1.3)
    w2, _ = S.long_short_weights(score.iloc[:, :15], uni.iloc[:, :15], 1.3)
    assert (w2.iloc[0] == 0).all()                            # < 16 names -> flat

def test_daily_bars_and_funding_window():
    hours = pd.date_range("2021-01-01", periods=24 * 5, freq="h", tz="UTC")
    c = pd.DataFrame({"X": np.arange(len(hours), dtype=float)}, index=hours)
    c.iloc[30:35] = np.nan   # day 2: 19 hours -> invalid
    close, qv, valid = S.daily_bars(c, c.fillna(0) + 1)
    assert valid["X"].tolist() == [True, False, True, True, True]
    assert close["X"].iloc[0] == 23.0
    fund = pd.DataFrame({"symbol": "X", "time": [hours[0], hours[8], hours[16], hours[24], hours[72]], "rate": [1, 2, 3, 4, 5.0]})
    Ssum, Ccnt = S.funding_window(fund, hours, ["X"])
    # signal 2021-01-04 00:00 window [01-01 00:00, 01-04 00:00) -> 1+2+3+4 ; stamp at 01-04 00:00 (72h) excluded
    assert Ssum.loc[pd.Timestamp("2021-01-04", tz="UTC"), "X"] == 10.0
    assert Ccnt.loc[pd.Timestamp("2021-01-04", tz="UTC"), "X"] == 4.0
    assert Ssum.loc[pd.Timestamp("2021-01-05", tz="UTC"), "X"] == 4.0 + 5.0 - 0  # window [01-02, 01-05)

def test_signals_causal_under_future_modification():
    rng = np.random.default_rng(1)
    hours = pd.date_range("2021-01-01", periods=24 * 60, freq="h", tz="UTC")
    cols = [f"S{i:02d}" for i in range(20)]
    c = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, .01, (len(hours), 20)), axis=0)), index=hours, columns=cols)
    qv = pd.DataFrame(rng.lognormal(10, 1, (len(hours), 20)), index=hours, columns=cols)
    fund = pd.DataFrame([(s, t, rng.normal(0, 1e-4)) for s in cols for t in hours[::8]], columns=["symbol", "time", "rate"])
    def build(c, qv, fund):
        close, qd, valid = S.daily_bars(c, qv)
        fs, fc = S.funding_window(fund, hours, cols)
        F = S.raw_factors(close, qd, valid, fs, fc)
        el = S.eligible(F); uni = S.select_universe(F, el, "B", n=79)
        return S.long_short_weights(S.composite(F, uni), uni, 1.3)[0]
    w1 = build(c, qv, fund)
    cut = pd.Timestamp("2021-02-15", tz="UTC")
    c2 = c.copy(); c2.loc[cut:] *= 5; qv2 = qv.copy(); qv2.loc[cut:] *= 9
    f2 = fund.copy(); f2.loc[f2.time >= cut, "rate"] = 0.05
    w2 = build(c2, qv2, f2)
    assert w1.loc[:cut].equals(w2.loc[:cut])          # signal on cut uses data < cut only
    assert (w1.loc[:cut].abs().sum(axis=1) > 0).any()

def test_mdd_and_cagr():
    assert M.max_drawdown([100, 120, 90, 130, 65]) == pytest.approx(0.5)
    assert M.cagr(100, 121, 730) == pytest.approx(0.1, rel=1e-3)

def test_eur_conversion():
    idx = pd.date_range("2021-01-01", periods=3, freq="D", tz="UTC")
    usdt = pd.Series([1200.0, 1200.0, 1320.0], index=idx)
    fx = pd.Series([1.2, 1.2, 1.1], index=idx - pd.Timedelta(days=1))   # close of D-1 applies at D 00:00
    eur, rate = M.eur_series(usdt, fx)
    assert eur.tolist() == pytest.approx([1000.0, 1000.0, 1200.0])
