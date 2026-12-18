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

# 3. Real data: 6 months of posts from three subreddits, prices from Yahoo
python -m redsent.run --source arctic --start 2024-01-01 --end 2024-07-01 --name h1_2024

# Run the tests
python -m pytest -q
```

Each run writes `results/<name>/report.md` plus an equity-curve chart and the
underlying CSVs. Downloads are cached in `data/`, so re-runs are fast.

Useful options: `--subreddits wallstreetbets stocks investing`, `--tickers AAPL TSLA ...`,
`--comments` (also pull comments: far more data, far slower), `--scorer finbert`,
`--cost-bps 5`, `--train-days 120 --test-days 20`, `--holdout 0.3`.

## Where the data comes from

| What | Source | Notes |
|---|---|---|
| Reddit posts/comments | [Arctic Shift](https://github.com/ArthurHeitmann/arctic_shift) API (`--source arctic`) | Free public mirror of the community Reddit archive. No key needed. Fine for a few subreddits over months. Please be gentle with it: the loader pauses between requests and caches everything. |
| Years of history | Monthly `.zst` dumps from [Academic Torrents](https://academictorrents.com/) / Arctic Shift (`--source dump --dump-files RS_2024-01.zst ...`) | Hundreds of GB for all of Reddit; per-subreddit dumps are much smaller. Needs `pip install zstandard`. `RS_` files are posts, `RC_` files are comments. |
| Prices | Yahoo Finance via `yfinance` | Split- and dividend-adjusted daily closes. Free, unofficial, occasionally flaky. |
| Sentiment | VADER + a Reddit trading-slang word list (default), or FinBERT (`--scorer finbert`) | FinBERT needs `pip install transformers torch` and downloads the model from Hugging Face on first use. |

These archives are for research use; they carry no commercial licence.

## Code map

| File | What it does |
|---|---|
| `redsent/reddit_data.py` | Pull posts from Arctic Shift, or stream them from dump files |
| `redsent/prices.py` | Download prices, compute today's and tomorrow's returns |
| `redsent/tickers.py` | Find tickers in text: `$TSLA`, `TSLA`, "tesla". Words like `F` or `ALL` only count with a `$` |
| `redsent/sentiment.py` | Score each post from -1 (bearish) to +1 (bullish) |
| `redsent/features.py` | Assign each post to the right trading day, aggregate to daily signals per ticker |
| `redsent/analysis.py` | Per-ticker correlations, daily cross-sectional IC, Granger tests, Benjamini-Hochberg |
| `redsent/backtest.py` | Walk-forward long/short backtest with costs, plus a placebo test |
| `redsent/synthetic.py` | Fake data with a planted effect, for tests and offline demos |
| `redsent/run.py` | Runs everything and writes the report |

## Example results (synthetic data)

Two committed example reports show what the pipeline does when the answer is known:

* [`results/synthetic_edge/report.md`](results/synthetic_edge/report.md): a small real effect is planted.
  The next-day tests find it, the hold-out confirms it, and the walk-forward backtest
  makes a **gross Sharpe of 4.1**. After 10 bps of trading costs it falls to **0.19**,
  because a daily-rebalanced signal trades most of the book every day.
* [`results/synthetic_no_edge/report.md`](results/synthetic_no_edge/report.md): no effect.
  Same-day sentiment still correlates strongly with returns (because price moves
  sentiment), a few per-ticker tests still look "significant" by luck, and none
  survive correction. The backtest loses 30% a year after costs.

Real-data results depend on the window you pull; run step 3 above to get yours.

## Not investment advice

This is a learning and research tool. Most published Reddit-sentiment effects are
small, short-lived and concentrated in small, expensive-to-trade stocks.
Paper trade anything before risking money.
