"""Static report figures (PNG). Data tables backing each figure are the daily_*.csv files in results/."""
import os, sys
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.dates as mdates
def fmt(ax, val):
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7] if val else [1, 7]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y" if not val else "%b"))
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "results", "figures"); os.makedirs(OUT, exist_ok=True)
SURF, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
S1, S2, S3 = "#2a78d6", "#eb6834", "#1baf7a"
plt.rcParams.update({"svg.hashsalt": "cfp031", "svg.fonttype": "none", "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.facecolor": SURF, "figure.facecolor": SURF, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False})
def load(per, name):
    d = pd.read_csv(os.path.join(ROOT, "results", per, f"daily_{name}.csv"), index_col=0, parse_dates=True)
    return d.equity_constfx_eur / d.equity_constfx_eur.iloc[0]
series = [("Primary · Universe B (point-in-time)", "primary_B_G0.65_c10_10k", S1),
          ("Primary · Universe A (published list)", "primary_A_G0.65_c10_10k", S2),
          ("Primary · Universe C (top 51)", "primary_C_G0.65_c10_10k", S3)]
fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={"width_ratios": [3, 1]}, sharey=True)
for ax, per, title in [(axes[0], "dev", "Development 2021–2023"), (axes[1], "val", "Validation 2024")]:
    ends = []
    for lab, n, col in series:
        e = load(per, n); ax.plot(e.index, e.values, color=col, lw=2, label=lab); ends.append((e.iloc[-1], e.index[-1]))
    ys = sorted(range(3), key=lambda i: ends[i][0])
    for rank, i in enumerate(ys):
        ax.annotate(f"{ends[i][0]:.2f}×", (ends[i][1], ends[i][0]), xytext=(4, (rank - 1) * 9 if per == "val" else 0), textcoords="offset points", color=INK2, fontsize=9, va="center")
    fmt(ax, per == "val")
    ax.axhline(1, color=INK2, lw=0.8)
    ax.set_title(title, color=INK, loc="left", fontsize=11)
axes[0].set_ylabel("Equity, constant-FX EUR (start = 1)")
axes[0].legend(frameon=False, loc="upper left", fontsize=9)
fig.suptitle("CoinFull-style five-factor long-short, 0.65× gross, Base cost 10 bp/side, €10k", x=0.01, ha="left", color=INK, fontsize=12)
fig.text(0.01, 0.005, "Source: Binance USD-M public archive; calculations: Discovery 031. Each period starts a fresh account.", color=INK2, fontsize=8)
fig.tight_layout(rect=(0, 0.03, 1, 0.95)); fig.savefig(os.path.join(OUT, "equity_curves.png"), dpi=150); fig.savefig(os.path.join(OUT, "equity_curves.svg")); plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(12, 3.6), gridspec_kw={"width_ratios": [3, 1]}, sharey=True)
for ax, per, title in [(axes[0], "dev", "Development 2021–2023"), (axes[1], "val", "Validation 2024")]:
    e = load(per, "primary_B_G0.65_c10_10k"); dd = e / e.cummax() - 1
    ax.fill_between(dd.index, dd.values, 0, color=S1, alpha=0.35, lw=0); ax.plot(dd.index, dd.values, color=S1, lw=1.5)
    ax.axhline(-0.15, color=INK, lw=1, ls="--"); ax.annotate("−15% limit", (dd.index[0], -0.15), xytext=(2, 4), textcoords="offset points", color=INK, fontsize=9)
    ax.annotate(f"max {dd.min():.0%}", (dd.idxmin(), dd.min()), xytext=(4, -2), textcoords="offset points", color=INK2, fontsize=9)
    ax.set_title(title, color=INK, loc="left", fontsize=11); fmt(ax, per == "val")
axes[0].set_ylabel("Drawdown from peak")
axes[0].yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
fig.suptitle("Primary (Universe B, 0.65×, Base cost): daily drawdown, constant-FX EUR", x=0.01, ha="left", color=INK, fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.93)); fig.savefig(os.path.join(OUT, "drawdown_primary.png"), dpi=150); fig.savefig(os.path.join(OUT, "drawdown_primary.svg")); plt.close(fig)
print("figures written")
# strip trailing whitespace from SVG lines (matplotlib emits it; keeps downstream diff checks clean)
for name in ("equity_curves.svg", "drawdown_primary.svg"):
    p = os.path.join(OUT, name)
    txt = "\n".join(line.rstrip() for line in open(p).read().split("\n"))
    open(p, "w").write(txt)
