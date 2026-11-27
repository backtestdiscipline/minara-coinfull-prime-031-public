"""Run every preregistered configuration for one period.

usage: .venv/bin/python scripts/run_period.py dev|val [--orient m,a,f,v,r]
Development runs the full preregistered grid; validation runs only frozen configurations
(the primary and, if given, one development-selected orientation).
"""
import itertools, json, os, sys, time
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from cfp import signals as S, engine as E, metrics as M, study as ST

which = sys.argv[1]
period = ST.DEV if which == "dev" else ST.VAL
sel = None
if "--orient" in sys.argv:
    sel = tuple(int(x) for x in sys.argv[sys.argv.index("--orient") + 1].split(","))
OUT = os.path.join(ST.ROOT, "results", which); os.makedirs(OUT, exist_ok=True)
t0 = time.time()
P, fund, fx = ST.load()
B = ST.build(P, fund)
F, U = B["F"], B["U"]
btc = ST.btc_daily_returns(P)
syms = sorted(set(U["A"].columns[U["A"].any()]) | set(U["B"].columns[U["B"].any()]) | set(U["C"].columns[U["C"].any()]) | {"BTCUSDT"})
mkt, stepsrc = ST.market(P, fund, syms)
print("setup", round(time.time() - t0, 1), "s; symbols", len(syms), flush=True)
EUR0 = {"5k": 5000.0, "10k": 10000.0}
rate0 = fx[fx.index < period[0]].iloc[-1]

rows, keep = [], {}
def go(name, w, G=None, cost=10.0, acct="10k", save=False, **kw):
    w = ST.period_weights(w, period)
    cfg = E.Config(cost_bps=cost, initial_usdt=EUR0[acct] * rate0, **kw)
    res = E.run(mkt, w, cfg, period[0], period[1], record_trades=save)
    s, daily, eur, const = M.summarize(res, fx, btc, label=name)
    s.update(dict(G=G, cost_bps=cost, account=acct, **{k: v for k, v in kw.items()}))
    rows.append(s)
    if save:
        keep[name] = (res, daily, eur, const)
    return s, res, daily

def strat(uni, orient, G, use=(1, 1, 1, 1, 1), vv="VOLVOL"):
    sc = S.composite(F, U[uni] if isinstance(uni, str) else uni, orient, use, vv)
    return S.long_short_weights(sc, U[uni] if isinstance(uni, str) else uni, G)[0]

Gs = [1.30, 0.65, 0.325]
configs = [("primary", ST.PRIMARY)] + ([("selected", sel)] if sel and sel != ST.PRIMARY else [])
for tag, ori in configs:
    for G in Gs:
        w = strat("B", ori, G)
        for cost in [0.0, 5.0, 10.0, 16.0, 26.0]:
            go(f"{tag}_B_G{G}_c{cost:g}_10k", w, G, cost, save=(cost in (10.0, 16.0) and G == 0.65))
        for cost in [10.0, 16.0]:
            go(f"{tag}_B_G{G}_c{cost:g}_5k", w, G, cost, acct="5k", save=(cost == 10.0 and G == 0.65))
    for uni, n in [("A", None), ("C", None)]:
        for G in [1.30, 0.65]:
            w = strat(uni, ori, G)
            for cost in [0.0, 10.0, 16.0]:
                go(f"{tag}_{uni}_G{G}_c{cost:g}_10k", w, G, cost, save=(cost == 10.0 and G == 0.65))
    w65 = strat("B", ori, 0.65); w13 = strat("B", ori, 1.30)
    go(f"{tag}_B_G0.65_c10_notol", w65, 0.65, 10.0, tol_mode="none")
    go(f"{tag}_B_G1.3_c10_abstol", w13, 1.30, 10.0, tol_mode="absolute")
    go(f"{tag}_B_G1.3_c10_notol", w13, 1.30, 10.0, tol_mode="none")
    for G, w in [(0.65, w65), (1.30, w13)]:
        go(f"{tag}_B_G{G}_c10_exech1", w, G, 10.0, exec_hour=1)
        go(f"{tag}_B_G{G}_c10_execclose", w, G, 10.0, exec_mode="close")
        go(f"{tag}_B_G{G}_c2_execclose_vendorlike", w, G, 2.0, exec_mode="close")

if which == "dev":
    # bounded orientation investigation (8 combinations), base and adverse
    for f, v, r in itertools.product([-1, 1], [-1, 1], [-1, 1]):
        ori = (1, 1, f, v, r); w = strat("B", ori, 0.65)
        for cost in [10.0, 16.0]:
            go(f"orient_{f:+d}{v:+d}{r:+d}_B_G0.65_c{cost:g}", w, 0.65, cost)
    # single factors and ablations (primary orientation), plus volume-volatility alternatives standalone
    names = ["mom", "madev", "fund", "volvol", "rev"]
    for i, n in enumerate(names):
        use = tuple(int(j == i) for j in range(5)); go(f"single_{n}_B_G0.65_c10", strat("B", ST.PRIMARY, 0.65, use), 0.65, 10.0)
        go(f"single_{n}_B_G0.65_c0", strat("B", ST.PRIMARY, 0.65, use), 0.65, 0.0)
        use = tuple(int(j != i) for j in range(5)); go(f"ablate_{n}_B_G0.65_c10", strat("B", ST.PRIMARY, 0.65, use), 0.65, 10.0)
    for vv in ["VOLCV", "VOLSTD_BASE"]:
        for o in (-1, 1):
            go(f"single_{vv}{o:+d}_B_G0.65_c10", strat("B", (1, 1, -1, o, -1), 0.65, (0, 0, 0, 1, 0), vv), 0.65, 10.0)
    # benchmarks with identical engine
    idx = U["B"].index
    wb = pd.DataFrame(0.0, index=idx, columns=["BTCUSDT"]); wb["BTCUSDT"] = 1.0
    go("bench_btc_long_1x_c10", wb, 1.0, 10.0, save=True)
    ew = U["B"].astype(float); ew = ew.div(ew.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)
    go("bench_ew_B_long_1x_c10", ew, 1.0, 10.0, save=True)
    Fm = dict(F); go("bench_mom15_B_G0.65_c10", S.long_short_weights(S.zscore_rows(F["R15"], U["B"]), U["B"], 0.65)[0], 0.65, 10.0)
    go("bench_funding_B_G0.65_c10", S.long_short_weights(S.zscore_rows(-F["FUND"], U["B"]), U["B"], 0.65)[0], 0.65, 10.0)
    for seed in range(20):
        rng = np.random.default_rng(seed)
        rs = pd.DataFrame(rng.random(U["B"].shape), index=idx, columns=U["B"].columns)
        go(f"bench_random{seed:02d}_B_G0.65_c10", S.long_short_weights(rs, U["B"], 0.65)[0], 0.65, 10.0)
    # break-even per-side cost (net CAGR = 0 and = 8%), primary B
    be = {}
    for G in [0.65, 1.30]:
        w = strat("B", ST.PRIMARY, G)
        for target in [0.0, 0.08]:
            lo, hi = -20.0, 60.0
            f = lambda c: go("_be", w, G, c)[0]["cagr_usdt"] - target
            flo, fhi = f(lo), f(hi)
            if flo * fhi > 0:
                be[f"G{G}_cagr{target:g}"] = None; continue
            for _ in range(14):
                mid = (lo + hi) / 2; fm = f(mid)
                if fm * flo > 0: lo, flo = mid, fm
                else: hi = mid
            be[f"G{G}_cagr{target:g}"] = round((lo + hi) / 2, 2)
    rows[:] = [r for r in rows if r["label"] != "_be"]
    json.dump(be, open(os.path.join(OUT, "break_even_bps.json"), "w"), indent=1)

pd.DataFrame(rows).to_csv(os.path.join(OUT, "summary.csv"), index=False)
for name, (res, daily, eur, const) in keep.items():
    d = pd.DataFrame({"equity_usdt": daily, "equity_eur": eur, "equity_constfx_eur": const})
    d.to_csv(os.path.join(OUT, f"daily_{name}.csv"))
    res["hourly"].to_csv(os.path.join(OUT, f"hourly_{name}.csv.gz"))
    res["trades"].to_csv(os.path.join(OUT, f"trades_{name}.csv.gz"), index=False)
    pd.DataFrame({"price": res["sym_price"], "funding": res["sym_funding"], "cost": res["sym_cost"]}).assign(
        net=lambda x: x.price + x.funding - x.cost).query("price != 0 or cost != 0").sort_values("net").to_csv(
        os.path.join(OUT, f"per_symbol_{name}.csv"))
pd.DataFrame({"symbol": syms, "step_source": stepsrc}).to_csv(os.path.join(OUT, "lot_step_sources.csv"), index=False)
print("done", which, len(rows), "runs", round(time.time() - t0, 1), "s")
