"""Stage 1 data coverage and integrity tables (no strategy returns)."""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from cfp import study as ST, signals as S

OUT = os.path.join(ST.ROOT, "results", "stage1"); os.makedirs(OUT, exist_ok=True)
P, fund, fx = ST.load()
B = ST.build(P, fund)
q = json.load(open(os.path.join(ST.CACHE, "data_quality.json")))
C = P["close"]
# symbols with any bar per year
yr = C.notna().groupby(C.index.year).any().sum(axis=1).rename("symbols_with_data")
# integrity totals
tot = {k: int(sum(v.get(k, 0) for v in q.values())) for k in ["rows", "duplicates", "conflicting_duplicates", "misaligned", "missing_hours_inside_span", "zero_volume_hours"]}
tot["symbols"] = len(q)
# funding gaps: inside each symbol's funding span, gaps > 8h + 1h
gaps = []
for s, g in fund.groupby("symbol"):
    t = g["time"].sort_values()
    d = t.diff().dt.total_seconds() / 3600
    gaps.append(dict(symbol=s, events=len(t), first=t.iloc[0], last=t.iloc[-1], max_gap_h=d.max(), gaps_gt_9h=int((d > 9).sum()),
                     interval_4h_events=int((d.round() == 4).sum()), interval_1h_events=int((d.round() == 1).sum())))
gaps = pd.DataFrame(gaps)
gaps.to_csv(os.path.join(OUT, "funding_coverage.csv"), index=False)
# kline span vs funding span coverage
first_bar = C.apply(lambda s: s.first_valid_index()); last_bar = C.apply(lambda s: s.last_valid_index())
span = pd.DataFrame({"first_bar": first_bar, "last_bar": last_bar}).join(gaps.set_index("symbol")[["first", "last", "events"]], how="left")
span["no_funding"] = span["events"].isna()
span.to_csv(os.path.join(OUT, "instrument_spans.csv"))
# eligible / universe counts per signal day
cnt = pd.DataFrame({"eligible": B["elig"].sum(axis=1), "A": B["U"]["A"].sum(axis=1), "B": B["U"]["B"].sum(axis=1), "C": B["U"]["C"].sum(axis=1)})
cnt = cnt.loc["2021-01-01":"2024-12-29"]
cnt.to_csv(os.path.join(OUT, "universe_counts_daily.csv"))
cnty = cnt.groupby(cnt.index.year).agg(["min", "median", "max"])
cnty.to_csv(os.path.join(OUT, "universe_counts_by_year.csv"))
# universe A availability: first eligible date per published ticker
a = B["U"]["A"]
afirst = pd.Series({s: (a[s][a[s]].index.min() if s in a.columns and a[s].any() else None) for s in B["a_list"]}, name="first_eligible")
afirst.to_csv(os.path.join(OUT, "universe_A_first_eligible.csv"))
# days per range of universe size
bins = {"B<16": int((cnt.B < 16).sum()), "B16-78": int(((cnt.B >= 16) & (cnt.B < 79)).sum()), "B=79": int((cnt.B == 79).sum()),
        "C<16": int((cnt.C < 16).sum()), "C16-50": int(((cnt.C >= 16) & (cnt.C < 51)).sum()), "C=51": int((cnt.C == 51).sum()),
        "A<16": int((cnt.A < 16).sum()), "A>=16": int((cnt.A >= 16).sum())}
# FX: EURUSDT vs ECB
ecb = pd.read_csv(os.path.join(ST.ROOT, "data", "meta", "ecb_eurusd.csv"), usecols=["TIME_PERIOD", "OBS_VALUE"])
ecb.index = pd.to_datetime(ecb.TIME_PERIOD).dt.tz_localize("UTC"); ecb = ecb.OBS_VALUE
j = pd.concat([fx, ecb], axis=1, keys=["eurusdt", "ecb"]).dropna()
fxs = dict(eurusdt_days=int(fx.notna().sum()), first=str(fx.index.min()), last=str(fx.index.max()),
           missing_calendar_days=int(len(pd.date_range(fx.index.min(), fx.index.max(), freq="D")) - len(fx)),
           mean_abs_diff_vs_ecb_pct=float((j.eurusdt / j.ecb - 1).abs().mean() * 100),
           max_abs_diff_vs_ecb_pct=float((j.eurusdt / j.ecb - 1).abs().max() * 100))
# BTC daily close cross-check vs a direct aggregation sanity: hourly 23:00 close equals next 00:00 open
o = P.get("open")
res = dict(integrity=tot, symbols_by_year=yr.to_dict(), universe_size_days=bins, fx=fxs,
           funding_symbols=int(gaps.shape[0]), funding_symbols_with_gap_gt_9h=int((gaps.gaps_gt_9h > 0).sum()),
           funding_total_gaps_gt_9h=int(gaps.gaps_gt_9h.sum()),
           instruments_without_funding=span.index[span.no_funding].tolist(),
           universe_A_never_eligible_by_2024=[s for s, v in afirst.items() if pd.isna(v)])
json.dump(res, open(os.path.join(OUT, "stage1_summary.json"), "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str)[:4000]); print(cnty)
