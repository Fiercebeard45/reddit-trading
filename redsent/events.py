"""Extreme-attention event study.

Instead of asking "does sentiment predict returns on an average day", look only
at the rare days when a stock suddenly gets far more Reddit attention than
usual, and ask what happens next. Effects that are diluted across 250 ordinary
days can show up clearly in 50 unusual ones.

Rules are fixed in advance (not tuned on results):
  * event: mentions_z >= 3 and at least 20 mentions that day
  * de-duplicate: after an event, the same ticker can't have another for 5 days
  * prior move: market-adjusted 5-day return before the event, > +5% "up",
    < -5% "down", otherwise "flat"
  * tone: the day's mean sentiment against the whole panel's terciles
  * outcome: market-adjusted return over 1, 3, 5, 10, 20 days after the event,
    plus tomorrow's absolute return and abnormal volume
  * baseline: the same ticker's average outcome on non-event days with the same
    prior-move bucket. The "abnormal" outcome is event minus baseline.
  * uncertainty: events cluster in time (meme waves), so confidence intervals
    come from a bootstrap that resamples whole calendar months of events. Groups
    with fewer than 10 events or 4 distinct months get no interval.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .market import EVENT_HORIZONS

OUTCOMES = [f"fwd_xret_{h}" for h in EVENT_HORIZONS] + ["next_absret", "next_abnvol"]


def find_events(panel: pd.DataFrame, z: float = 3.0, min_mentions: int = 20, gap: int = 5) -> pd.DataFrame:
    p = panel.sort_values(["ticker", "date"]).copy()
    p["is_event"] = (p["mentions_z"] >= z) & (p["mentions"] >= min_mentions)
    p["day_idx"] = p.groupby("ticker").cumcount()
    keep = []
    for _, g in p[p["is_event"]].groupby("ticker"):
        last = -10**9
        for i, row in g.iterrows():
            if row["day_idx"] - last > gap:
                keep.append(i)
                last = row["day_idx"]
    p["event"] = p.index.isin(keep)
    # Days near an event (either side) are excluded from the baseline.
    near = np.zeros(len(p), dtype=bool)
    for tkr, g in p.groupby("ticker"):
        ev = g.loc[g["is_event"], "day_idx"].values
        if len(ev):
            dist = np.abs(g["day_idx"].values[:, None] - ev[None, :]).min(axis=1)
            near[p.index.get_indexer(g.index)] = dist <= gap
    p["near_event"] = near
    return p


def _bucket_prior(x: pd.Series) -> pd.Series:
    return pd.Series(np.select([x > 0.05, x < -0.05], ["up", "down"], "flat"), index=x.index)


def event_study(panel: pd.DataFrame, n_boot: int = 2000, seed: int = 0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Returns (events table, summary by group and outcome)."""
    p = find_events(panel)
    p["prior"] = _bucket_prior(p["prior_xret_5d"])
    lo, hi = p["sent_mean"].quantile([1 / 3, 2 / 3])
    p["tone"] = np.select([p["sent_mean"] >= hi, p["sent_mean"] <= lo], ["positive", "negative"], "neutral")

    base = (p[~p["near_event"]].groupby(["ticker", "prior"])[OUTCOMES].mean())
    ev = p[p["event"]].copy()
    if ev.empty:
        return ev, pd.DataFrame()
    b = base.reindex(pd.MultiIndex.from_frame(ev[["ticker", "prior"]]))
    for o in OUTCOMES:
        ev[f"abn_{o}"] = ev[o].values - b[o].values

    rng = np.random.default_rng(seed)
    ev["month"] = pd.to_datetime(ev["date"]).dt.to_period("M")
    groups = {"all events": ev}
    for prior in ("up", "flat", "down"):
        for tone in ("positive", "negative"):
            g = ev[(ev["prior"] == prior) & (ev["tone"] == tone)]
            groups[f"prior {prior}, tone {tone}"] = g
    rows = []
    for name, g in groups.items():
        for o in OUTCOMES:
            x = g[["month", f"abn_{o}"]].dropna()
            months = x["month"].unique()
            # Too few events, or all in one or two months: a bootstrap would give
            # falsely tight intervals. Report the mean only.
            if len(x) < 10 or len(months) < 4:
                rows.append({"group": name, "outcome": o, "n": len(x),
                             "mean_abnormal": x[f"abn_{o}"].mean() if len(x) else np.nan})
                continue
            by_m = {m: x.loc[x["month"] == m, f"abn_{o}"].values for m in months}
            boots = []
            for _ in range(n_boot):
                pick = rng.choice(months, size=len(months), replace=True)
                vals = np.concatenate([by_m[m] for m in pick])
                boots.append(vals.mean())
            lo_ci, hi_ci = np.percentile(boots, [2.5, 97.5])
            rows.append({"group": name, "outcome": o, "n": len(x), "mean_abnormal": x[f"abn_{o}"].mean(),
                         "ci_low": lo_ci, "ci_high": hi_ci, "excludes_zero": bool(lo_ci > 0 or hi_ci < 0)})
    cols = ["date", "ticker", "mentions", "mentions_z", "sent_mean", "prior_xret_5d", "prior", "tone"]
    return ev[cols + [f"abn_{o}" for o in OUTCOMES]], pd.DataFrame(rows)
