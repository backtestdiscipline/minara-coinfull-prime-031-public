"""Assemble the aggregate publication record results/publication/result.json from committed results.
No new computation of returns: every number is read from results/{dev,val,robustness}."""
import json, os
import pandas as pd
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
R = lambda *p: os.path.join(ROOT, "results", *p)
OUT = R("publication"); os.makedirs(OUT, exist_ok=True)
dev = pd.read_csv(R("dev", "summary.csv")).set_index("label")
val = pd.read_csv(R("val", "summary.csv")).set_index("label")
rob = pd.read_csv(R("robustness", "robustness_summary.csv")).set_index("label")
keep = ["initial_eur", "final_eur", "cagr_eur", "cagr_constfx", "mdd_daily", "mdd_hourly", "mdd_stress", "sharpe", "sortino",
        "calmar", "beta_btc", "price_long", "price_short", "funding", "costs", "turnover_per_year_x_equity", "orders",
        "avg_gross", "max_margin_util", "liquidated"]
def pick(df, labels):
    return {l: {k: (None if pd.isna(df.at[l, k]) else (bool(df.at[l, k]) if k == "liquidated" else float(df.at[l, k]))) for k in keep} for l in labels}
runs = [f"primary_B_G{g}_c{c}_{a}" for g in ["1.3", "0.65", "0.325"] for c in ["0", "5", "10", "16", "26"] for a in ["10k"]] + \
       [f"primary_B_G{g}_c{c}_5k" for g in ["1.3", "0.65", "0.325"] for c in ["10", "16"]] + \
       [f"primary_{u}_G{g}_c{c}_10k" for u in "AC" for g in ["1.3", "0.65"] for c in ["0", "10", "16"]]
diag = [l for l in dev.index if l.startswith("primary_B_") and ("tol" in l or "exec" in l)]
ic = {p: pd.read_csv(R(p, "factor_ic_summary.csv"), index_col=0).round(4).to_dict(orient="index") for p in ["dev", "val"]}
res = {
    "study": "Discovery 031 — Minara CoinFull Prime independent replication",
    "decision": "STOP — FRAGILE_FACTOR_SELECTION",
    "gates": {"G1_dev_return": "PASS", "G2_dev_drawdown": "FAIL", "G3_dev_adverse_positive": "PASS",
              "G4_validation": "FAIL", "G5_not_survivorship_dependent": "PASS", "G6_not_fragile": "FAIL"},
    "periods": {"development": "2021-01-01 to 2024-01-01 UTC", "validation": "2024-01-01 to 2024-12-30 UTC (opened once)",
                "reserved_unopened": "2025-01-01 onward"},
    "conventions": {"cagr": "geometric, 365-day, on whole-account equity; constant-FX uses the period-start EURUSDT rate",
                    "costs": "fee + spread/slippage per executed side: 0/5/10/16/26 bp; Base = 10, Adverse = 16",
                    "fills": "1h VWAP 00:00-01:00 UTC after the signal unless stated", "mdd": "daily = 00:00 UTC marks; hourly = hourly closes"},
    "development": pick(dev, runs + diag), "validation": pick(val, [l for l in runs + diag if l in val.index]),
    "calendar_years_0.65x": pick(rob, [l for l in rob.index if l.startswith("year_")]),
    "exclude_top5_contributors": pick(rob, ["exclude_top5_dev_c10", "exclude_top5_val_c10"]),
    "orientation_search_dev": pick(dev, [l for l in dev.index if l.startswith("orient_")]),
    "single_and_ablation_dev": pick(dev, [l for l in dev.index if l.startswith(("single_", "ablate_"))]),
    "benchmarks_dev": pick(dev, [l for l in dev.index if l.startswith("bench_")]),
    "benchmarks_val": pick(rob, [l for l in rob.index if l.startswith("bench_")]),
    "break_even_bps_dev": json.load(open(R("dev", "break_even_bps.json"))),
    "factor_ic": ic,
    "robustness": json.load(open(R("robustness", "robustness.json"))),
    "vendor_assumption_years_1.3x": pd.read_csv(R("robustness", "vendor_assumption_years.csv")).to_dict(orient="records"),
}
json.dump(res, open(os.path.join(OUT, "result.json"), "w"), indent=1, ensure_ascii=False)
print("result.json written", len(json.dumps(res)))
