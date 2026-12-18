"""A walk-forward, long/short, daily-rebalanced backtest with trading costs.

The rule:
  At each day's close, rank the tickers that have a signal. Buy the top
  `quantile` and short the bottom `quantile`, equal weight, 50% of capital per
  side (so the book is market-neutral). Hold until the next close. Repeat.

Walk-forward:
  We never pick the signal using data we then trade on. The timeline is cut into
  blocks: look at the previous `train_days`, pick the candidate signal with the
  best average daily IC there (and its direction), then trade it for the next
  `test_days`. The training window stops `purge_days` short of the first traded
  day, because the most recent labels aren't known yet at decision time. Slide forward and repeat. The stitched-together test blocks are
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


def _side(s: pd.Series, k: int) -> pd.Index:
    """The k largest values of s. If the k-th and (k+1)-th are tied, the whole tied
    group is left out, so the result never depends on sort order."""
    desc = s.sort_values(ascending=False, kind="mergesort")
    if len(desc) > k and desc.iloc[k - 1] == desc.iloc[k]:
        return desc.index[desc > desc.iloc[k - 1]]
    return desc.index[:k]


def target_weights(day: pd.DataFrame, signal: str, quantile: float, min_names: int,
                   direction: float = 1.0) -> pd.Series:
    """Equal-weight long the top `quantile`, short the bottom, 50% of capital per side.

    Uses only the signal column, never returns, so which tickers are eligible can't
    depend on what happens tomorrow.
    """
    d = day[["ticker", signal]].dropna()
    if len(d) < min_names:
        return pd.Series(dtype=float)
    s = d.set_index("ticker")[signal] * direction
    k = max(1, int(round(len(s) * quantile)))
    longs, shorts = _side(s, k), _side(-s, k)
    w = pd.Series(0.0, index=s.index)
    if len(longs) and len(shorts):
        w[longs] = 0.5 / len(longs)
        w[shorts] = -0.5 / len(shorts)
    return w


def run_rule(panel: pd.DataFrame, plan: pd.DataFrame, cfg: BacktestConfig,
             execution: str = "moc", contributions: list | None = None) -> pd.DataFrame:
    """Trade the (date -> signal, direction) plan and return daily P&L.

    A missing next-day return (halt, delisting, bad data) is booked as 0 and
    counted in `missing`; it does not remove the name from the portfolio.
    Turnover depends on how we trade:
      * moc: we hold overnight, so we only trade the difference between today's
        target and yesterday's weights *after* they drifted with yesterday's returns.
      * next_open: every day starts and ends in cash, so we pay to open the whole
        book at the open and to close it at the close, even if it's the same book
        as yesterday. That's about 2.0 a day for a fully invested 50/50 book.

    Pass a list as `contributions` to collect each position's P&L
    (date, ticker, weight, return, pnl) for attribution.
    """
    by_day = {d: g for d, g in panel.groupby("date")}
    rets = panel.pivot_table(index="date", columns="ticker", values="next_ret", dropna=False)
    held = pd.Series(dtype=float)       # weights going into today, after drift
    rows = []
    for date, (sig, direction) in plan[["signal", "direction"]].iterrows():
        if date not in by_day:
            continue
        w = target_weights(by_day[date], sig, cfg.quantile, cfg.min_names, direction)
        r_all = rets.loc[date] if date in rets.index else pd.Series(dtype=float)
        r = r_all.reindex(w.index)
        missing = int(r.isna().sum())
        r = r.fillna(0.0)
        gross = float((w * r).sum()) if len(w) else 0.0
        if execution == "next_open":
            turnover = float(w.abs().sum() + (w * (1 + r)).abs().sum())
        else:
            names = w.index.union(held.index)
            turnover = float((w.reindex(names, fill_value=0) - held.reindex(names, fill_value=0)).abs().sum())
        if contributions is not None and len(w):
            contributions.append(pd.DataFrame({"date": date, "ticker": w.index, "weight": w.values,
                                               "ret": r.values, "pnl": (w * r).values}))
        cost = turnover * cfg.cost_bps / 1e4
        rows.append({"date": date, "signal": sig, "direction": direction, "n_names": len(w),
                     "missing": missing, "gross": gross, "turnover": turnover, "cost": cost,
                     "net": gross - cost})
        held = (w * (1 + r) / (1 + gross)) if len(w) else w
    return pd.DataFrame(rows).set_index("date") if rows else pd.DataFrame()


def walk_forward_plan(panel: pd.DataFrame, cfg: BacktestConfig) -> pd.DataFrame:
    dates = np.sort(panel["date"].unique())
    plan = []
    start = cfg.train_days
    while start < len(dates):
        # Purge: the label of the last day before `start` (its next-day return) is only
        # known at start's close, i.e. after we have to decide. So training data must
        # end `cfg.purge_days` before the first trading day.
        train = panel[(panel["date"] >= dates[start - cfg.train_days])
                      & (panel["date"] < dates[start - cfg.purge_days])]
        best, best_ic = None, -np.inf
        for sig in cfg.candidate_signals:
            ic = daily_ic(train, sig, min_names=cfg.min_names)
            if len(ic) < cfg.min_ic_days:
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
    with_start = pd.concat([pd.Series([1.0]), equity.reset_index(drop=True)])
    dd = with_start / with_start.cummax() - 1     # include the starting capital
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
                    n: int = 50, seed: int = 0, execution: str = "moc") -> np.ndarray:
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
        res = run_rule(p, plan, cfg, execution)
        out.append(metrics(res["net"]).get("sharpe", np.nan) if len(res) else np.nan)
    return np.array(out)


def attribution(contribs: list, top: int = 10) -> dict:
    """Where did the P&L come from? By ticker, by side, and from the best days."""
    if not contribs:
        return {}
    c = pd.concat(contribs, ignore_index=True)
    c["side"] = np.where(c["weight"] > 0, "long", "short")
    total = c["pnl"].sum()
    by_ticker = (c.groupby("ticker")["pnl"].agg(["sum", "count"])
                 .rename(columns={"sum": "pnl", "count": "days_held"})
                 .sort_values("pnl", ascending=False))
    by_ticker["share_of_total"] = by_ticker["pnl"] / total if total else np.nan
    by_side = c.groupby("side")["pnl"].sum().to_frame("pnl")
    daily = c.groupby("date")["pnl"].sum().sort_values(ascending=False)
    return {"total": total, "by_ticker": by_ticker.reset_index(), "by_side": by_side.reset_index(),
            "top_days_share": daily.head(top).sum() / total if total else np.nan, "n_days": len(daily)}
