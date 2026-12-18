"""Turn scored posts into one row per (trading day, ticker).

The single most important detail here is TIMING. A post written at 3pm on Monday
can inform a trade at Monday's 4pm close. A post written at 3:55pm or 5pm Monday
cannot: there's no time left to score it and get an order in. So every post is
assigned to the first *information cutoff* (30 minutes before the close by
default, using the real NYSE calendar with its early closes) that comes after it
was written. Weekend posts roll to Monday.
"""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

MARKET_TZ = "America/New_York"


def _session_times(trading_days: pd.DatetimeIndex, which: str) -> pd.DatetimeIndex:
    """UTC open or close of each session, with NYSE early closes.

    Uses the `exchange_calendars` package when installed; otherwise assumes
    9:30am / 4pm ET.
    """
    days = pd.DatetimeIndex(trading_days).normalize()
    hours = pd.Timedelta(hours=16) if which == "close" else pd.Timedelta(hours=9, minutes=30)
    default = (days.tz_localize(MARKET_TZ) + hours).tz_convert("UTC")
    try:
        import exchange_calendars as xc
    except ImportError:
        return default
    sched = xc.get_calendar("XNYS").schedule[which]
    vals = [sched[d] if d in sched.index else dflt for d, dflt in zip(days, default)]
    return pd.DatetimeIndex(vals).tz_convert("UTC")


def session_closes(trading_days: pd.DatetimeIndex) -> pd.DatetimeIndex:
    return _session_times(trading_days, "close")


def info_cutoffs(trading_days: pd.DatetimeIndex, cutoff_minutes: int = 30,
                 execution: str = "moc") -> pd.DatetimeIndex:
    """The last moment information can count for the decision labelled with each day.

    * moc:       we trade at day t's close, so the cutoff is `cutoff_minutes`
                 before that close.
    * next_open: the row for day t trades day t+1 from open to close, so the
                 cutoff is `cutoff_minutes` before day t+1's OPEN. Overnight and
                 pre-market posts count; that's the point of this execution style.
    """
    days = pd.DatetimeIndex(trading_days).normalize()
    lag = pd.Timedelta(minutes=cutoff_minutes)
    if execution == "moc":
        return session_closes(days) - lag
    if execution == "next_open":
        nxt = days[1:].append(pd.DatetimeIndex([days[-1] + pd.offsets.BDay(1)]))
        return _session_times(nxt, "open") - lag
    raise ValueError(execution)


def assign_trading_day(created_utc: pd.Series, trading_days: pd.DatetimeIndex,
                       cutoff_minutes: int = 30, execution: str = "moc") -> pd.Series:
    """Map each timestamp to the first trading day whose *information cutoff* is after it.

    For "moc" the cutoff is `cutoff_minutes` before that day's close. Real orders
    to trade at the close (market-on-close) must be in by about 3:50pm, and the
    pipeline needs time to fetch, score and decide, so a post at 3:59pm can't
    count for today. For "next_open" see `info_cutoffs`.
    """
    cutoffs = info_cutoffs(trading_days, cutoff_minutes, execution)
    t = pd.to_datetime(created_utc, unit="s", utc=True)
    idx = cutoffs.searchsorted(t, side="right")   # first cutoff strictly after the post
    out = pd.Series(pd.NaT, index=created_utc.index, dtype="datetime64[ns]")
    ok = idx < len(cutoffs)
    out[ok] = pd.DatetimeIndex(trading_days).normalize()[idx[ok]].values
    return out


SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")


def explode_mentions(posts: pd.DataFrame, tagger) -> pd.DataFrame:
    """One row per (post, ticker mentioned), with the text that is *about* that ticker.

    "NVDA is overvalued, selling. Buying AMD instead." should be bearish for NVDA and
    bullish for AMD, so each ticker is scored only on the sentences that mention it.
    The title counts as a sentence. If a ticker's sentences can't be found (e.g. it
    was only matched across a line break), the whole post is used.
    """
    text = (posts["title"].fillna("") + " \n " + posts["body"].fillna("")).str.slice(0, 5000)
    posts = posts.assign(text=text, tickers=[sorted(tagger.tag(x)) for x in text])
    posts = posts[posts["tickers"].str.len() > 0]
    out = posts.explode("tickers").rename(columns={"tickers": "ticker"}).reset_index(drop=True)

    def about(full: str, ticker: str) -> str:
        sents = [x for x in SENTENCE_SPLIT.split(full) if ticker in tagger.tag(x)]
        return " ".join(sents) if sents else full

    out["text"] = [about(t, k) for t, k in zip(out["text"], out["ticker"])]
    return out


def daily_features(mentions: pd.DataFrame, trading_days: pd.DatetimeIndex,
                   tickers: list[str], z_window: int = 20) -> pd.DataFrame:
    """Aggregate scored mentions to a full (date x ticker) grid of signals.

    Expects columns: date, ticker, sentiment, score.
    Every rolling statistic is shifted by one day so it only uses the past.
    """
    m = mentions.dropna(subset=["date"]).copy()
    # Weight posts by upvotes, but gently (log) so one viral post doesn't dominate.
    # CAUTION: archived scores were captured after the fact, so they include upvotes
    # nobody could see at decision time. sent_weighted is kept for reference only
    # and is NOT a candidate trading signal.
    m["w"] = 1.0 + np.log1p(m["score"].clip(lower=0))
    m["ws"] = m["w"] * m["sentiment"]
    g = m.groupby(["date", "ticker"])
    agg = pd.DataFrame({
        "mentions": g.size(),
        "sent_mean": g["sentiment"].mean(),
        "sent_weighted": g["ws"].sum() / g["w"].sum(),
        "bull_share": g["sentiment"].apply(lambda s: (s > 0.05).mean()),
        # Disagreement: how spread out opinions are. Needs at least 3 mentions.
        "sent_std": g["sentiment"].std().where(g.size() >= 3),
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
