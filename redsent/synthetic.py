"""A fake but realistic dataset, for tests and for running the pipeline offline.

We *plant* a known effect so you can check the pipeline finds it:
  * each ticker has a hidden daily "mood" that drifts (AR(1)),
  * posts are written with bullish or bearish words in proportion to that mood,
  * tomorrow's return gets a small push of `edge` x today's mood,
  * today's return also *causes* today's mood (people cheer when the stock is up).

That last bit is the trap: same-day correlation between sentiment and returns will
be strong even with edge=0, because price moves sentiment, not the other way round.
Only the next-day test tells you whether sentiment is useful for trading.

Run with edge=0 to see what "no signal" looks like after costs.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .config import DEFAULT_SUBREDDITS
from .features import MARKET_TZ

BULL = ["to the moon 🚀", "loading up on calls", "this is undervalued", "bullish af",
        "breakout incoming", "buying more tomorrow", "tendies are coming", "great earnings, long"]
BEAR = ["buying puts", "this is going to crash", "bagholder here, it keeps tanking",
        "way overvalued", "selling everything", "dilution again, bearish", "guh", "dump it"]
NEUTRAL = ["what do you think about", "anyone holding", "thoughts on", "DD on", "earnings date for"]


def make_synthetic(tickers: list[str], start: str = "2024-01-01", days: int = 400,
                   edge: float = 0.003, base_posts: float = 4.0, seed: int = 7,
                   subreddits: list[str] | None = None):
    rng = np.random.default_rng(seed)
    subs = subreddits or DEFAULT_SUBREDDITS
    dates = pd.bdate_range(start, periods=days + 1)
    n, T = len(tickers), len(dates)

    # Hidden mood and attention, one AR(1) process each per ticker.
    mood = np.zeros((T, n))
    attn = np.zeros((T, n))
    eps_m = rng.normal(0, 0.35, (T, n))
    eps_a = rng.normal(0, 0.5, (T, n))
    market = rng.normal(0.0004, 0.01, T)
    idio = rng.normal(0, 0.02, (T, n))
    ret = np.zeros((T, n))
    for t in range(T):
        prev_m = mood[t - 1] if t else 0
        prev_a = attn[t - 1] if t else 0
        # Planted predictive effect: yesterday's mood pushes today's return.
        ret[t] = market[t] + idio[t] + (edge * prev_m if t else 0)
        # Reverse causality: today's return moves today's mood.
        mood[t] = 0.6 * prev_m + eps_m[t] + 12.0 * (ret[t] - market[t])
        attn[t] = 0.7 * prev_a + eps_a[t] + 15.0 * np.abs(ret[t] - market[t])
    mood = np.tanh(mood)

    close = pd.DataFrame(100 * np.cumprod(1 + ret, axis=0), index=dates, columns=tickers)
    # Split each day's move: ~40% happens overnight (in the open), the rest intraday.
    prev = close.shift(1).fillna(100.0)
    open_ = prev * (1 + 0.4 * pd.DataFrame(ret, index=dates, columns=tickers))
    rng2 = np.random.default_rng(seed + 1)     # separate stream: keeps posts identical to older versions
    wiggle = pd.DataFrame(np.abs(rng2.normal(0, 0.008, (T, n))), index=dates, columns=tickers)
    high = np.maximum(open_, close) * (1 + wiggle)
    low = np.minimum(open_, close) * (1 - wiggle)
    # Volume rises with attention, like real meme-stock days.
    volume = pd.DataFrame(1e6 * np.exp(0.5 * attn + rng2.normal(0, 0.3, (T, n))), index=dates, columns=tickers)

    closes_utc = (dates.tz_localize(MARKET_TZ) + pd.Timedelta(hours=16)).tz_convert("UTC")
    rows = []
    pid = 0
    for t in range(1, T):
        lo, hi = closes_utc[t - 1].timestamp(), closes_utc[t].timestamp()
        counts = rng.poisson(base_posts * np.exp(attn[t]).clip(max=30))
        for j, tkr in enumerate(tickers):
            p_bull = 0.5 + 0.4 * mood[t, j]
            for _ in range(counts[j]):
                u = rng.random()
                if u < 0.35:
                    phrase = rng.choice(NEUTRAL)
                elif rng.random() < p_bull:
                    phrase = rng.choice(BULL)
                else:
                    phrase = rng.choice(BEAR)
                tag = f"${tkr}" if rng.random() < 0.7 else tkr
                rows.append({
                    "id": f"s{pid}", "subreddit": rng.choice(subs),
                    "created_utc": int(rng.uniform(lo, hi - 1)),
                    "title": f"{tag} {phrase}", "body": "",
                    "score": int(rng.lognormal(1.5, 1.2)), "kind": "post",
                })
                pid += 1
    return pd.DataFrame(rows), {"open": open_, "high": high, "low": low, "close": close, "volume": volume}
