# Results: `reddit_2024_moc`

Source: **arctic**. Scorer: **vader**.
Execution: **moc** (order in before today's close, exit at tomorrow's close); posts count for a day only if written
30 minutes before that day's close (NYSE calendar, early closes included).
249,004 posts/comments, 53,317 ticker mentions, 30 tickers,
252 trading days. Development period ends 2024-09-13; the rest is locked.

All sections except the last use the development period only.

## 1. The trap: same-day vs next-day

Same-day information coefficient (sentiment today vs return today). This is
usually large, because **price moves sentiment**. It is not tradable.

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |       p |   pct_days_positive |   q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|--------:|--------------------:|-------:|
| sent_mean        | ret      |    175 |   0.02952 |   0.2251 |   1.735  | 0.08458 |              0.5886 | 0.1701 |
| sent_change      | ret      |    174 |   0.01724 |   0.2329 |   0.9764 | 0.3302  |              0.5057 | 0.3852 |
| mentions_z       | ret      |    171 |   0.02546 |   0.1997 |   1.668  | 0.09722 |              0.5263 | 0.1701 |
| attention_x_sent | ret      |    171 |   0.03407 |   0.1976 |   2.254  | 0.02545 |              0.5731 | 0.1701 |
| mentions         | ret      |    175 |   0.02693 |   0.1986 |   1.794  | 0.07463 |              0.5257 | 0.1701 |
| wiki_z           | ret      |    171 |   0.02    |   0.2264 |   1.155  | 0.2497  |              0.5322 | 0.3496 |
| trends_z         | ret      |    171 |   0.00462 |   0.2297 |   0.263  | 0.7929  |              0.5088 | 0.7929 |

Next-day IC (signal today vs the return a position opened today earns). This is what matters.

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |      p |   pct_days_positive |   q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|-------:|--------------------:|-------:|
| sent_mean        | next_ret |    176 | 0.003938  |   0.2358 |  0.2215  | 0.8249 |              0.5057 | 0.9416 |
| sent_change      | next_ret |    174 | 0.00291   |   0.233  |  0.1648  | 0.8693 |              0.4713 | 0.9416 |
| mentions_z       | next_ret |    171 | 0.0009839 |   0.1753 |  0.07339 | 0.9416 |              0.4678 | 0.9416 |
| attention_x_sent | next_ret |    171 | 0.006269  |   0.1797 |  0.4562  | 0.6488 |              0.4971 | 0.9416 |
| mentions         | next_ret |    176 | 0.005249  |   0.2034 |  0.3423  | 0.7325 |              0.5455 | 0.9416 |
| wiki_z           | next_ret |    171 | 0.01897   |   0.2167 |  1.145   | 0.2538 |              0.5439 | 0.9416 |
| trends_z         | next_ret |    171 | 0.01214   |   0.209  |  0.7595  | 0.4486 |              0.5088 | 0.9416 |

## 2. Per-ticker tests and multiple comparisons

207 (ticker, signal) tests. **14** have raw p < 0.05
(about 10.4 would by pure chance). After Benjamini-Hochberg
correction, **0** survive at q < 0.05.

| ticker   | signal           |   n |     rho |        p |   q_bh |   p_bonferroni |
|:---------|:-----------------|----:|--------:|---------:|-------:|---------------:|
| SMCI     | trends_z         | 162 |  0.239  | 0.002189 | 0.4531 |         0.4531 |
| SNAP     | attention_x_sent | 171 | -0.2024 | 0.007944 | 0.6952 |         1      |
| GME      | mentions_z       | 171 | -0.1899 | 0.01287  | 0.6952 |         1      |
| GME      | mentions         | 176 | -0.1784 | 0.01784  | 0.6952 |         1      |
| AMC      | attention_x_sent | 171 | -0.1787 | 0.01937  | 0.6952 |         1      |
| NFLX     | sent_mean        | 145 | -0.1898 | 0.02224  | 0.6952 |         1      |
| LCID     | wiki_z           | 171 |  0.1671 | 0.02893  | 0.6952 |         1      |
| SMCI     | wiki_z           | 171 |  0.1645 | 0.0316   | 0.6952 |         1      |
| MU       | trends_z         | 171 |  0.1621 | 0.0342   | 0.6952 |         1      |
| SNAP     | mentions         | 176 | -0.159  | 0.03505  | 0.6952 |         1      |
| GOOGL    | sent_mean        | 176 | -0.1529 | 0.04282  | 0.6952 |         1      |
| SOFI     | mentions         | 176 | -0.1523 | 0.04357  | 0.6952 |         1      |
| AMC      | trends_z         | 171 | -0.1538 | 0.04455  | 0.6952 |         1      |
| BA       | attention_x_sent | 171 |  0.1521 | 0.04702  | 0.6952 |         1      |
| SPY      | mentions_z       | 171 | -0.1475 | 0.05418  | 0.7313 |         1      |

## 3. Granger causality for `wiki_z` (best development-period signal)

| ticker   | signal   |   n |    min_p |    q_bh |
|:---------|:---------|----:|---------:|--------:|
| GME      | wiki_z   | 175 | 0.00574  | 0.09252 |
| ARM      | wiki_z   | 175 | 0.006168 | 0.09252 |
| AMC      | wiki_z   | 175 | 0.01043  | 0.1043  |
| INTC     | wiki_z   | 175 | 0.01922  | 0.1442  |
| LCID     | wiki_z   | 175 | 0.04646  | 0.2788  |
| MSFT     | wiki_z   | 175 | 0.07037  | 0.3519  |
| SMCI     | wiki_z   | 175 | 0.3263   | 1       |
| NIO      | wiki_z   | 175 | 0.5985   | 1       |
| QQQ      | wiki_z   | 175 | 0.6186   | 1       |
| BABA     | wiki_z   | 175 | 0.6961   | 1       |

## 4. Does Reddit sentiment add anything beyond attention?

Daily cross-sectional regression of tomorrow's return rank on all of these at
once (Fama-MacBeth). Each coefficient is that signal's effect *holding the others
fixed*. If `sent_mean` stays significant next to the attention measures, Reddit
tone carries information that plain attention doesn't.

| signal     |   days |   mean_coef |   t_stat |      p |
|:-----------|-------:|------------:|---------:|-------:|
| sent_mean  |    171 |   0.0005713 |  0.03158 | 0.9748 |
| mentions_z |    171 |   0.003666  |  0.2596  | 0.7955 |
| wiki_z     |    171 |   0.02158   |  1.294   | 0.1974 |
| trends_z   |    171 |   0.008118  |  0.4812  | 0.631  |

## 5. Walk-forward backtest

Long top 20% / short bottom 20%, daily rebalance,
10 bps cost per unit turnover, train 60 days (purged 1 day) / trade 20 days.
Average daily turnover: 1.56 (1.0 = replacing half the book every day).

```
{
  "net": {
    "days": 116,
    "total_return": -0.18643313436668352,
    "ann_return": -0.3612409503379814,
    "ann_vol": 0.18304400498141093,
    "sharpe": -2.3552622759095567,
    "max_drawdown": -0.2419366532883701,
    "hit_rate": 0.4051724137931034
  },
  "gross": {
    "days": 116,
    "total_return": -0.024894210912733472,
    "ann_return": -0.05329245645826386,
    "ann_vol": 0.18276107539075973,
    "sharpe": -0.20861377367412262,
    "max_drawdown": -0.14493721780636604,
    "hit_rate": 0.46551724137931033
  }
}
```

Signals chosen per block: {'sent_change': 40, 'sent_mean': 40, 'mentions_z': 20, 'attention_x_sent': 16}

Cost sensitivity (same trades, different cost per unit of turnover):

|   cost_bps |   ann_return |   sharpe |   max_drawdown |
|-----------:|-------------:|---------:|---------------:|
|          0 |     -0.05329 |  -0.2086 |        -0.1449 |
|          2 |     -0.1249  |  -0.6385 |        -0.1628 |
|          5 |     -0.2223  |  -1.283  |        -0.1897 |
|         10 |     -0.3612  |  -2.355  |        -0.2419 |
|         20 |     -0.5693  |  -4.492  |        -0.3478 |
|         50 |     -0.8685  | -10.8    |        -0.6069 |

Placebo (signal shuffled across tickers each day, 30 runs): real net Sharpe
-2.36 beats **67%** of placebo runs
(placebo median -2.70,
95th pct -0.57).

![equity](equity.png)

## 6. For comparison: each signal traded for the whole development period (hindsight, optimistic)

| signal           |   gross_ann_return |   gross_sharpe |   net_ann_return |   net_sharpe |   net_max_drawdown |
|:-----------------|-------------------:|---------------:|-----------------:|-------------:|-------------------:|
| sent_mean        |            0.192   |         1.006  |          -0.2104 |      -1.126  |            -0.2066 |
| sent_change      |            0.2352  |         1.196  |          -0.1782 |      -0.9246 |            -0.1728 |
| mentions_z       |           -0.05666 |        -0.1963 |          -0.3223 |      -1.868  |            -0.2924 |
| attention_x_sent |            0.7402  |         2.503  |           0.237  |       1.032  |            -0.1045 |

## 7. Locked hold-out

Evaluated once with `--final`. Everything above was decided without it.

Next-day IC on the hold-out:

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |      p |   pct_days_positive |   q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|-------:|--------------------:|-------:|
| sent_mean        | next_ret |     76 |  0.01903  |   0.212  |   0.7824 | 0.4364 |              0.4474 | 0.5838 |
| sent_change      | next_ret |     76 |  0.03082  |   0.2594 |   1.036  | 0.3035 |              0.4868 | 0.5838 |
| mentions_z       | next_ret |     76 |  0.02766  |   0.2221 |   1.086  | 0.2812 |              0.5526 | 0.5838 |
| attention_x_sent | next_ret |     76 |  0.02849  |   0.2022 |   1.228  | 0.2232 |              0.5395 | 0.5838 |
| mentions         | next_ret |     76 |  0.02393  |   0.2205 |   0.9459 | 0.3472 |              0.5526 | 0.5838 |
| wiki_z           | next_ret |     76 |  0.01524  |   0.1962 |   0.6771 | 0.5004 |              0.5789 | 0.5838 |
| trends_z         | next_ret |     76 | -0.005532 |   0.1914 |  -0.252  | 0.8018 |              0.5    | 0.8018 |

Sentiment vs attention on the hold-out (Fama-MacBeth):

| signal     |   days |   mean_coef |   t_stat |      p |
|:-----------|-------:|------------:|---------:|-------:|
| sent_mean  |     76 |     0.02156 |   0.9187 | 0.3612 |
| mentions_z |     76 |     0.0213  |   0.8238 | 0.4127 |
| wiki_z     |     76 |     0.02352 |   1.019  | 0.3113 |
| trends_z   |     76 |    -0.01387 |  -0.6282 | 0.5318 |

Walk-forward backtest on the hold-out days:

```
{
  "net": {
    "days": 76,
    "total_return": -0.14430380382580232,
    "ann_return": -0.40353351388077185,
    "ann_vol": 0.17059734505263166,
    "sharpe": -2.9416108868250657,
    "max_drawdown": -0.1566370828207737,
    "hit_rate": 0.42105263157894735
  },
  "gross": {
    "days": 76,
    "total_return": -0.04366216534245737,
    "ann_return": -0.13759497655657116,
    "ann_vol": 0.1704663850759924,
    "sharpe": -0.7840711900304861,
    "max_drawdown": -0.11623513452740497,
    "hit_rate": 0.4868421052631579
  }
}
```

