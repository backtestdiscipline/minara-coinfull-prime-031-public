"""Deterministic hourly-marked portfolio accounting for USDT-margined linear perpetuals.

Inputs are plain arrays so synthetic fixtures can drive the engine directly.
Event order per day D (t = D 00:00 UTC):
  1. funding stamped at t settles on pre-trade positions (price = close of the hour ending at t)
  2. equity E_t marked at those closes
  3. target quantities from weights(D) * E_t / ref price (ref = close of hour ending at t), lot-rounded toward 0
  4. orders fill in hour `exec_hour` at that hour's VWAP (qvol/vol), or at ref for exec='close'
  5. every hour: mark at close, settle funding stamped at the hour end... (stamps inside the day), check
     delisting (series end) and maintenance margin.
"""
from dataclasses import dataclass, field
import numpy as np, pandas as pd

@dataclass
class Config:
    cost_bps: float = 10.0          # fee + slippage per executed side
    tolerance: float = 0.08         # relative band (fraction of |target| notional)
    tol_mode: str = "relative"      # 'relative' | 'absolute' | 'none'
    exec_mode: str = "vwap"         # 'vwap' | 'close'
    exec_hour: int = 0              # hour of day D whose VWAP fills the orders
    min_notional: float = 5.0
    mmr: float = 0.05
    liq_fee: float = 0.0125
    initial_usdt: float = 10000.0

@dataclass
class Market:
    hours: pd.DatetimeIndex           # hourly bar open times (UTC), contiguous
    symbols: list
    close: np.ndarray                 # [H, N] raw close (NaN when no bar)
    vwap: np.ndarray                  # [H, N] qvol/vol, NaN if vol==0 or no bar
    high: np.ndarray
    low: np.ndarray
    funding: np.ndarray               # [H, N] rate settled at the *start* of hour row (stamp == bar open), NaN none
    step: np.ndarray                  # [N] lot step
    last_hour: np.ndarray             # [N] index of last bar in the series (delisting), -1 none
    data_end: int                     # index of last hour row in the permitted window

def _ffill(a):
    a = a.copy()
    mask = np.isnan(a)
    idx = np.where(~mask, np.arange(a.shape[0])[:, None], 0)
    np.maximum.accumulate(idx, axis=0, out=idx)
    out = a[idx, np.arange(a.shape[1])]
    out[np.isnan(a) & (idx == 0) & np.isnan(a[0])] = np.nan
    return out

def run(mkt: Market, weights: pd.DataFrame, cfg: Config, start: pd.Timestamp, end: pd.Timestamp, record_trades=True):
    """weights: index = signal dates (UTC midnight), columns subset of mkt.symbols, signed fraction of equity.
    Simulates from `start` (first signal) to terminal liquidation at `end` (exclusive hour boundary)."""
    H, N = mkt.close.shape
    sym_ix = {s: i for i, s in enumerate(mkt.symbols)}
    W = np.zeros((len(weights), N))
    for j, s in enumerate(weights.columns):
        if s not in sym_ix:
            assert (weights[s].fillna(0) == 0).all(), f"nonzero weight for symbol outside market: {s}"
            continue
        W[:, sym_ix[s]] = weights[s].fillna(0).values
    wdates = {d: k for k, d in enumerate(weights.index)}
    mark = _ffill(mkt.close)                       # valuation only
    h0 = mkt.hours.get_loc(start); hend = mkt.hours.get_loc(end - pd.Timedelta(hours=1))
    c = cfg.cost_bps / 1e4
    q = np.zeros(N); avg = np.zeros(N)
    wallet = cfg.initial_usdt
    acc = dict(realized=0.0, funding=0.0, costs=0.0, liq_fee=0.0, funding_long=0.0, funding_short=0.0)
    pnl_long = 0.0; pnl_short = 0.0
    sym_price = np.zeros(N); sym_fund = np.zeros(N); sym_cost = np.zeros(N)
    traded = 0.0; orders = 0; skipped_min = 0; unfilled = 0; forced = 0; ffill_hours = 0; missing_funding = 0
    trades = []; unfilled_list = []
    eq_h = []; eq_t = []; stress = []; mutil = []; gross_h = []; long_h = []; short_h = []
    liquidated = False
    prev_mark = mark[h0 - 1].copy()
    def equity_at(px):
        return wallet + np.nansum(q * (px - avg))
    def trade(i, dq, px, hrow, reason):
        nonlocal wallet, traded, orders
        if dq == 0:
            return
        qo = q[i]; qn = qo + dq
        if qo != 0 and np.sign(qo) != np.sign(dq):            # reducing or flipping
            closed = min(abs(dq), abs(qo)) * np.sign(qo)
            r = closed * (px - avg[i])
            wallet += r; acc["realized"] += r
            if abs(dq) > abs(qo):
                avg[i] = px
            elif qn == 0:
                avg[i] = 0.0
        else:
            avg[i] = (abs(qo) * avg[i] + abs(dq) * px) / (abs(qo) + abs(dq))
        notional = abs(dq) * px
        cost = notional * c
        wallet -= cost; acc["costs"] += cost; sym_cost[i] += cost
        traded += notional; orders += 1
        q[i] = qn
        if record_trades:
            trades.append((mkt.hours[hrow], mkt.symbols[i], reason, dq, px, notional, cost))
    h = h0
    while h <= hend and not liquidated:
        day = mkt.hours[h].floor("D")
        # ---- 1. funding stamped at t (start of hour h) on pre-trade positions
        def settle(hrow, px):
            nonlocal wallet, missing_funding
            fr = mkt.funding[hrow]
            held = q != 0
            if not held.any():
                return
            ok = held & ~np.isnan(fr)
            cf = -q[ok] * px[ok] * fr[ok]
            wallet += cf.sum(); acc["funding"] += cf.sum()
            sym_fund[ok] += cf
            acc["funding_long"] += cf[q[ok] > 0].sum(); acc["funding_short"] += cf[q[ok] < 0].sum()
        ref = mark[h - 1]
        settle(h, ref)
        E = equity_at(ref)
        eq_t.append((mkt.hours[h], E))
        # ---- 3. targets
        k = wdates.get(day)
        tgt_q = q.copy()
        if k is not None:
            w = W[k]
            with np.errstate(invalid="ignore", divide="ignore"):
                raw = w * E / ref
            raw = np.where(np.isfinite(raw), raw, 0.0)
            tgt_q = np.trunc(raw / mkt.step) * mkt.step
            tgt_q[w == 0] = 0.0
            for i in np.nonzero((tgt_q != q))[0]:
                tn, cn = tgt_q[i] * ref[i], q[i] * ref[i]
                if tgt_q[i] != 0 and q[i] != 0 and np.sign(tgt_q[i]) == np.sign(q[i]):
                    if cfg.tol_mode == "relative" and abs(cn - tn) <= cfg.tolerance * abs(tn):
                        tgt_q[i] = q[i]; continue
                if cfg.tol_mode == "absolute" and abs(tn - cn) < cfg.tolerance * E:
                    tgt_q[i] = q[i]; continue
                if tgt_q[i] != 0 and abs((tgt_q[i] - q[i]) * ref[i]) < cfg.min_notional:
                    tgt_q[i] = q[i]; skipped_min += 1; continue
        pending = np.nonzero(tgt_q != q)[0]
        pre = q.copy(); pre_px = ref.copy()
        if cfg.exec_mode == "close" and len(pending):
            for i in pending:
                trade(i, tgt_q[i] - q[i], ref[i], h, "rebalance")
            pending = []
        # ---- hourly loop over the day
        for hh in range(h, min(h + 24, hend + 1)):
            if hh > h:
                settle(hh, mark[hh - 1])
            if cfg.exec_mode == "vwap" and hh == h + cfg.exec_hour and len(pending):
                for i in pending:
                    px = mkt.vwap[hh, i]
                    if np.isnan(px):
                        unfilled += 1; unfilled_list.append((mkt.hours[hh], mkt.symbols[i], q[i], tgt_q[i])); continue
                    # price pnl of pre-trade qty up to fill, assigned to its side
                    seg = q[i] * (px - prev_mark[i])
                    if q[i] > 0: pnl_long += seg
                    elif q[i] < 0: pnl_short += seg
                    sym_price[i] += seg
                    prev_mark[i] = px
                    trade(i, tgt_q[i] - q[i], px, hh, "rebalance")
                pending = []
            px = mark[hh]
            if np.isnan(mkt.close[hh][q != 0]).any():
                ffill_hours += int(np.isnan(mkt.close[hh][q != 0]).sum())
            seg = np.where(q != 0, q * (px - prev_mark), 0.0)
            seg = np.nan_to_num(seg)
            pnl_long += seg[q > 0].sum(); pnl_short += seg[q < 0].sum(); sym_price += seg
            prev_mark = np.where(np.isnan(px), prev_mark, px)
            # delisting: series ends inside the permitted window -> forced close at last close
            dl = np.nonzero((mkt.last_hour == hh) & (q != 0) & (mkt.last_hour < mkt.data_end))[0]
            for i in dl:
                trade(i, -q[i], px[i], hh, "forced_delisting"); forced += 1
            Eh = equity_at(px)
            gross = np.nansum(np.abs(q) * px)
            maint = cfg.mmr * gross
            lo = np.where(np.isnan(mkt.low[hh]), px, mkt.low[hh]); hi = np.where(np.isnan(mkt.high[hh]), px, mkt.high[hh])
            worst = np.where(q > 0, lo, np.where(q < 0, hi, px))
            Ew = equity_at(worst)
            eq_h.append(Eh); stress.append(Ew); mutil.append(maint / Eh if Eh > 0 else np.inf)
            gross_h.append(gross / Eh if Eh > 0 else np.nan)
            long_h.append(np.nansum(np.where(q > 0, q * px, 0)) / Eh if Eh > 0 else np.nan)
            short_h.append(np.nansum(np.where(q < 0, -q * px, 0)) / Eh if Eh > 0 else np.nan)
            if Eh <= maint and gross > 0:
                for i in np.nonzero(q)[0]:
                    fee = abs(q[i]) * px[i] * cfg.liq_fee
                    wallet -= fee; acc["liq_fee"] += fee
                    trade(i, -q[i], px[i], hh, "liquidation")
                liquidated = True
                break
        h += 24
    # ---- terminal liquidation at the final close
    last = min(h - 1, hend)
    px = mark[last]
    for i in np.nonzero(q)[0]:
        trade(i, -q[i], px[i], last, "terminal")
    final = wallet
    eq_index = mkt.hours[h0:h0 + len(eq_h)] + pd.Timedelta(hours=1)
    res = dict(
        hourly=pd.DataFrame({"equity": eq_h, "stress_equity": stress, "margin_util": mutil, "gross": gross_h,
                             "long": long_h, "short": short_h}, index=eq_index),
        final=final, initial=cfg.initial_usdt, liquidated=liquidated,
        realized=acc["realized"], funding=acc["funding"], funding_long=acc["funding_long"],
        funding_short=acc["funding_short"], costs=acc["costs"], liq_fee=acc["liq_fee"],
        price_long=pnl_long, price_short=pnl_short, traded=traded, orders=orders,
        skipped_min_notional=skipped_min, unfilled=unfilled,
        unfilled_list=pd.DataFrame(unfilled_list, columns=["time", "symbol", "qty", "target"]), forced=forced, ffill_position_hours=ffill_hours,
        sym_price=pd.Series(sym_price, index=mkt.symbols), sym_funding=pd.Series(sym_fund, index=mkt.symbols),
        sym_cost=pd.Series(sym_cost, index=mkt.symbols),
        trades=pd.DataFrame(trades, columns=["time", "symbol", "reason", "dqty", "price", "notional", "cost"]),
    )
    res["recon_error"] = final - (cfg.initial_usdt + acc["realized"] + acc["funding"] - acc["costs"] - acc["liq_fee"])
    res["attrib_error"] = (final - cfg.initial_usdt) - (pnl_long + pnl_short + acc["funding"] - acc["costs"] - acc["liq_fee"])
    return res
