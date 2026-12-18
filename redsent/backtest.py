"""A walk-forward, long/short, daily-rebalanced backtest with trading costs.

The rule:
  At each day's close, rank the tickers that have a signal. Buy the top
  `quantile` and short the bottom `quantile`, equal weight, 50% of capital per
  side (so the book is market-neutral). Hold until the next close. Repeat.

Walk-forward:
  We never pick the signal using data we then trade on. The timeline is cut into
  blocks: look at the previous `train_days`, pick the candidate signal with the
  best average daily IC there (and its direction), then trade it for the next
  `test_days`. Slide forward and repeat. The stitched-together test blocks are
  the only returns we report as "out of sample".

Costs:
  Every day we pay `cost_bps` basis points on the fraction of the book we trade
  (turnover). Daily-rebalanced signals trade a lot, so this matters.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .analysis import daily_ic
from .config import BacktestConfig


def target_weights(day: pd.DataFrame, signal: str, quantile: float, min_names: int,
                   direction: float = 1.0) -> pd.Series:
    d = day[["ticker", signal]].dropna()
    if len(d) < min_names:
        return pd.Series(dtype=float)
    s = d.set_index("ticker")[signal] * direction
    k = max(1, int(round(len(s) * quantile)))
    ranked = s.sort_values()
    w = pd.Series(0.0, index=s.index)
    w[ranked.index[-k:]] = 0.5 / k
    w[ranked.index[:k]] = -0.5 / k
    return w


def run_rule(panel: pd.DataFrame, plan: pd.DataFrame, cfg: BacktestConfig) -> pd.DataFrame:
    """Trade the (date -> signal, direction) plan and return daily P&L."""
    by_day = {d: g for d, g in panel.groupby("date")}
    rets = panel.pivot_table(index="date", columns="ticker", values="next_ret")
    prev = pd.Series(dtype=float)
    rows = []
    for date, (sig, direction) in plan[["signal", "direction"]].iterrows():
        if date not in by_day:
            continue
        w = target_weights(by_day[date], sig, cfg.quantile, cfg.min_names, direction)
        r = rets.loc[date].reindex(w.index).fillna(0.0) if len(w) else pd.Series(dtype=float)
        gross = float((w * r).sum()) if len(w) else 0.0
        allnames = w.index.union(prev.index)
        turnover = float((w.reindex(allnames, fill_value=0) - prev.reindex(allnames, fill_value=0)).abs().sum())
        cost = turnover * cfg.cost_bps / 1e4
        rows.append({"date": date, "signal": sig, "direction": direction, "n_names": len(w),
                     "gross": gross, "turnover": turnover, "cost": cost, "net": gross - cost})
        prev = w
    return pd.DataFrame(rows).set_index("date") if rows else pd.DataFrame()


def walk_forward_plan(panel: pd.DataFrame, cfg: BacktestConfig) -> pd.DataFrame:
    dates = np.sort(panel["date"].unique())
    plan = []
    start = cfg.train_days
    while start < len(dates):
        train = panel[(panel["date"] >= dates[start - cfg.train_days]) & (panel["date"] < dates[start])]
        best, best_ic = None, -np.inf
        for sig in cfg.candidate_signals:
            ic = daily_ic(train, sig, min_names=cfg.min_names)
            if len(ic) < 10:
                continue
            if abs(ic.mean()) > best_ic:
                best, best_ic, direction = sig, abs(ic.mean()), float(np.sign(ic.mean()) or 1.0)
        block = dates[start:start + cfg.test_days]
        if best is not None:
            plan += [{"date": d, "signal": best, "direction": direction, "train_ic": best_ic} for d in block]
        start += cfg.test_days
    return pd.DataFrame(plan).set_index("date") if plan else pd.DataFrame(columns=["signal", "direction"])


def fixed_plan(panel: pd.DataFrame, signal: str, direction: float = 1.0) -> pd.DataFrame:
    dates = np.sort(panel["date"].unique())
    return pd.DataFrame({"signal": signal, "direction": direction}, index=pd.Index(dates, name="date"))


def metrics(pnl: pd.Series, periods: int = 252) -> dict:
    pnl = pnl.dropna()
    if len(pnl) < 2:
        return {}
    equity = (1 + pnl).cumprod()
    dd = equity / equity.cummax() - 1
    sd = pnl.std(ddof=1)
    return {
        "days": len(pnl),
        "total_return": equity.iloc[-1] - 1,
        "ann_return": equity.iloc[-1] ** (periods / len(pnl)) - 1,
        "ann_vol": sd * np.sqrt(periods),
        "sharpe": pnl.mean() / sd * np.sqrt(periods) if sd > 0 else np.nan,
        "max_drawdown": dd.min(),
        "hit_rate": (pnl > 0).mean(),
    }


def placebo_sharpes(panel: pd.DataFrame, plan: pd.DataFrame, cfg: BacktestConfig,
                    n: int = 50, seed: int = 0) -> np.ndarray:
    """Re-run the same plan with each day's signal shuffled across tickers.

    This is what 'no information' looks like with the same costs and turnover. If
    the real Sharpe isn't far into the right tail of this distribution, it's noise.
    """
    rng = np.random.default_rng(seed)
    sigs = list(set(plan["signal"]))
    out = []
    for _ in range(n):
        p = panel.copy()
        for s in sigs:
            p[s] = p.groupby("date")[s].transform(lambda x: rng.permutation(x.values))
        res = run_rule(p, plan, cfg)
        out.append(metrics(res["net"]).get("sharpe", np.nan) if len(res) else np.nan)
    return np.array(out)
