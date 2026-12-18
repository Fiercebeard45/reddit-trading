# Results: `synthetic_no_edge`

Source: **synthetic** (planted edge = 0.0). Scorer: **vader**.
Execution: **moc** (order in before today's close, exit at tomorrow's close); posts count for a day only if written
30 minutes before that day's close (NYSE calendar, early closes included).
138,262 posts/comments, 128,837 ticker mentions, 30 tickers,
401 trading days. Development period ends 2025-01-27; the rest is locked.

All sections except the last use the development period only.

## 1. The trap: same-day vs next-day

Same-day information coefficient (sentiment today vs return today). This is
usually large, because **price moves sentiment**. It is not tradable.

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |         p |   pct_days_positive |      q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|----------:|--------------------:|----------:|
| sent_mean        | ret      |    279 |   0.249   |   0.1801 |   23.09  | 1.338e-66 |              0.9283 | 6.688e-66 |
| sent_change      | ret      |    277 |   0.2351  |   0.1832 |   21.36  | 1.993e-60 |              0.8953 | 4.983e-60 |
| mentions_z       | ret      |    275 |  -0.01939 |   0.2011 |   -1.599 | 0.1109    |              0.4327 | 0.1386    |
| attention_x_sent | ret      |    275 |   0.241   |   0.201  |   19.89  | 4.309e-55 |              0.8691 | 7.182e-55 |
| mentions         | ret      |    279 |  -0.01641 |   0.2043 |   -1.341 | 0.1809    |              0.4695 | 0.1809    |

Next-day IC (signal today vs the return a position opened today earns). This is what matters.

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |       p |   pct_days_positive |   q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|--------:|--------------------:|-------:|
| sent_mean        | next_ret |    279 |   0.01245 |   0.1757 |   1.184  | 0.2376  |              0.4946 | 0.3267 |
| sent_change      | next_ret |    277 |   0.02389 |   0.1767 |   2.249  | 0.02529 |              0.556  | 0.1264 |
| mentions_z       | next_ret |    275 |  -0.01351 |   0.1851 |  -1.21   | 0.2274  |              0.4509 | 0.3267 |
| attention_x_sent | next_ret |    275 |  -0.01091 |   0.1841 |  -0.9826 | 0.3267  |              0.4473 | 0.3267 |
| mentions         | next_ret |    279 |  -0.01162 |   0.1952 |  -0.9937 | 0.3212  |              0.4946 | 0.3267 |

## 2. Per-ticker tests and multiple comparisons

150 (ticker, signal) tests. **5** have raw p < 0.05
(about 7.5 would by pure chance). After Benjamini-Hochberg
correction, **0** survive at q < 0.05.

| ticker   | signal           |   n |      rho |        p |   q_bh |   p_bonferroni |
|:---------|:-----------------|----:|---------:|---------:|-------:|---------------:|
| RIVN     | sent_change      | 274 |  0.1649  | 0.006207 | 0.9311 |         0.9311 |
| PYPL     | mentions         | 280 | -0.1388  | 0.02015  | 0.9768 |         1      |
| LCID     | mentions         | 280 | -0.1322  | 0.02694  | 0.9768 |         1      |
| PYPL     | mentions_z       | 275 | -0.1206  | 0.04568  | 0.9768 |         1      |
| NIO      | mentions_z       | 275 | -0.119   | 0.04872  | 0.9768 |         1      |
| BABA     | sent_mean        | 276 |  0.1155  | 0.05529  | 0.9768 |         1      |
| LCID     | mentions_z       | 275 | -0.1136  | 0.0599   | 0.9768 |         1      |
| NIO      | mentions         | 280 | -0.1051  | 0.07902  | 0.9768 |         1      |
| QQQ      | sent_change      | 274 |  0.1036  | 0.08686  | 0.9768 |         1      |
| SPY      | attention_x_sent | 275 | -0.09816 | 0.1043   | 0.9768 |         1      |
| LCID     | sent_change      | 273 |  0.09699 | 0.1098   | 0.9768 |         1      |
| SNAP     | sent_mean        | 274 |  0.0938  | 0.1214   | 0.9768 |         1      |
| AMD      | attention_x_sent | 275 | -0.0903  | 0.1353   | 0.9768 |         1      |
| AMC      | mentions         | 280 |  0.08925 | 0.1363   | 0.9768 |         1      |
| NIO      | sent_mean        | 279 |  0.08892 | 0.1385   | 0.9768 |         1      |

## 3. Granger causality for `sent_change` (best development-period signal)

| ticker   | signal      |   n |   min_p |   q_bh |
|:---------|:------------|----:|--------:|-------:|
| LCID     | sent_change | 279 | 0.08605 |      1 |
| SNAP     | sent_change | 279 | 0.1231  |      1 |
| BABA     | sent_change | 279 | 0.1268  |      1 |
| RIVN     | sent_change | 279 | 0.1481  |      1 |
| GME      | sent_change | 279 | 0.188   |      1 |
| AMC      | sent_change | 279 | 0.4341  |      1 |
| AAPL     | sent_change | 279 | 0.4512  |      1 |
| AMD      | sent_change | 279 | 0.5053  |      1 |
| F        | sent_change | 279 | 0.5252  |      1 |
| NIO      | sent_change | 279 | 0.5879  |      1 |

## 4. Does Reddit sentiment add anything beyond attention?

Daily cross-sectional regression of tomorrow's return rank on all of these at
once (Fama-MacBeth). Each coefficient is that signal's effect *holding the others
fixed*. If `sent_mean` stays significant next to the attention measures, Reddit
tone carries information that plain attention doesn't.

| signal     |   days |   mean_coef |   t_stat |      p |
|:-----------|-------:|------------:|---------:|-------:|
| sent_mean  |    275 |    0.009829 |   0.8955 | 0.3713 |
| mentions_z |    275 |   -0.01301  |  -1.133  | 0.2582 |

## 5. Walk-forward backtest

Long top 20% / short bottom 20%, daily rebalance,
10 bps cost per unit turnover, train 60 days (purged 1 day) / trade 20 days.
Average daily turnover: 1.29 (1.0 = replacing half the book every day).

```
{
  "net": {
    "days": 220,
    "total_return": -0.2834469247722591,
    "ann_return": -0.3173570949417235,
    "ann_vol": 0.0948731840864749,
    "sharpe": -3.9738208327636926,
    "max_drawdown": -0.2848108086629617,
    "hit_rate": 0.38636363636363635
  },
  "gross": {
    "days": 220,
    "total_return": -0.04746563215928712,
    "ann_return": -0.054179442294766456,
    "ann_vol": 0.09514843367609815,
    "sharpe": -0.5380054712304633,
    "max_drawdown": -0.06950438867824615,
    "hit_rate": 0.4909090909090909
  }
}
```

Signals chosen per block: {'sent_change': 100, 'mentions_z': 100, 'attention_x_sent': 20}

Cost sensitivity (same trades, different cost per unit of turnover):

|   cost_bps |   ann_return |   sharpe |   max_drawdown |
|-----------:|-------------:|---------:|---------------:|
|          0 |     -0.05418 |   -0.538 |        -0.0695 |
|          2 |     -0.1139  |   -1.224 |        -0.1044 |
|          5 |     -0.1964  |   -2.254 |        -0.1766 |
|         10 |     -0.3174  |   -3.974 |        -0.2848 |
|         20 |     -0.5075  |   -7.41  |        -0.4617 |
|         50 |     -0.8156  |  -17.45  |        -0.7714 |

Placebo (signal shuffled across tickers each day, 30 runs): real net Sharpe
-3.97 beats **60%** of placebo runs
(placebo median -4.25,
95th pct -2.57).

![equity](equity.png)

## 6. For comparison: each signal traded for the whole development period (hindsight, optimistic)

| signal           |   gross_ann_return |   gross_sharpe |   net_ann_return |   net_sharpe |   net_max_drawdown |
|:-----------------|-------------------:|---------------:|-----------------:|-------------:|-------------------:|
| sent_mean        |            0.05846 |         0.6963 |          -0.2642 |       -3.484 |            -0.2966 |
| sent_change      |            0.1571  |         1.685  |          -0.2054 |       -2.552 |            -0.2302 |
| mentions_z       |           -0.1256  |        -1.39   |          -0.3395 |       -4.373 |            -0.3692 |
| attention_x_sent |           -0.1145  |        -1.118  |          -0.3571 |       -4.202 |            -0.3904 |

## 7. Locked hold-out

Evaluated once with `--final`. Everything above was decided without it.

Next-day IC on the hold-out:

| signal           | target   |   days |    mean_ic |   ic_std |    t_stat |      p |   pct_days_positive |   q_bh |
|:-----------------|:---------|-------:|-----------:|---------:|----------:|-------:|--------------------:|-------:|
| sent_mean        | next_ret |    120 |  0.02547   |   0.197  |  1.417    | 0.1592 |              0.5417 | 0.7052 |
| sent_change      | next_ret |    120 |  0.01956   |   0.1983 |  1.081    | 0.2821 |              0.5333 | 0.7052 |
| mentions_z       | next_ret |    120 | -3.708e-05 |   0.189  | -0.002149 | 0.9983 |              0.5083 | 0.9983 |
| attention_x_sent | next_ret |    120 |  0.00579   |   0.1935 |  0.3278   | 0.7436 |              0.5    | 0.9295 |
| mentions         | next_ret |    120 | -0.006908  |   0.1936 | -0.3908   | 0.6966 |              0.4833 | 0.9295 |

Sentiment vs attention on the hold-out (Fama-MacBeth):

| signal     |   days |   mean_coef |   t_stat |      p |
|:-----------|-------:|------------:|---------:|-------:|
| sent_mean  |    120 |     0.02616 |   1.458  | 0.1475 |
| mentions_z |    120 |    -0.00655 |  -0.3808 | 0.704  |

Walk-forward backtest on the hold-out days:

```
{
  "net": {
    "days": 121,
    "total_return": -0.15150812666518387,
    "ann_return": -0.28977085701035765,
    "ann_vol": 0.09424045050959193,
    "sharpe": -3.581577493841701,
    "max_drawdown": -0.15150812666518387,
    "hit_rate": 0.4132231404958678
  },
  "gross": {
    "days": 121,
    "total_return": 0.0003111136353393107,
    "ann_return": 0.0006480482635176088,
    "ann_vol": 0.09482998032598378,
    "sharpe": 0.05381692009224115,
    "max_drawdown": -0.07274830792980014,
    "hit_rate": 0.48760330578512395
  }
}
```

