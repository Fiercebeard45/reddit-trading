"""Daily prices and returns.

A signal measured by today's information cutoff can earn, depending on how we trade:

  * "moc"       - order in before today's close, hold to tomorrow's close:
                  next_ret = close[t+1] / close[t] - 1
  * "next_open" - more conservative: buy at tomorrow's open, sell at tomorrow's close:
                  next_ret = close[t+1] / open[t+1] - 1
                  (gives up the overnight move, needs no rush before the close)
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd


FIELDS = {"open": "Open", "high": "High", "low": "Low", "close": "Close", "volume": "Volume"}


def fetch_prices(tickers: list[str], start: str, end: str, cache_dir: Path) -> dict[str, pd.DataFrame]:
    """Adjusted daily OHLC and volume from Yahoo Finance via yfinance.

    Returns {"open", "high", "low", "close", "volume"} -> date x ticker tables.
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(",".join(sorted(tickers)).encode()).hexdigest()[:10]   # identity, not just count
    files = {k: cache_dir / f"{k}_{start}_{end}_{key}.csv" for k in FIELDS}
    if all(f.exists() for f in files.values()):
        return {k: pd.read_csv(f, index_col=0, parse_dates=True) for k, f in files.items()}

    import yfinance as yf  # imported lazily so tests run without it

    # Pull extra at both ends: 30 days before for rolling market features, a week
    # after so the last signal day still has a next-day return.
    start_pad = (pd.Timestamp(start) - pd.Timedelta(days=45)).strftime("%Y-%m-%d")
    end_pad = (pd.Timestamp(end) + pd.Timedelta(days=45)).strftime("%Y-%m-%d")
    data = yf.download(tickers, start=start_pad, end=end_pad, auto_adjust=True, progress=False)
    out = {}
    for k, col in FIELDS.items():
        df = data[col] if isinstance(data.columns, pd.MultiIndex) else data[[col]].rename(columns={col: tickers[0]})
        df = df.dropna(how="all")
        df.index = pd.to_datetime(df.index).tz_localize(None)
        df.to_csv(files[k])
        out[k] = df
    return out


def to_returns(close: pd.DataFrame, open_: pd.DataFrame | None = None, execution: str = "moc") -> pd.DataFrame:
    """Long table with date, ticker, ret (today, close to close) and next_ret (what a
    position decided today earns, under the chosen execution)."""
    ret = close.pct_change(fill_method=None)
    if execution == "moc":
        nxt = ret.shift(-1)
    elif execution == "next_open":
        if open_ is None:
            raise ValueError("next_open execution needs open prices")
        nxt = (close / open_.reindex_like(close) - 1).shift(-1)
    else:
        raise ValueError(execution)
    a = ret.stack().rename("ret")
    b = nxt.stack().rename("next_ret")
    out = pd.concat([a, b], axis=1).reset_index()
    out.columns = ["date", "ticker", "ret", "next_ret"]
    return out.sort_values(["date", "ticker"]).reset_index(drop=True)
