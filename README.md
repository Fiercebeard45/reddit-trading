# reddit-trading

Does what people say about a stock on Reddit tell you anything about where its
price goes **tomorrow**? This repo is a small, honest pipeline to find out:

```
Reddit posts ──> which tickers? ──> how bullish? ──> daily signal per ticker
                                                           │
Yahoo prices ──> next-day returns ─────────────────────────┤
                                                           ▼
                        statistical tests (corrected for multiple comparisons)
                                                           ▼
                        walk-forward long/short backtest, after trading costs
                                                           ▼
                                                    results/<name>/report.md
```

If you're here to learn how to go from "I found a correlation" to "I have a
strategy I'd trust", read **[docs/from-correlation-to-strategy.md](docs/from-correlation-to-strategy.md)**.
It walks through every step and why it's there.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1. Offline demo on fake data with a known, planted effect (about a minute)
python -m redsent.run --source synthetic --name demo

# 2. Same demo with NO real effect. Compare the two reports.
python -m redsent.run --source synthetic --edge 0 --name demo_null

# 3. Real data: 2024 posts from three subreddits, prices from Yahoo,
#    plus Wikipedia page views and Google Trends as plain-attention benchmarks
python -m redsent.run --source arctic --start 2024-01-01 --end 2025-01-01 --attention wiki trends --name my_2024

# 4. Only when you've finished developing: unlock the hold-out, once
python -m redsent.run --source arctic --attention wiki trends --final --name my_2024_final

# Run the tests
python -m pytest -q
```

Each run writes `results/<name>/report.md` plus an equity-curve chart and the
underlying CSVs. Downloads are cached in `data/`, so re-runs are fast.

Useful options: `--subreddits wallstreetbets stocks investing`, `--tickers AAPL TSLA ...`,
`--comments` (also pull comments: far more data, far slower), `--scorer finbert`,
`--cost-bps 5`, `--train-days 60 --test-days 20`, `--holdout 0.3`,
`--execution moc|next_open` (trade at today's close, or tomorrow's open to close),
`--cutoff-minutes 30` (how long before the close a post must be written to count).

The last 30% of days are **locked**: every table in the report uses only the
first 70%, until you run once with `--final`.

## Where the data comes from

| What | Source | Notes |
|---|---|---|
| Reddit posts/comments | [Arctic Shift](https://github.com/ArthurHeitmann/arctic_shift) API (`--source arctic`) | Free public mirror of the community Reddit archive. No key needed. Fine for a few subreddits over months. Please be gentle with it: the loader pauses between requests and caches everything. |
| Years of history | Monthly `.zst` dumps from [Academic Torrents](https://academictorrents.com/) / Arctic Shift (`--source dump --dump-files RS_2024-01.zst ...`) | Hundreds of GB for all of Reddit; per-subreddit dumps are much smaller. Needs `pip install zstandard`. `RS_` files are posts, `RC_` files are comments. |
| Prices | Yahoo Finance via `yfinance` | Split- and dividend-adjusted daily closes. Free, unofficial, occasionally flaky. |
| Attention benchmarks | Wikipedia page views ([Wikimedia API](https://wikimedia.org/api/rest_v1/)) and Google Trends (`pytrends`, unofficial) | `--attention wiki trends`. Trends is rate-limited; it pauses between requests and caches per ticker. |
| Sentiment | VADER + a Reddit trading-slang word list (default), or FinBERT (`--scorer finbert`) | FinBERT needs `pip install transformers torch` and downloads the model from Hugging Face on first use. |

These archives are for research use; they carry no commercial licence.

## Code map

| File | What it does |
|---|---|
| `redsent/reddit_data.py` | Pull posts from Arctic Shift, or stream them from dump files |
| `redsent/prices.py` | Download prices, compute today's and tomorrow's returns |
| `redsent/tickers.py` | Find tickers in text: `$TSLA`, `TSLA`, "tesla". Words like `F` or `ALL` only count with a `$` |
| `redsent/sentiment.py` | Score each post from -1 (bearish) to +1 (bullish) |
| `redsent/features.py` | Assign each post to the right trading day (NYSE calendar, cutoff before the close), score each ticker from the sentences that mention it, aggregate to daily signals |
| `redsent/attention.py` | Wikipedia page views and Google Trends, turned into abnormal-attention z-scores |
| `redsent/analysis.py` | Per-ticker correlations, daily cross-sectional IC, Granger tests, Fama-MacBeth, Benjamini-Hochberg |
| `redsent/backtest.py` | Walk-forward long/short backtest with costs, plus a placebo test |
| `redsent/synthetic.py` | Fake data with a planted effect, for tests and offline demos |
| `redsent/run.py` | Runs everything and writes the report |

## Results so far

### Real data, 2024 (r/wallstreetbets, r/stocks, r/investing; 30 tickers)

249k posts, 53k ticker mentions. Reports:
[`results/reddit_2024_moc/report.md`](results/reddit_2024_moc/report.md) (trade at the close) and
[`results/reddit_2024_next_open/report.md`](results/reddit_2024_next_open/report.md) (trade next open to close).

**Nothing predicts next-day returns.** No Reddit signal, and neither Wikipedia
views nor Google Trends, has a next-day IC distinguishable from zero in the
development period or the hold-out. Holding attention fixed, Reddit sentiment
adds nothing (Fama-MacBeth t = 0.03). The walk-forward backtest loses money after
costs in both execution styles, and on the hold-out.

A first version of the pipeline did find `sent_mean` "nearly significant"
(IC 0.039, p = 0.017). It disappeared once each ticker was scored only on the
sentences that mention it and posts in the last 30 minutes before the close were
moved to the next day. A result that vanishes under small, reasonable fixes was
never real. See the guide for what to try next.

Note: the 2024 hold-out has now been looked at. Use 2025 as the next locked period.

### Synthetic data (known answer)

* [`results/synthetic_edge/report.md`](results/synthetic_edge/report.md): a small real effect is planted.
  The tests find it and the hold-out confirms it. The walk-forward backtest makes a
  **gross Sharpe of 4.2**, but only **0.27 after 10 bps costs** (and -0.8 on the
  hold-out), because a daily-rebalanced signal trades most of the book every day.
* [`results/synthetic_no_edge/report.md`](results/synthetic_no_edge/report.md): no effect.
  Same-day sentiment still correlates strongly with returns (because price moves
  sentiment), a few per-ticker tests still look "significant" by luck, and none
  survive correction. The backtest loses about 30% a year after costs.

## Not investment advice

This is a learning and research tool. Most published Reddit-sentiment effects are
small, short-lived and concentrated in small, expensive-to-trade stocks.
Paper trade anything before risking money.
