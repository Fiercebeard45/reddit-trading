"""Does the signal predict tomorrow's return? Statistical tests.

Three views, from most to least granular:

1. Per-ticker correlations: for each (ticker, signal), Spearman correlation of
   signal(t) with return(t+1). With 30 tickers x 5 signals that's 150 tests, so
   ~7 will look "significant" at p<0.05 by pure luck. We correct with
   Benjamini-Hochberg (controls the false discovery rate) and Bonferroni (stricter).

2. Cross-sectional information coefficient (IC): each day, rank tickers by the
   signal and by next-day return and correlate the two ranks. A trading strategy
   that buys high-signal names and sells low-signal names earns money only if
   this daily IC is positive on average. One test per signal, pooled over tickers.

3. Granger causality: does yesterday's signal help predict today's return beyond
   what yesterday's return already tells us?

All tests are run on the in-sample period only. The hold-out period is used once,
at the end, to see whether what we found survives.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from scipy import stats


def benjamini_hochberg(p: np.ndarray) -> np.ndarray:
    """Adjusted p-values (q-values) for the Benjamini-Hochberg procedure."""
    p = np.asarray(p, dtype=float)
    n = np.sum(~np.isnan(p))
    out = np.full_like(p, np.nan)
    if n == 0:
        return out
    ok = ~np.isnan(p)
    order = np.argsort(p[ok])
    ranked = p[ok][order] * n / np.arange(1, n + 1)
    q = np.minimum.accumulate(ranked[::-1])[::-1].clip(max=1.0)
    tmp = np.empty(n)
    tmp[order] = q
    out[ok] = tmp
    return out


def per_ticker_tests(panel: pd.DataFrame, signals: list[str], min_obs: int = 30) -> pd.DataFrame:
    rows = []
    for (tkr, sub) in panel.groupby("ticker"):
        for sig in signals:
            d = sub[[sig, "next_ret"]].dropna()
            if len(d) < min_obs or d[sig].nunique() < 3:
                continue
            rho, p = stats.spearmanr(d[sig], d["next_ret"])
            rows.append({"ticker": tkr, "signal": sig, "n": len(d), "rho": rho, "p": p})
    res = pd.DataFrame(rows)
    if res.empty:
        return res
    res["q_bh"] = benjamini_hochberg(res["p"].values)
    res["p_bonferroni"] = (res["p"] * len(res)).clip(upper=1.0)
    return res.sort_values("p").reset_index(drop=True)


def daily_ic(panel: pd.DataFrame, signal: str, target: str = "next_ret", min_names: int = 5) -> pd.Series:
    def one_day(d):
        d = d[[signal, target]].dropna()
        if len(d) < min_names or d[signal].nunique() < 2:
            return np.nan
        return stats.spearmanr(d[signal], d[target])[0]
    return panel.groupby("date").apply(one_day, include_groups=False).dropna()


def ic_summary(panel: pd.DataFrame, signals: list[str], target: str = "next_ret") -> pd.DataFrame:
    rows = []
    for sig in signals:
        ic = daily_ic(panel, sig, target)
        n = len(ic)
        if n < 5:
            continue
        mean, sd = ic.mean(), ic.std(ddof=1)
        t = mean / (sd / np.sqrt(n)) if sd > 0 else np.nan
        p = 2 * stats.t.sf(abs(t), df=n - 1) if np.isfinite(t) else np.nan
        rows.append({"signal": sig, "target": target, "days": n, "mean_ic": mean,
                     "ic_std": sd, "t_stat": t, "p": p, "pct_days_positive": (ic > 0).mean()})
    res = pd.DataFrame(rows)
    if not res.empty:
        res["q_bh"] = benjamini_hochberg(res["p"].values)
    return res


def granger_tests(panel: pd.DataFrame, signal: str, maxlag: int = 2, min_obs: int = 40) -> pd.DataFrame:
    """Per-ticker Granger test: does `signal` help forecast `ret`? (F-test, lag 1..maxlag)."""
    from statsmodels.tsa.stattools import grangercausalitytests

    rows = []
    for tkr, sub in panel.groupby("ticker"):
        # A day with no posts has no sentiment; treat it as neutral (0) so the
        # time series has no gaps, since Granger needs evenly spaced lags.
        d = sub.sort_values("date")[["ret", signal]].copy()
        d[signal] = d[signal].fillna(0.0)
        d = d.dropna()
        if len(d) < min_obs or d[signal].std() == 0:
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                r = grangercausalitytests(d[["ret", signal]].values, maxlag=maxlag)
            except Exception:
                continue
        p = min(r[lag][0]["ssr_ftest"][1] for lag in r)
        rows.append({"ticker": tkr, "signal": signal, "n": len(d), "min_p": min(p * maxlag, 1.0)})
    res = pd.DataFrame(rows)
    if not res.empty:
        res["q_bh"] = benjamini_hochberg(res["min_p"].values)
    return res.sort_values("min_p").reset_index(drop=True) if not res.empty else res


def fama_macbeth(panel: pd.DataFrame, signals: list[str], target: str = "next_ret",
                 min_names: int = 8) -> pd.DataFrame:
    """Does each signal predict returns *holding the others fixed*?

    Each day, regress the cross-sectional rank of tomorrow's return on the ranks
    of all signals together (ranks scaled to -0.5..0.5, missing values set to the
    middle). That gives one coefficient per signal per day. Average each over days
    and t-test it. If Reddit sentiment keeps a significant coefficient next to the
    attention measures, it carries information beyond "people are looking at this".
    """
    rows = []
    for date, d in panel.groupby("date"):
        d = d.dropna(subset=[target])
        if len(d) < min_names:
            continue
        X = d[signals].rank(pct=True).sub(0.5).fillna(0.0)
        if (X.std() == 0).any():
            continue
        y = d[target].rank(pct=True).sub(0.5)
        Xc = np.column_stack([np.ones(len(X)), X.values])
        beta, *_ = np.linalg.lstsq(Xc, y.values, rcond=None)
        rows.append(dict(zip(["const", *signals], beta), date=date))
    b = pd.DataFrame(rows).set_index("date") if rows else pd.DataFrame()
    out = []
    for s in signals:
        if s not in b:
            continue
        x = b[s].dropna()
        n = len(x)
        t = x.mean() / (x.std(ddof=1) / np.sqrt(n)) if n > 2 and x.std() > 0 else np.nan
        out.append({"signal": s, "days": n, "mean_coef": x.mean(), "t_stat": t,
                    "p": 2 * stats.t.sf(abs(t), df=n - 1) if np.isfinite(t) else np.nan})
    return pd.DataFrame(out)
