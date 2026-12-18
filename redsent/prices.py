"""Daily prices and returns.

The key output is `next_ret`: the return from today's close to the next trading
day's close. A signal measured *by* today's close can only ever be traded at
today's close at the earliest, so the return it can earn is next_ret.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def fetch_prices(tickers: list[str], start: str, end: str, cache_dir: Path) -> pd.DataFrame:
    """Adjusted close prices from Yahoo Finance via yfinance. Wide table: date x ticker."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    f = cache_dir / f"prices_{start}_{end}_{len(tickers)}.csv"
    if f.exists():
        return pd.read_csv(f, index_col=0, parse_dates=True)

    import yfinance as yf  # imported lazily so tests run without it

    # Pull a little extra at the end so the last signal day still has a next-day return.
    end_pad = (pd.Timestamp(end) + pd.Timedelta(days=7)).strftime("%Y-%m-%d")
    data = yf.download(tickers, start=start, end=end_pad, auto_adjust=True, progress=False)
    close = data["Close"] if isinstance(data.columns, pd.MultiIndex) else data[["Close"]]
    close = close.dropna(how="all")
    close.index = pd.to_datetime(close.index).tz_localize(None)
    close.to_csv(f)
    return close


def to_returns(close: pd.DataFrame) -> pd.DataFrame:
    """Long table with date, ticker, ret (close-to-close today) and next_ret (tomorrow)."""
    ret = close.pct_change(fill_method=None)
    long = ret.stack().rename("ret").reset_index()
    long.columns = ["date", "ticker", "ret"]
    nxt = ret.shift(-1).stack().rename("next_ret").reset_index()
    nxt.columns = ["date", "ticker", "next_ret"]
    out = long.merge(nxt, on=["date", "ticker"], how="outer")
    return out.sort_values(["date", "ticker"]).reset_index(drop=True)
