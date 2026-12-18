"""Does Reddit add anything to what market data already tells you?

The "model ladder": the same walk-forward ridge regression, fed different sets of
features. Each model is compared against the market-only baseline (M1) on the
same days. If adding Reddit doesn't beat M1 out of sample, Reddit isn't useful
for that target, however good its own correlation looks.

    M0  random                       negative control
    M1  market only                  returns, volatility, volume, range
    M2  M1 + Reddit attention        mentions, abnormal mentions
    M3  M1 + Reddit sentiment        mean, change, disagreement
    M4  M1 + all Reddit              attention, sentiment, attention x sentiment
    M5  M4 + Wikipedia and Trends    every attention measure

Everything is cross-sectional: each day, features and the target are converted
to ranks among that day's tickers (scaled -0.5..0.5, missing = middle). The
model learns "which stocks will move more / do better than the others
tomorrow", which is what a long/short or risk-allocation decision needs, and
ranks are robust to the fat tails in returns and volume.

Scoring: the daily rank correlation (IC) between predictions and the target,
averaged over test days, with Newey-West standard errors because consecutive
days' ICs are correlated.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from .market import MARKET_FEATURES

REDDIT_ATTENTION = ["mentions_log", "mentions_z"]
REDDIT_SENTIMENT = ["sent_mean", "sent_change", "sent_std"]
REDDIT_ALL = REDDIT_ATTENTION + REDDIT_SENTIMENT + ["attention_x_sent"]


def ladder(extra_attention: list[str]) -> dict[str, list[str]]:
    return {
        "M0 random": [],
        "M1 market": MARKET_FEATURES,
        "M2 +attention": MARKET_FEATURES + REDDIT_ATTENTION,
        "M3 +sentiment": MARKET_FEATURES + REDDIT_SENTIMENT,
        "M4 +all Reddit": MARKET_FEATURES + REDDIT_ALL,
        **({"M5 +Wiki/Trends": MARKET_FEATURES + REDDIT_ALL + extra_attention} if extra_attention else {}),
    }


def _rank_by_day(panel: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    return panel.groupby("date")[cols].rank(pct=True).sub(0.5).fillna(0.0)


def newey_west_t(x: pd.Series, lags: int = 5) -> tuple[float, float]:
    """t-stat and p-value for mean(x) != 0, robust to autocorrelation up to `lags`."""
    x = pd.Series(x).dropna().values
    n = len(x)
    if n < 10:
        return np.nan, np.nan
    e = x - x.mean()
    var = e @ e / n
    for k in range(1, min(lags, n - 1) + 1):
        w = 1 - k / (lags + 1)
        var += 2 * w * (e[k:] @ e[:-k]) / n
    se = np.sqrt(max(var, 1e-18) / n)
    t = x.mean() / se
    return t, 2 * stats.t.sf(abs(t), df=n - 1)


def walk_forward_predict(panel: pd.DataFrame, features: list[str], target: str,
                         train_days: int = 60, test_days: int = 20, purge_days: int = 1,
                         alpha: float = 10.0, seed: int = 0) -> pd.Series:
    """Out-of-sample predictions, refit every `test_days` on the trailing window.

    The purge also covers multi-day targets: a label is only usable once it's been
    realised, so for a horizon of h days, pass purge_days=h.
    """
    dates = np.sort(panel["date"].unique())
    p = panel[["date", "ticker"]].copy()
    X = _rank_by_day(panel, features).values if features else np.zeros((len(panel), 0))
    y = panel.groupby("date")[target].rank(pct=True).sub(0.5).values
    rng = np.random.default_rng(seed)
    preds = np.full(len(panel), np.nan)
    d = panel["date"].values
    for start in range(train_days, len(dates), test_days):
        tr = (d >= dates[start - train_days]) & (d < dates[start - purge_days]) & ~np.isnan(y)
        te = d >= dates[start]
        if start + test_days < len(dates):
            te &= d < dates[start + test_days]
        if not features:
            preds[te] = rng.normal(size=te.sum())
            continue
        Xt, yt = X[tr], y[tr]
        if len(yt) < 50:
            continue
        # Ridge, closed form. Ranked features are all on the same scale.
        A = Xt.T @ Xt + alpha * np.eye(Xt.shape[1])
        beta = np.linalg.solve(A, Xt.T @ yt)
        preds[te] = X[te] @ beta
    return pd.Series(preds, index=panel.index)


def daily_ic_of(panel: pd.DataFrame, pred: pd.Series, target: str, min_names: int = 8) -> pd.Series:
    df = panel[["date", target]].assign(pred=pred).dropna()

    def one(g):
        if len(g) < min_names or g["pred"].nunique() < 2:
            return np.nan
        return stats.spearmanr(g["pred"], g[target])[0]

    return df.groupby("date").apply(one, include_groups=False).dropna()


def run_ladder(panel: pd.DataFrame, targets: list[str], extra_attention: list[str],
               train_days: int = 60, test_days: int = 20) -> pd.DataFrame:
    rows = []
    for target in targets:
        ics = {}
        for name, feats in ladder(extra_attention).items():
            pred = walk_forward_predict(panel, feats, target, train_days, test_days)
            ics[name] = daily_ic_of(panel, pred, target)
        base = ics["M1 market"]
        for name, ic in ics.items():
            t, p = newey_west_t(ic)
            row = {"target": target, "model": name, "days": len(ic), "mean_ic": ic.mean(), "t_nw": t, "p": p}
            if name not in ("M0 random", "M1 market"):
                diff = (ic - base).dropna()
                dt, dp = newey_west_t(diff)
                row.update({"ic_vs_M1": diff.mean(), "t_vs_M1": dt, "p_vs_M1": dp})
            rows.append(row)
    return pd.DataFrame(rows)
