# Results: `synthetic_edge`

Source: **synthetic** (planted edge = 0.003). Scorer: **vader**.
138,286 posts/comments, 129,040 ticker mentions, 30 tickers,
400 trading days. In-sample ends 2025-01-27; the rest is the hold-out.

## 1. The trap: same-day vs next-day

Same-day information coefficient (sentiment today vs return today). This is
usually large, because **price moves sentiment**. It is not tradable.

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |         p |   pct_days_positive |      q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|----------:|--------------------:|----------:|
| sent_mean        | ret      |    279 |   0.2724  |   0.1722 |   26.42  | 8.642e-78 |              0.9427 | 5.185e-77 |
| sent_weighted    | ret      |    279 |   0.264   |   0.1759 |   25.07  | 2.472e-73 |              0.9247 | 7.416e-73 |
| sent_change      | ret      |    277 |   0.2301  |   0.1715 |   22.33  | 8.581e-64 |              0.9025 | 1.287e-63 |
| mentions_z       | ret      |    275 |  -0.02749 |   0.1968 |   -2.316 | 0.0213    |              0.44   | 0.02556   |
| attention_x_sent | ret      |    275 |   0.2648  |   0.1954 |   22.47  | 4.062e-64 |              0.9091 | 8.125e-64 |
| mentions         | ret      |    279 |  -0.02319 |   0.2001 |   -1.936 | 0.05388   |              0.4373 | 0.05388   |

Next-day IC (signal today vs return tomorrow), in-sample. This is what matters.

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |         p |   pct_days_positive |      q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|----------:|--------------------:|----------:|
| sent_mean        | next_ret |    279 | 0.05912   |   0.182  |  5.427   | 1.25e-07  |              0.6272 | 7.502e-07 |
| sent_weighted    | next_ret |    279 | 0.05441   |   0.1804 |  5.038   | 8.473e-07 |              0.6452 | 2.542e-06 |
| sent_change      | next_ret |    277 | 0.03403   |   0.1907 |  2.97    | 0.003239  |              0.5415 | 0.006477  |
| mentions_z       | next_ret |    275 | 0.0008777 |   0.1932 |  0.07536 | 0.94      |              0.4945 | 0.94      |
| attention_x_sent | next_ret |    275 | 0.03164   |   0.1915 |  2.74    | 0.00655   |              0.5636 | 0.009825  |
| mentions         | next_ret |    279 | 0.002297  |   0.1924 |  0.1994  | 0.8421    |              0.4982 | 0.94      |

## 2. Per-ticker tests and multiple comparisons

180 (ticker, signal) tests. **8** have raw p < 0.05
(about 9.0 would by pure chance). After Benjamini-Hochberg
correction, **0** survive at q < 0.05.

| ticker   | signal           |   n |     rho |       p |   q_bh |   p_bonferroni |
|:---------|:-----------------|----:|--------:|--------:|-------:|---------------:|
| F        | sent_weighted    | 272 |  0.1491 | 0.01385 | 0.9019 |              1 |
| NVDA     | attention_x_sent | 275 |  0.1472 | 0.01457 | 0.9019 |              1 |
| F        | sent_mean        | 272 |  0.1305 | 0.03146 | 0.9019 |              1 |
| MSFT     | sent_weighted    | 276 | -0.1286 | 0.03275 | 0.9019 |              1 |
| NVDA     | sent_weighted    | 276 |  0.1232 | 0.04077 | 0.9019 |              1 |
| NIO      | mentions_z       | 275 | -0.1215 | 0.04411 | 0.9019 |              1 |
| AMC      | sent_weighted    | 279 |  0.1196 | 0.04596 | 0.9019 |              1 |
| F        | sent_change      | 270 |  0.1206 | 0.04769 | 0.9019 |              1 |
| NVDA     | sent_mean        | 276 |  0.1137 | 0.05914 | 0.9019 |              1 |
| MSFT     | sent_change      | 274 | -0.1118 | 0.06457 | 0.9019 |              1 |
| BABA     | attention_x_sent | 275 |  0.11   | 0.06847 | 0.9019 |              1 |
| AMC      | mentions         | 280 |  0.1073 | 0.07308 | 0.9019 |              1 |
| MSFT     | sent_mean        | 276 | -0.1067 | 0.07678 | 0.9019 |              1 |
| AMC      | sent_mean        | 279 |  0.1056 | 0.07834 | 0.9019 |              1 |
| GME      | sent_mean        | 276 |  0.1056 | 0.0798  | 0.9019 |              1 |

## 3. Granger causality for `sent_mean` (best in-sample signal)

| ticker   | signal    |   n |    min_p |    q_bh |
|:---------|:----------|----:|---------:|--------:|
| INTC     | sent_mean | 279 | 0.003049 | 0.09148 |
| NIO      | sent_mean | 279 | 0.03024  | 0.4536  |
| GME      | sent_mean | 279 | 0.06084  | 0.6084  |
| MSFT     | sent_mean | 279 | 0.1012   | 0.6288  |
| F        | sent_mean | 279 | 0.1539   | 0.6288  |
| AMC      | sent_mean | 279 | 0.1708   | 0.6288  |
| NFLX     | sent_mean | 279 | 0.1875   | 0.6288  |
| LCID     | sent_mean | 279 | 0.1947   | 0.6288  |
| BABA     | sent_mean | 279 | 0.2021   | 0.6288  |
| AAPL     | sent_mean | 279 | 0.212    | 0.6288  |

## 4. Hold-out check (touched once)

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |        p |   pct_days_positive |    q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|---------:|--------------------:|--------:|
| sent_mean        | next_ret |    120 |  0.04657  |   0.1825 |   2.795  | 0.006057 |              0.6    | 0.03372 |
| sent_weighted    | next_ret |    120 |  0.04431  |   0.1885 |   2.575  | 0.01124  |              0.6    | 0.03372 |
| sent_change      | next_ret |    120 |  0.03277  |   0.1731 |   2.073  | 0.0403   |              0.5917 | 0.0806  |
| mentions_z       | next_ret |    120 |  0.01155  |   0.1929 |   0.6562 | 0.513    |              0.525  | 0.6156  |
| attention_x_sent | next_ret |    120 |  0.02749  |   0.1895 |   1.589  | 0.1147   |              0.6    | 0.172   |
| mentions         | next_ret |    120 | -0.003049 |   0.1962 |  -0.1702 | 0.8651   |              0.475  | 0.8651  |

## 5. Walk-forward backtest

Long top 20% / short bottom 20%, daily rebalance,
10 bps cost per unit turnover, train 120 days / trade 20 days.
Average daily turnover: 1.42 (1.0 = replacing half the book every day).

```
{
  "net": {
    "days": 280,
    "total_return": 0.014769693158311448,
    "ann_return": 0.013282960123016885,
    "ann_vol": 0.0925496968919878,
    "sharpe": 0.1886915051607032,
    "max_drawdown": -0.06803065119880503,
    "hit_rate": 0.48928571428571427
  },
  "gross": {
    "days": 280,
    "total_return": 0.5111676118244857,
    "ann_return": 0.45004464323474513,
    "ann_vol": 0.09236938647287841,
    "sharpe": 4.071839772576066,
    "max_drawdown": -0.03888836574285304,
    "hit_rate": 0.5928571428571429
  }
}
```

Signals chosen per block: {'sent_mean': 280}

Placebo (signal shuffled across tickers each day, 30 runs): real net Sharpe
0.19 beats **100%** of placebo runs
(placebo median -4.35,
95th pct -3.15).

![equity](equity.png)

## 6. For comparison: each signal traded for the whole period (in-sample, optimistic)

| signal           |   gross_ann_return |   gross_sharpe |   net_ann_return |   net_sharpe |   net_max_drawdown |
|:-----------------|-------------------:|---------------:|-----------------:|-------------:|-------------------:|
| sent_mean        |             0.5105 |          4.601 |          0.05885 |       0.6746 |           -0.07473 |
| sent_weighted    |             0.3655 |          3.428 |         -0.04531 |      -0.4562 |           -0.1239  |
| sent_change      |             0.3255 |          3.234 |         -0.08184 |      -0.9193 |           -0.1644  |
| mentions_z       |             0.1394 |          1.504 |         -0.1366  |      -1.592  |           -0.2387  |
| attention_x_sent |             0.2994 |          2.872 |         -0.04649 |      -0.465  |           -0.1543  |
