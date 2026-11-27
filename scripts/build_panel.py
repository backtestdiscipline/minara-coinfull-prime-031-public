"""Parse verified Binance archives into hourly/daily panels and a funding table.

Outputs (data/cache, ignored by Git):
  hourly_{close,open,high,low,vol,qvol}.parquet  index = hour open time (UTC), columns = symbol
  funding.parquet                                  long table: symbol, time (UTC, settlement), rate, interval_h
  fx_eurusdt.parquet                               daily EURUSDT spot close (USDT per EUR)
  data_quality.json                                duplicate/gap/alignment statistics
Hard boundary: rows with timestamp >= 2024-12-30 00:00 UTC are rejected (assertion, not filtering).
"""
import glob, io, json, os, sys, zipfile
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "data", "raw")
OUT = os.path.join(HERE, "..", "data", "cache")
BOUNDARY = pd.Timestamp("2024-12-30", tz="UTC")
KCOLS = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "count", "tbv", "tbqv", "ignore"]

def read_zip_csv(path):
    with zipfile.ZipFile(path) as z:
        name = z.namelist()[0]
        raw = z.read(name)
    first = raw.split(b"\n", 1)[0]
    header = not first[:1].isdigit()
    df = pd.read_csv(io.BytesIO(raw), header=0 if header else None)
    return df

def to_ts(ms):
    ms = np.asarray(ms, dtype="int64")
    ms = np.where(ms > 10**14, ms // 1000, ms)  # microsecond safety
    return pd.to_datetime(ms, unit="ms", utc=True)

def load_klines(sym):
    frames = []
    for p in sorted(glob.glob(os.path.join(RAW, "klines_1h", sym, "*.zip"))):
        if not os.path.exists(p + ".ok"):
            continue
        df = read_zip_csv(p)
        df = df.iloc[:, :12]
        df.columns = KCOLS
        frames.append(df)
    if not frames:
        return None, {}
    df = pd.concat(frames, ignore_index=True)
    df["t"] = to_ts(df["open_time"])
    q = {"rows": int(len(df))}
    q["misaligned"] = int((df["t"].dt.minute != 0).sum() + (df["t"].dt.second != 0).sum())
    dups = df.duplicated("t", keep="first")
    q["duplicates"] = int(dups.sum())
    # conflicting duplicates (same hour, different close)
    if q["duplicates"]:
        g = df.groupby("t")["close"].nunique()
        q["conflicting_duplicates"] = int((g > 1).sum())
    df = df[~dups].sort_values("t")
    assert (df["t"] < BOUNDARY).all(), f"{sym}: observation beyond permitted boundary"
    df = df.set_index("t")
    span = pd.date_range(df.index[0], df.index[-1], freq="h")
    q["first"] = str(df.index[0]); q["last"] = str(df.index[-1])
    q["missing_hours_inside_span"] = int(len(span) - len(df))
    q["zero_volume_hours"] = int((df["volume"] == 0).sum())
    return df[["open", "high", "low", "close", "volume", "quote_volume"]].astype(float), q

def load_funding(sym):
    rows = []
    for p in sorted(glob.glob(os.path.join(RAW, "funding", sym, "*.zip"))):
        if not os.path.exists(p + ".ok"):
            continue
        df = read_zip_csv(p)
        df.columns = [str(c).strip() for c in df.columns]
        if "calc_time" not in df.columns:  # headerless legacy files
            df = df.iloc[:, :3]; df.columns = ["calc_time", "funding_interval_hours", "last_funding_rate"]
        rows.append(pd.DataFrame({"time": to_ts(df["calc_time"]), "rate": df["last_funding_rate"].astype(float),
                                  "interval_h": pd.to_numeric(df["funding_interval_hours"], errors="coerce")}))
    rp = os.path.join(RAW, "funding_rest", f"{sym}-2024-12.json")
    if os.path.exists(rp):
        js = json.load(open(rp))
        if js:
            rows.append(pd.DataFrame({"time": to_ts([int(r["fundingTime"]) for r in js]),
                                      "rate": [float(r["fundingRate"]) for r in js], "interval_h": np.nan}))
    if not rows:
        return None
    f = pd.concat(rows, ignore_index=True)
    # settlement instant: round to the nearest minute, then floor to the hour (archive timestamps carry ms jitter)
    f["time"] = f["time"].dt.round("min").dt.floor("h")
    f = f.drop_duplicates("time", keep="first").sort_values("time")
    assert (f["time"] < BOUNDARY).all(), f"{sym}: funding beyond permitted boundary"
    f.insert(0, "symbol", sym)
    return f

def load_fx():
    frames = []
    for p in sorted(glob.glob(os.path.join(RAW, "fx", "EURUSDT-1d-*.zip"))):
        if not os.path.exists(p + ".ok"):
            continue
        df = read_zip_csv(p).iloc[:, :12]; df.columns = KCOLS
        frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    df["t"] = to_ts(df["open_time"]).normalize()
    df = df.drop_duplicates("t").sort_values("t").set_index("t")
    assert (df.index < BOUNDARY).all()
    return df["close"].astype(float).rename("eurusdt")

def main():
    os.makedirs(OUT, exist_ok=True)
    syms = sorted(os.listdir(os.path.join(RAW, "klines_1h")))
    fields = {k: {} for k in ["open", "high", "low", "close", "volume", "quote_volume"]}
    quality, fund = {}, []
    for s in syms:
        df, q = load_klines(s)
        if df is None:
            continue
        quality[s] = q
        for k in fields:
            fields[k][s] = df[k]
        f = load_funding(s)
        if f is not None:
            fund.append(f)
            quality[s]["funding_events"] = int(len(f))
    idx = pd.date_range(pd.Timestamp("2020-10-01", tz="UTC"), BOUNDARY - pd.Timedelta(hours=1), freq="h")
    names = {"open": "open", "high": "high", "low": "low", "close": "close", "volume": "vol", "quote_volume": "qvol"}
    for k, d in fields.items():
        panel = pd.DataFrame(d).reindex(idx)
        panel.to_parquet(os.path.join(OUT, f"hourly_{names[k]}.parquet"))
    pd.concat(fund, ignore_index=True).to_parquet(os.path.join(OUT, "funding.parquet"))
    if glob.glob(os.path.join(RAW, "fx", "*.zip")):
        load_fx().to_frame().to_parquet(os.path.join(OUT, "fx_eurusdt.parquet"))
    json.dump(quality, open(os.path.join(OUT, "data_quality.json"), "w"), indent=0, sort_keys=True)
    print("symbols", len(quality), "hours", len(idx))

if __name__ == "__main__":
    main()
