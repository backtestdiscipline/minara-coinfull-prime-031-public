"""Quoted spread evidence in the execution hour (00:00-01:00 UTC) from archived USD-M bookTicker.

Fixed sample (declared before inspection): development dates 2023-06-15, 2023-08-15, 2023-10-15, 2023-12-15;
on each date the Universe B members at liquidity ranks 1, 10, 20, 40, 60, 79.
Downloads go to data/raw/bookticker (checksum verified). Output: results/stage1/spread_sample.csv
"""
import os, sys, io, zipfile, hashlib, urllib.request
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from cfp import study as ST
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from download import fetch_verified

DATES = ["2023-06-15", "2023-08-15", "2023-10-15", "2023-12-15"]
RANKS = [1, 10, 20, 40, 60, 79]
P, fund, fx = ST.load()
B = ST.build(P, fund)
liq = B["F"]["LIQ"].where(B["U"]["B"])
rows = []
for d in DATES:
    D = pd.Timestamp(d, tz="UTC")
    r = liq.loc[D].dropna().sort_values(ascending=False)
    for k in RANKS:
        if k > len(r):
            continue
        s = r.index[k - 1]
        rel = f"data/futures/um/daily/bookTicker/{s}/{s}-bookTicker-{d}.zip"
        dest = os.path.join(ST.ROOT, "data", "raw", "bookticker", s, f"{d}.zip")
        st = fetch_verified(rel, dest)
        if st not in ("ok", "cached"):
            rows.append(dict(date=d, rank=k, symbol=s, status=st)); continue
        with zipfile.ZipFile(dest) as z:
            df = pd.read_csv(z.open(z.namelist()[0]))
        df.columns = [c.strip() for c in df.columns]
        tcol = "transaction_time" if "transaction_time" in df.columns else df.columns[5]
        t = pd.to_datetime(df[tcol], unit="ms", utc=True)
        m = (t >= D) & (t < D + pd.Timedelta(hours=1))
        x = df[m]
        mid = (x.best_bid_price + x.best_ask_price) / 2
        spr = (x.best_ask_price - x.best_bid_price) / mid * 1e4
        # time-weight by duration until next update
        tt = t[m].astype("int64").values
        dur = np.diff(np.r_[tt, (D + pd.Timedelta(hours=1)).value])
        order = np.argsort(spr.values); cw = np.cumsum(dur[order]) / dur.sum()
        tw_median = float(spr.values[order][np.searchsorted(cw, 0.5)])
        notional_top = float(((x.best_bid_qty * x.best_bid_price + x.best_ask_qty * x.best_ask_price) / 2).median())
        rows.append(dict(date=d, rank=k, symbol=s, status="ok", updates=int(m.sum()), spread_bps_tw_median=tw_median,
                         spread_bps_mean=float(spr.mean()), spread_bps_p90=float(spr.quantile(0.9)),
                         top_of_book_usdt_median=notional_top, liq_30d_median_qvol=float(r.iloc[k - 1])))
out = pd.DataFrame(rows)
os.makedirs(os.path.join(ST.ROOT, "results", "stage1"), exist_ok=True)
out.to_csv(os.path.join(ST.ROOT, "results", "stage1", "spread_sample.csv"), index=False)
print(out.to_string())
