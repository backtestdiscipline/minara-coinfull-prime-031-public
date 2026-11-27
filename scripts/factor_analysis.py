"""Factor rank ICs and cross-correlations within Universe B for one period.
Forward return = execution-consistent: 1h VWAP at D 00:00-01:00 to 1h VWAP at D+1 00:00-01:00.
usage: .venv/bin/python scripts/factor_analysis.py dev|val
"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from cfp import signals as S, study as ST

which = sys.argv[1]; period = ST.DEV if which == "dev" else ST.VAL
OUT = os.path.join(ST.ROOT, "results", which); os.makedirs(OUT, exist_ok=True)
P, fund, fx = ST.load(); B = ST.build(P, fund); F, U = B["F"], B["U"]
vw = (P["qvol"] / P["vol"]).where(P["vol"] > 0)
v0 = vw[vw.index.hour == 0]; v0.index = v0.index.floor("D")
fwd = v0.shift(-1) / v0 - 1.0
uni = U["B"]
mom = sum(S.zscore_rows(F[f"R{h}"], uni) for h in (4, 8, 15)) / 3.0
fac = {"mom": mom, "madev": F["MADEV"], "fund(-)": -F["FUND"], "volvol(-)": -F["VOLVOL"], "rev(-R1)": -F["R1"],
       "composite": S.composite(F, uni, ST.PRIMARY)}
d0, d1 = period
days = uni.index[(uni.index >= d0) & (uni.index < d1)]
# the last validation day's forward return would need 2024-12-30 data: excluded
days = [d for d in days if d + pd.Timedelta(days=1) < d1 or which == "dev"]
ics = {k: [] for k in fac}
for d in days:
    m = uni.loc[d]
    r = fwd.loc[d, m[m].index]
    for k, f in fac.items():
        x = f.loc[d, m[m].index]
        ok = x.notna() & r.notna()
        ics[k].append(x[ok].rank().corr(r[ok].rank()) if ok.sum() > 5 else np.nan)
ic = pd.DataFrame(ics, index=days)
summ = pd.DataFrame({"mean_ic": ic.mean(), "t_stat": ic.mean() / ic.std() * np.sqrt(ic.count()), "frac_pos": (ic > 0).mean(), "days": ic.count()})
by_year = ic.groupby(ic.index.year).mean()
# average daily cross-sectional Spearman correlations among the five oriented factors
names = [k for k in fac if k != "composite"]
acc = np.zeros((5, 5)); n = 0
for d in days[::5]:
    m = uni.loc[d]; X = pd.DataFrame({k: fac[k].loc[d, m[m].index] for k in names}).dropna()
    if len(X) > 10:
        acc += X.rank().corr().values; n += 1
corr = pd.DataFrame(acc / n, index=names, columns=names)
summ.to_csv(os.path.join(OUT, "factor_ic_summary.csv")); by_year.to_csv(os.path.join(OUT, "factor_ic_by_year.csv"))
corr.to_csv(os.path.join(OUT, "factor_correlations.csv")); ic.to_csv(os.path.join(OUT, "factor_ic_daily.csv"))
print(summ.round(4)); print(by_year.round(4)); print(corr.round(2))
