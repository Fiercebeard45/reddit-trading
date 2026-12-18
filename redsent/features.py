"""Turn scored posts into one row per (trading day, ticker).

The single most important detail here is TIMING. A post written at 3pm on Monday
can inform a trade at Monday's 4pm close. A post written at 5pm Monday cannot:
the market is already closed. So every post is assigned to the first market
close that comes *after* it was written. Weekend posts roll to Monday's close.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

MARKET_TZ = "America/New_York"


def assign_trading_day(created_utc: pd.Series, trading_days: pd.DatetimeIndex) -> pd.Series:
    """Map each post time to the first trading day whose 4pm ET close is after the post."""
    closes = (
        pd.DatetimeIndex(trading_days).normalize().tz_localize(MARKET_TZ)
        + pd.Timedelta(hours=16)
    ).tz_convert("UTC")
    t = pd.to_datetime(created_utc, unit="s", utc=True)
    idx = closes.searchsorted(t, side="right")   # first close strictly after the post
    out = pd.Series(pd.NaT, index=created_utc.index, dtype="datetime64[ns]")
    ok = idx < len(closes)
    out[ok] = pd.DatetimeIndex(trading_days).normalize()[idx[ok]].values
    return out


def explode_mentions(posts: pd.DataFrame, tagger) -> pd.DataFrame:
    """One row per (post, ticker mentioned)."""
    text = (posts["title"].fillna("") + " \n " + posts["body"].fillna("")).str.slice(0, 5000)
    posts = posts.assign(text=text, tickers=[sorted(tagger.tag(x)) for x in text])
    posts = posts[posts["tickers"].str.len() > 0]
    return posts.explode("tickers").rename(columns={"tickers": "ticker"}).reset_index(drop=True)


def daily_features(mentions: pd.DataFrame, trading_days: pd.DatetimeIndex,
                   tickers: list[str], z_window: int = 20) -> pd.DataFrame:
    """Aggregate scored mentions to a full (date x ticker) grid of signals.

    Expects columns: date, ticker, sentiment, score.
    Every rolling statistic is shifted by one day so it only uses the past.
    """
    m = mentions.dropna(subset=["date"]).copy()
    # Weight posts by upvotes, but gently (log) so one viral post doesn't dominate.
    m["w"] = 1.0 + np.log1p(m["score"].clip(lower=0))
    m["ws"] = m["w"] * m["sentiment"]
    g = m.groupby(["date", "ticker"])
    agg = pd.DataFrame({
        "mentions": g.size(),
        "sent_mean": g["sentiment"].mean(),
        "sent_weighted": g["ws"].sum() / g["w"].sum(),
        "bull_share": g["sentiment"].apply(lambda s: (s > 0.05).mean()),
    })

    grid = pd.MultiIndex.from_product(
        [pd.DatetimeIndex(trading_days).normalize(), tickers], names=["date", "ticker"]
    )
    df = agg.reindex(grid).reset_index()
    df["mentions"] = df["mentions"].fillna(0)
    df = df.sort_values(["ticker", "date"]).reset_index(drop=True)

    by = df.groupby("ticker", group_keys=False)
    logm = np.log1p(df["mentions"])
    mu = by["mentions"].transform(lambda s: np.log1p(s).rolling(z_window, min_periods=5).mean().shift(1))
    sd = by["mentions"].transform(lambda s: np.log1p(s).rolling(z_window, min_periods=5).std().shift(1))
    # Abnormal attention: how unusual is today's chatter for *this* ticker?
    df["mentions_z"] = (logm - mu) / sd.replace(0, np.nan)
    # Change in mood versus the ticker's own recent average.
    past_sent = by["sent_mean"].transform(lambda s: s.rolling(5, min_periods=2).mean().shift(1))
    df["sent_change"] = df["sent_mean"] - past_sent
    # Loud *and* positive (or loud and negative).
    df["attention_x_sent"] = df["mentions_z"].clip(lower=0) * df["sent_mean"].fillna(0)
    return df.sort_values(["date", "ticker"]).reset_index(drop=True)
