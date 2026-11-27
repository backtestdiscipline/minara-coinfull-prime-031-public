"""Post-decision diagnostic (descriptive, not a gate input): calendar-year returns at the vendor's 1.3x
under three cost/fill assumptions, Universes A and B, 2021-2024 only (reserved 2025+ stays unopened).
Fresh 10,000 USDT account each year. Output: results/robustness/vendor_assumption_years.csv
"""
import os, sys
import pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from cfp import signals as S, engine as E, study as ST

P, fund, fx = ST.load(); B = ST.build(P, fund); F, U = B["F"], B["U"]
syms = sorted(set(B["elig"].columns[B["elig"].any()]) | {"BTCUSDT"}); mkt, _ = ST.market(P, fund, syms)
yrs = [(pd.Timestamp(f"{y}-01-01", tz="UTC"), pd.Timestamp(f"{y+1}-01-01", tz="UTC")) for y in (2021, 2022, 2023)] + [ST.VAL]
cfgs = [("study_base_10bp_vwap", dict(cost_bps=10)), ("vendor_style_2bp_close", dict(cost_bps=2, exec_mode="close")),
        ("frictionless_close", dict(cost_bps=0, exec_mode="close"))]
rows = []
for uni in ["A", "B"]:
    w = S.long_short_weights(S.composite(F, U[uni], ST.PRIMARY), U[uni], 1.3)[0]
    for nm, kw in cfgs:
        r = {"universe": uni, "assumption": nm}; g = 1.0
        for a, b in yrs:
            res = E.run(mkt, ST.period_weights(w, (a, b)), E.Config(initial_usdt=10000, **kw), a, b, record_trades=False)
            r[str(a.year)] = res["final"] / 1e4 - 1; g *= res["final"] / 1e4
        r["multiple_2021_2024"] = g
        rows.append(r)
out = pd.DataFrame(rows)
out.to_csv(os.path.join(ST.ROOT, "results", "robustness", "vendor_assumption_years.csv"), index=False, float_format="%.4f")
print(out.round(3).to_string(index=False))
