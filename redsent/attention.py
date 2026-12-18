"""Plain-attention signals that don't come from Reddit.

If Reddit sentiment only "works" because busy stocks get talked about, then any
attention measure should work just as well. These two are free:

* Wikipedia page views per company article (Wikimedia REST API, daily, UTC days).
* Google Trends search interest per company (via pytrends; unofficial and
  rate-limited, so results are cached and requests are spaced out).

Both are reported per calendar day in UTC. A UTC day ends at 7-8pm New York
time, after the 4pm close, so with "moc" execution a day's value is assigned to
the NEXT trading day. With "next_open" it is in time for the next morning's open.
Otherwise we'd use evening attention to "predict" a close that already happened.
"""

from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from .features import assign_trading_day

WIKI_ARTICLES = {
    "AAPL": "Apple_Inc.", "MSFT": "Microsoft", "NVDA": "Nvidia", "AMD": "AMD",
    "TSLA": "Tesla,_Inc.", "AMZN": "Amazon_(company)", "GOOGL": "Google", "META": "Meta_Platforms",
    "NFLX": "Netflix", "INTC": "Intel", "PLTR": "Palantir_Technologies", "GME": "GameStop",
    "AMC": "AMC_Theatres", "SOFI": "SoFi", "BABA": "Alibaba_Group", "DIS": "The_Walt_Disney_Company",
    "BA": "Boeing", "F": "Ford_Motor_Company", "NIO": "Nio_Inc.", "COIN": "Coinbase",
    "SPY": "SPDR_S&P_500_Trust_ETF", "QQQ": "Invesco_QQQ", "UBER": "Uber", "PYPL": "PayPal",
    "SNAP": "Snap_Inc.", "RIVN": "Rivian", "LCID": "Lucid_Motors", "SMCI": "Supermicro",
    "ARM": "Arm_Holdings", "MU": "Micron_Technology",
}

TRENDS_TERMS = {
    "AAPL": "Apple stock", "MSFT": "Microsoft stock", "NVDA": "Nvidia stock", "AMD": "AMD stock",
    "TSLA": "Tesla stock", "AMZN": "Amazon stock", "GOOGL": "Google stock", "META": "Meta stock",
    "NFLX": "Netflix stock", "INTC": "Intel stock", "PLTR": "Palantir stock", "GME": "GameStop stock",
    "AMC": "AMC stock", "SOFI": "SoFi stock", "BABA": "Alibaba stock", "DIS": "Disney stock",
    "BA": "Boeing stock", "F": "Ford stock", "NIO": "Nio stock", "COIN": "Coinbase stock",
    "SPY": "SPY", "QQQ": "QQQ", "UBER": "Uber stock", "PYPL": "PayPal stock",
    "SNAP": "Snap stock", "RIVN": "Rivian stock", "LCID": "Lucid stock", "SMCI": "Supermicro stock",
    "ARM": "Arm stock", "MU": "Micron stock",
}

WIKI_API = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user"
# Wikimedia asks API clients to identify themselves with a descriptive User-Agent.
UA = {"User-Agent": "reddit-trading-research/0.1 (https://github.com/Fiercebeard45/reddit-trading)"}


def fetch_wikipedia(tickers: list[str], start: str, end: str, cache_dir: Path) -> pd.DataFrame:
    """Long table: day (UTC date), ticker, wiki_views."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    f = cache_dir / f"wiki_{start}_{end}.csv"
    if f.exists():
        return pd.read_csv(f, parse_dates=["day"])
    rows = []
    s, e = pd.Timestamp(start).strftime("%Y%m%d"), pd.Timestamp(end).strftime("%Y%m%d")
    for t in tickers:
        art = WIKI_ARTICLES.get(t)
        if not art:
            continue
        url = f"{WIKI_API}/{requests.utils.quote(art, safe=",()")}/daily/{s}/{e}"
        for attempt in range(6):
            r = requests.get(url, headers=UA, timeout=60)
            # Note: Wikimedia answers 429 (not 404) to some odd URL encodings, e.g. a
            # comma written as %2C, which is why the comma is left unescaped above.
            if r.status_code != 429:
                break
            print(f"  wikipedia: rate-limited on {t}, retrying", flush=True)
            time.sleep(5 * 2 ** attempt)       # rate-limited: back off and retry
        if r.status_code == 404:
            print(f"  wikipedia: no article data for {t} ({art})")
            continue
        r.raise_for_status()
        for it in r.json()["items"]:
            rows.append({"day": pd.to_datetime(it["timestamp"][:8]), "ticker": t, "wiki_views": it["views"]})
        print(f"  wikipedia: {t} ok", flush=True)
        time.sleep(1.0)
    df = pd.DataFrame(rows)
    df.to_csv(f, index=False)
    return df


def fetch_trends(tickers: list[str], start: str, end: str, cache_dir: Path,
                 window_days: int = 180, pause: float = 8.0) -> pd.DataFrame:
    """Long table: day, ticker, trends (0-100 search interest, per-ticker scale).

    Google only gives daily resolution for windows under ~270 days, and scales each
    window to its own 0-100. We fetch overlapping windows and rescale each one to
    match the previous on the overlap, then stitch.
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    from pytrends.request import TrendReq

    # retries=0: pytrends' own retry code is broken on urllib3 2.x, so we retry ourselves.
    py = TrendReq(hl="en-US", tz=0, retries=0, backoff_factor=0)

    def get(term, timeframe):
        for attempt in range(5):
            try:
                py.build_payload([term], timeframe=timeframe, geo="US")
                return py.interest_over_time()
            except Exception as e:  # mostly HTTP 429: Google is rate-limiting us
                wait = pause * 2 ** (attempt + 1)
                print(f"  trends: {type(e).__name__} on {term!r}, waiting {wait:.0f}s", flush=True)
                time.sleep(wait)
        raise RuntimeError(f"Google Trends kept refusing {term!r}")

    frames = []
    for t in tickers:
        term = TRENDS_TERMS.get(t)
        if not term:
            continue
        f = cache_dir / f"trends_{t}_{start}_{end}.csv"
        if f.exists():
            frames.append(pd.read_csv(f, parse_dates=["day"]))
            continue
        series = None
        w_start = pd.Timestamp(start)
        while w_start < pd.Timestamp(end):
            w_end = min(w_start + pd.Timedelta(days=window_days), pd.Timestamp(end))
            got = get(term, f"{w_start:%Y-%m-%d} {w_end:%Y-%m-%d}")
            time.sleep(pause)
            if got.empty:
                break
            s = got[term].astype(float)
            if series is not None:
                overlap = series.index.intersection(s.index)
                a, b = series.loc[overlap].mean(), s.loc[overlap].mean()
                if b > 0:
                    s = s * (a / b)
                s = s[~s.index.isin(series.index)]
                series = pd.concat([series, s])
            else:
                series = s
            if w_end >= pd.Timestamp(end):
                break
            w_start = w_end - pd.Timedelta(days=30)     # 30-day overlap for rescaling
        if series is None:
            continue
        df = pd.DataFrame({"day": series.index, "ticker": t, "trends": series.values})
        df.to_csv(f, index=False)
        print(f"  trends: {t} {len(df)} days", flush=True)
        frames.append(df)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=["day", "ticker", "trends"])


def attention_features(raw: pd.DataFrame, value: str, trading_days: pd.DatetimeIndex,
                       name: str, z_window: int = 20, execution: str = "moc",
                       cutoff_minutes: int = 30) -> pd.DataFrame:
    """Map UTC days to the next trading day and compute an abnormal-attention z-score.

    Several calendar days can land on one trading day (a weekend rolls into
    Monday), so we average them.
    """
    if raw.empty:
        return pd.DataFrame(columns=["date", "ticker", f"{name}_z"])
    r = raw.copy()
    # Last second of each UTC day, as epoch seconds (unit-agnostic: pandas may store us or ns).
    end = pd.to_datetime(r["day"]) + pd.Timedelta(days=1)
    end_of_day_utc = (end - pd.Timestamp("1970-01-01")) // pd.Timedelta(seconds=1) - 1
    r["date"] = assign_trading_day(end_of_day_utc, trading_days, cutoff_minutes, execution)
    r = r.dropna(subset=["date"]).groupby(["date", "ticker"], as_index=False)[value].mean()
    r = r.sort_values(["ticker", "date"])
    logv = np.log1p(r[value].clip(lower=0))
    g = logv.groupby(r["ticker"])
    mu = g.transform(lambda s: s.rolling(z_window, min_periods=5).mean().shift(1))
    sd = g.transform(lambda s: s.rolling(z_window, min_periods=5).std().shift(1))
    r[f"{name}_z"] = (logv - mu) / sd.replace(0, np.nan)
    return r[["date", "ticker", f"{name}_z"]]
