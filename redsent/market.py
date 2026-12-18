"""Market features (what's already known from prices and volume) and the
non-directional targets: how big tomorrow's move is, and how much trading there is.

Reddit is only interesting if it adds something to these. A stock that just
jumped 15% on huge volume will be talked about AND will probably stay volatile,
so without these controls Reddit attention would look predictive of volatility
for free.

Every feature for day t uses data up to day t's close. Every target is about
day t+1 or later.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

MARKET_FEATURES = ["ret_1d", "ret_5d", "ret_20d", "vol_20d", "abn_volume", "range_1d"]
VOL_TARGETS = ["next_absret", "next_range", "next_abnvol"]
EVENT_HORIZONS = [1, 3, 5, 10, 20]


def _long(df: pd.DataFrame, name: str) -> pd.Series:
    s = df.stack(future_stack=True)
    s.index.names = ["date", "ticker"]
    return s.rename(name)


def market_panel(prices: dict, benchmark: str = "SPY") -> pd.DataFrame:
    close, high, low, open_, volume = (prices[k] for k in ("close", "high", "low", "open", "volume"))
    ret = close.pct_change(fill_method=None)
    logv = np.log1p(volume.where(volume > 0))
    vol_mu = logv.rolling(20, min_periods=10).mean().shift(1)

    feats = {
        "ret_1d": ret,
        "ret_5d": close.pct_change(5, fill_method=None),
        "ret_20d": close.pct_change(20, fill_method=None),
        "vol_20d": ret.rolling(20, min_periods=10).std(),
        "abn_volume": logv - vol_mu,                      # today's volume vs the past 20 days
        "range_1d": (high - low) / open_,
        # Targets: tomorrow's size of move, intraday range, and abnormal volume.
        "next_absret": ret.abs().shift(-1),
        "next_range": ((high - low) / open_).shift(-1),
        "next_abnvol": (logv - vol_mu).shift(-1),
    }
    for h in EVENT_HORIZONS:
        fwd = close.shift(-h) / close - 1
        bfwd = (close[benchmark].shift(-h) / close[benchmark] - 1) if benchmark in close.columns else fwd.mean(axis=1)
        feats[f"fwd_xret_{h}"] = fwd.sub(bfwd, axis=0)      # market-adjusted, close t -> close t+h
    prior5 = close.pct_change(5, fill_method=None)
    bprior5 = prior5[benchmark] if benchmark in prior5.columns else prior5.mean(axis=1)
    feats["prior_xret_5d"] = prior5.sub(bprior5, axis=0)

    out = pd.concat([_long(v, k) for k, v in feats.items()], axis=1).reset_index()
    out["date"] = pd.to_datetime(out["date"]).dt.normalize()
    return out
