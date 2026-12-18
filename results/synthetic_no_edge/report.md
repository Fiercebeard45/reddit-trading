# Results: `synthetic_no_edge`

Source: **synthetic** (planted edge = 0.0). Scorer: **vader**.
138,262 posts/comments, 128,837 ticker mentions, 30 tickers,
400 trading days. In-sample ends 2025-01-27; the rest is the hold-out.

## 1. The trap: same-day vs next-day

Same-day information coefficient (sentiment today vs return today). This is
usually large, because **price moves sentiment**. It is not tradable.

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |         p |   pct_days_positive |      q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|----------:|--------------------:|----------:|
| sent_mean        | ret      |    279 |   0.2575  |   0.1759 |   24.46  | 2.88e-71  |              0.9355 | 1.728e-70 |
| sent_weighted    | ret      |    279 |   0.2454  |   0.1765 |   23.23  | 4.445e-67 |              0.9319 | 1.334e-66 |
| sent_change      | ret      |    277 |   0.2421  |   0.1829 |   22.04  | 8.672e-63 |              0.9134 | 1.734e-62 |
| mentions_z       | ret      |    275 |  -0.02012 |   0.2002 |   -1.667 | 0.0967    |              0.4364 | 0.116     |
| attention_x_sent | ret      |    275 |   0.2484  |   0.1969 |   20.92  | 9.872e-59 |              0.9018 | 1.481e-58 |
| mentions         | ret      |    279 |  -0.01833 |   0.2049 |   -1.494 | 0.1362    |              0.4839 | 0.1362    |

Next-day IC (signal today vs return tomorrow), in-sample. This is what matters.

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |       p |   pct_days_positive |   q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|--------:|--------------------:|-------:|
| sent_mean        | next_ret |    279 |  0.01217  |   0.1787 |   1.138  | 0.2562  |              0.4982 | 0.4077 |
| sent_weighted    | next_ret |    279 |  0.008784 |   0.1759 |   0.8343 | 0.4048  |              0.4946 | 0.4077 |
| sent_change      | next_ret |    277 |  0.02416  |   0.1804 |   2.23   | 0.02658 |              0.5596 | 0.1595 |
| mentions_z       | next_ret |    275 | -0.01204  |   0.1858 |  -1.075  | 0.2833  |              0.4618 | 0.4077 |
| attention_x_sent | next_ret |    275 | -0.009154 |   0.1831 |  -0.8292 | 0.4077  |              0.4545 | 0.4077 |
| mentions         | next_ret |    279 | -0.01107  |   0.1956 |  -0.945  | 0.3455  |              0.4946 | 0.4077 |

## 2. Per-ticker tests and multiple comparisons

180 (ticker, signal) tests. **6** have raw p < 0.05
(about 9.0 would by pure chance). After Benjamini-Hochberg
correction, **0** survive at q < 0.05.

| ticker   | signal        |   n |      rho |        p |   q_bh |   p_bonferroni |
|:---------|:--------------|----:|---------:|---------:|-------:|---------------:|
| RIVN     | sent_change   | 274 |  0.1614  | 0.007424 | 0.9912 |              1 |
| PYPL     | mentions      | 280 | -0.1329  | 0.02619  | 0.9912 |              1 |
| LCID     | mentions      | 280 | -0.1299  | 0.02974  | 0.9912 |              1 |
| BABA     | sent_weighted | 276 |  0.1309  | 0.02974  | 0.9912 |              1 |
| NIO      | mentions_z    | 275 | -0.1238  | 0.04023  | 0.9912 |              1 |
| BABA     | sent_mean     | 276 |  0.1219  | 0.04304  | 0.9912 |              1 |
| PYPL     | mentions_z    | 275 | -0.1145  | 0.05783  | 0.9912 |              1 |
| LCID     | mentions_z    | 275 | -0.1108  | 0.06662  | 0.9912 |              1 |
| NIO      | mentions      | 280 | -0.1085  | 0.06986  | 0.9912 |              1 |
| QQQ      | sent_change   | 275 |  0.09851 | 0.1031   | 0.9912 |              1 |
| UBER     | sent_change   | 276 |  0.09498 | 0.1154   | 0.9912 |              1 |
| AMZN     | sent_weighted | 279 | -0.0919  | 0.1257   | 0.9912 |              1 |
| RIVN     | sent_weighted | 276 |  0.09146 | 0.1296   | 0.9912 |              1 |
| AMC      | mentions      | 280 |  0.08841 | 0.14     | 0.9912 |              1 |
| LCID     | sent_change   | 272 |  0.08897 | 0.1433   | 0.9912 |              1 |

## 3. Granger causality for `sent_change` (best in-sample signal)

| ticker   | signal      |   n |   min_p |   q_bh |
|:---------|:------------|----:|--------:|-------:|
| LCID     | sent_change | 279 | 0.08578 | 0.8837 |
| SNAP     | sent_change | 279 | 0.1166  | 0.8837 |
| BABA     | sent_change | 279 | 0.1226  | 0.8837 |
| GME      | sent_change | 279 | 0.1251  | 0.8837 |
| RIVN     | sent_change | 279 | 0.1473  | 0.8837 |
| AMD      | sent_change | 279 | 0.3026  | 1      |
| F        | sent_change | 279 | 0.4101  | 1      |
| AMC      | sent_change | 279 | 0.4528  | 1      |
| AAPL     | sent_change | 279 | 0.4716  | 1      |
| UBER     | sent_change | 279 | 0.6735  | 1      |

## 4. Hold-out check (touched once)

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |      p |   pct_days_positive |   q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|-------:|--------------------:|-------:|
| sent_mean        | next_ret |    120 |  0.0205   |   0.2027 |   1.108  | 0.2701 |              0.5167 | 0.8276 |
| sent_weighted    | next_ret |    120 |  0.01939  |   0.2052 |   1.035  | 0.3026 |              0.5333 | 0.8276 |
| sent_change      | next_ret |    120 |  0.0145   |   0.1937 |   0.8201 | 0.4138 |              0.4917 | 0.8276 |
| mentions_z       | next_ret |    120 |  0.001861 |   0.1863 |   0.1094 | 0.9131 |              0.5083 | 0.9131 |
| attention_x_sent | next_ret |    120 |  0.004081 |   0.1869 |   0.2392 | 0.8114 |              0.5    | 0.9131 |
| mentions         | next_ret |    120 | -0.006332 |   0.1902 |  -0.3647 | 0.716  |              0.4917 | 0.9131 |

## 5. Walk-forward backtest

Long top 20% / short bottom 20%, daily rebalance,
10 bps cost per unit turnover, train 120 days / trade 20 days.
Average daily turnover: 1.32 (1.0 = replacing half the book every day).

```
{
  "net": {
    "days": 280,
    "total_return": -0.32205073413283214,
    "ann_return": -0.2951812071675508,
    "ann_vol": 0.09605696572307489,
    "sharpe": -3.591296256352589,
    "max_drawdown": -0.34384950107488965,
    "hit_rate": 0.3892857142857143
  },
  "gross": {
    "days": 280,
    "total_return": -0.018575255389872036,
    "ann_return": -0.016733363451220007,
    "ann_vol": 0.09614801281651238,
    "sharpe": -0.12760556394734796,
    "max_drawdown": -0.12324328104048998,
    "hit_rate": 0.4857142857142857
  }
}
```

Signals chosen per block: {'sent_change': 100, 'mentions_z': 100, 'attention_x_sent': 40, 'sent_mean': 20, 'sent_weighted': 20}

Placebo (signal shuffled across tickers each day, 30 runs): real net Sharpe
-3.59 beats **80%** of placebo runs
(placebo median -4.71,
95th pct -2.80).

![equity](equity.png)

## 6. For comparison: each signal traded for the whole period (in-sample, optimistic)

| signal           |   gross_ann_return |   gross_sharpe |   net_ann_return |   net_sharpe |   net_max_drawdown |
|:-----------------|-------------------:|---------------:|-----------------:|-------------:|-------------------:|
| sent_mean        |            0.08397 |         0.974  |          -0.2451 |       -3.202 |            -0.3697 |
| sent_weighted    |            0.09633 |         1.047  |          -0.2372 |       -2.903 |            -0.3611 |
| sent_change      |            0.1677  |         1.717  |          -0.2017 |       -2.382 |            -0.3107 |
| mentions_z       |           -0.1041  |        -1.147  |          -0.323  |       -4.171 |            -0.4635 |
| attention_x_sent |           -0.06197 |        -0.6614 |          -0.3158 |       -4.148 |            -0.4654 |
