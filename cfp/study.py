"""Load cached panels, build signals/universes and the engine Market. Shared by all run scripts."""
import json, math, os
import numpy as np, pandas as pd
from . import signals as S, engine as E, metrics as M

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CACHE = os.path.join(ROOT, "data", "cache")
DEV = (pd.Timestamp("2021-01-01", tz="UTC"), pd.Timestamp("2024-01-01", tz="UTC"))
VAL = (pd.Timestamp("2024-01-01", tz="UTC"), pd.Timestamp("2024-12-30", tz="UTC"))
PRIMARY = (1, 1, -1, -1, -1)

def load():
    P = {k: pd.read_parquet(os.path.join(CACHE, f"hourly_{k}.parquet")) for k in ["close", "high", "low", "vol", "qvol"]}
    fund = pd.read_parquet(os.path.join(CACHE, "funding.parquet"))
    fx = pd.read_parquet(os.path.join(CACHE, "fx_eurusdt.parquet"))["eurusdt"]
    return P, fund, fx

def build(P, fund):
    close, qvol, valid = S.daily_bars(P["close"], P["qvol"])
    bvol = P["vol"].groupby(P["vol"].index.floor("D")).sum(min_count=1).where(valid)
    fsum, fcnt = S.funding_window(fund, P["close"].index, list(P["close"].columns))
    F = S.raw_factors(close, qvol, valid, fsum, fcnt, base_volume=bvol)
    elig = S.eligible(F)
    a_list = pd.read_csv(os.path.join(ROOT, "universe", "universe_A_published.csv"))["binance_symbol"].tolist()
    U = {"A": S.select_universe(F, elig, "A", a_list=a_list), "B": S.select_universe(F, elig, "B", n=79),
         "C": S.select_universe(F, elig, "C", n=51)}
    return dict(close=close, qvol=qvol, valid=valid, F=F, elig=elig, U=U, a_list=a_list)

def lot_steps(symbols, first_price):
    info = json.load(open(os.path.join(ROOT, "data", "meta", "exchangeInfo_2026-11-27.json")))
    st = {}
    for s in info["symbols"]:
        for f in s["filters"]:
            if f["filterType"] == "MARKET_LOT_SIZE":
                st[s["symbol"]] = float(f["stepSize"])
    out, src = [], []
    for s in symbols:
        if s in st and st[s] > 0:
            out.append(st[s]); src.append("exchangeInfo")
        else:
            p = first_price[s]
            out.append(10.0 ** round(math.log10(0.1 / p)) if p > 0 else 1.0); src.append("rule")
    return np.array(out), src

def market(P, fund, symbols):
    hours = P["close"].index
    C = P["close"][symbols]
    vol = P["vol"][symbols]; qv = P["qvol"][symbols]
    vwap = (qv / vol).where(vol > 0)
    rate = fund[fund.symbol.isin(symbols)].pivot_table(index="time", columns="symbol", values="rate", aggfunc="first")
    rate = rate.reindex(index=hours, columns=symbols)
    first = C.apply(lambda s: s.dropna().iloc[0] if s.notna().any() else np.nan)
    step, src = lot_steps(symbols, first)
    # Addendum 1: a settled/delisted contract keeps emitting flat zero-volume bars in the archive.
    # Its series end is the last hour with positive traded volume; series still trading within the
    # final 24 hours of the permitted window are treated as live (no forced close).
    traded = (vol > 0).values
    lastv = traded[::-1].argmax(axis=0)
    last_hour = np.where(traded.any(axis=0), len(hours) - 1 - lastv, -1)
    last_hour = np.where(last_hour >= len(hours) - 25, -1, last_hour)
    return E.Market(hours=hours, symbols=list(symbols), close=C.values, vwap=vwap.values,
                    high=P["high"][symbols].values, low=P["low"][symbols].values, funding=rate.values,
                    step=step, last_hour=last_hour, data_end=len(hours) - 1), src

def period_weights(w, period):
    d0, d1 = period
    return w.loc[(w.index >= d0) & (w.index < d1)]

def btc_daily_returns(P):
    c = P["close"]["BTCUSDT"]
    d = c[c.index.hour == 23]; d.index = d.index.floor("D") + pd.Timedelta(days=1)
    return d.pct_change()
