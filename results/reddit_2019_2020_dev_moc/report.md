# Results: `reddit_2019_2020_dev_moc`

Source: **arctic**. Scorer: **vader**.
Execution: **moc** (order in before today's close, exit at tomorrow's close); posts count only if written
30 minutes before that day's close
(NYSE calendar, early closes included).
555,427 posts/comments, 106,062 ticker mentions, 30 tickers,
505 trading days. The whole period is development data (no hold-out).

All sections except the last use the development period only.

## 1. The trap: same-day vs next-day

Same-day information coefficient (sentiment today vs return today). This is
usually large, because **price moves sentiment**. It is not tradable.

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |         p |   pct_days_positive |      q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|----------:|--------------------:|----------:|
| sent_mean        | ret      |    505 |   0.04854 |   0.2434 |    4.48  | 9.235e-06 |              0.5901 | 2.309e-05 |
| sent_change      | ret      |    503 |   0.0396  |   0.2658 |    3.34  | 0.0008986 |              0.5706 | 0.001498  |
| mentions_z       | ret      |    504 |   0.0139  |   0.247  |    1.263 | 0.2071    |              0.5218 | 0.2071    |
| attention_x_sent | ret      |    503 |   0.06023 |   0.2438 |    5.54  | 4.891e-08 |              0.5905 | 2.446e-07 |
| mentions         | ret      |    505 |   0.02666 |   0.2489 |    2.407 | 0.01645   |              0.5485 | 0.02056   |

Next-day IC (signal today vs the return a position opened today earns). This is what matters.

| signal           | target   |   days |    mean_ic |   ic_std |   t_stat |      p |   pct_days_positive |   q_bh |
|:-----------------|:---------|-------:|-----------:|---------:|---------:|-------:|--------------------:|-------:|
| sent_mean        | next_ret |    505 | -0.001761  |   0.248  | -0.1596  | 0.8733 |              0.4812 | 0.9617 |
| sent_change      | next_ret |    503 | -0.004282  |   0.2511 | -0.3824  | 0.7023 |              0.493  | 0.9617 |
| mentions_z       | next_ret |    504 | -0.0005001 |   0.2336 | -0.04806 | 0.9617 |              0.506  | 0.9617 |
| attention_x_sent | next_ret |    503 |  0.001504  |   0.225  |  0.15    | 0.8808 |              0.4891 | 0.9617 |
| mentions         | next_ret |    505 |  0.01679   |   0.2513 |  1.502   | 0.1338 |              0.5366 | 0.6688 |

## 2. Per-ticker tests and multiple comparisons

123 (ticker, signal) tests. **2** have raw p < 0.05
(about 6.2 would by pure chance). After Benjamini-Hochberg
correction, **0** survive at q < 0.05.

| ticker   | signal           |   n |      rho |       p |   q_bh |   p_bonferroni |
|:---------|:-----------------|----:|---------:|--------:|-------:|---------------:|
| SMCI     | mentions_z       |  82 | -0.2391  | 0.03053 | 0.8689 |              1 |
| F        | mentions         | 505 | -0.08806 | 0.04795 | 0.8689 |              1 |
| AMD      | sent_change      | 480 |  0.08665 | 0.05783 | 0.8689 |              1 |
| AMD      | attention_x_sent | 504 | -0.08141 | 0.06783 | 0.8689 |              1 |
| AMD      | mentions_z       | 504 | -0.07902 | 0.07633 | 0.8689 |              1 |
| PLTR     | sent_mean        |  63 | -0.2225  | 0.07962 | 0.8689 |              1 |
| AMD      | sent_mean        | 482 |  0.07634 | 0.09412 | 0.8689 |              1 |
| MSFT     | sent_change      | 477 | -0.07547 | 0.09969 | 0.8689 |              1 |
| AMD      | mentions         | 505 | -0.07144 | 0.1089  | 0.8689 |              1 |
| PYPL     | sent_change      | 296 | -0.09275 | 0.1113  | 0.8689 |              1 |
| NIO      | sent_mean        | 341 |  0.08613 | 0.1124  | 0.8689 |              1 |
| PYPL     | mentions         | 505 |  0.06586 | 0.1394  | 0.8689 |              1 |
| MU       | sent_change      | 117 | -0.1371  | 0.1404  | 0.8689 |              1 |
| AAPL     | attention_x_sent | 504 |  0.06557 | 0.1415  | 0.8689 |              1 |
| TSLA     | mentions         | 505 |  0.06467 | 0.1467  | 0.8689 |              1 |

## 3. Granger causality for `mentions` (best development-period signal)

| ticker   | signal   |   n |     min_p |     q_bh |
|:---------|:---------|----:|----------:|---------:|
| UBER     | mentions | 415 | 8.452e-05 | 0.002197 |
| SPY      | mentions | 505 | 0.007441  | 0.07249  |
| INTC     | mentions | 505 | 0.008365  | 0.07249  |
| SNAP     | mentions | 505 | 0.01758   | 0.1143   |
| AMD      | mentions | 505 | 0.03663   | 0.1905   |
| PYPL     | mentions | 505 | 0.05193   | 0.225    |
| SMCI     | mentions | 505 | 0.1088    | 0.3791   |
| DIS      | mentions | 505 | 0.1166    | 0.3791   |
| BABA     | mentions | 505 | 0.2246    | 0.6489   |
| AAPL     | mentions | 505 | 0.2763    | 0.7184   |

## 4. Does Reddit sentiment add anything beyond attention?

Daily cross-sectional regression of tomorrow's return rank on all of these at
once (Fama-MacBeth). Each coefficient is that signal's effect *holding the others
fixed*. If `sent_mean` stays significant next to the attention measures, Reddit
tone carries information that plain attention doesn't.

| signal     |   days |   mean_coef |   t_stat |      p |
|:-----------|-------:|------------:|---------:|-------:|
| sent_mean  |    504 |   -0.001554 |  -0.1416 | 0.8874 |
| mentions_z |    504 |    0.002961 |   0.2782 | 0.781  |

## 5. Walk-forward backtest

Long top 20% / short bottom 20%, daily rebalance,
10 bps cost per unit turnover, train 60 days (purged 1 day) / trade 20 days.
Average daily turnover: 1.49 (1.0 = replacing half the book every day).

```
{
  "net": {
    "days": 445,
    "total_return": -0.399757156474115,
    "ann_return": -0.25102328101766047,
    "ann_vol": 0.1798022509429727,
    "sharpe": -1.5170456996718005,
    "max_drawdown": -0.41300633348509697,
    "hit_rate": 0.4134831460674157
  },
  "gross": {
    "days": 445,
    "total_return": 0.16344490249405075,
    "ann_return": 0.08951030270053129,
    "ann_vol": 0.17961515306042125,
    "sharpe": 0.5667556421002131,
    "max_drawdown": -0.1594518454098729,
    "hit_rate": 0.4943820224719101
  }
}
```

Signals chosen per block: {'sent_mean': 140, 'mentions_z': 140, 'sent_change': 85, 'attention_x_sent': 80}

Cost sensitivity (same trades, different cost per unit of turnover):

|   cost_bps |   ann_return |   sharpe |   max_drawdown |
|-----------:|-------------:|---------:|---------------:|
|          0 |      0.08951 |   0.5668 |        -0.1595 |
|          2 |      0.01088 |   0.1497 |        -0.186  |
|          5 |     -0.0966  |  -0.4758 |        -0.2242 |
|         10 |     -0.251   |  -1.517  |        -0.413  |
|         20 |     -0.4854  |  -3.592  |        -0.6934 |
|         50 |     -0.8337  |  -9.701  |        -0.9579 |

Placebo (signal shuffled across tickers each day, 30 runs): real net Sharpe
-1.52 beats **100%** of placebo runs
(placebo median -2.73,
95th pct -1.79).

![equity](equity.png)

## 6. For comparison: each signal traded for the whole development period (hindsight, optimistic)

| signal           |   gross_ann_return |   gross_sharpe |   net_ann_return |   net_sharpe |   net_max_drawdown |
|:-----------------|-------------------:|---------------:|-----------------:|-------------:|-------------------:|
| sent_mean        |            0.08094 |         0.5319 |          -0.2803 |      -1.791  |            -0.4869 |
| sent_change      |            0.08739 |         0.5518 |          -0.281  |      -1.725  |            -0.5146 |
| mentions_z       |            0.05853 |         0.4207 |          -0.2472 |      -1.594  |            -0.4923 |
| attention_x_sent |            0.1466  |         0.7584 |          -0.1908 |      -0.9076 |            -0.4297 |

## 7. Where the hindsight P&L came from

Attribution for the fixed `attention_x_sent` strategy above (gross, development period).
Total gross P&L 0.318; the best 10 of 504 days
contributed **153%** of it.

| side   |      pnl |
|:-------|---------:|
| long   |  0.41    |
| short  | -0.09227 |

Top and bottom tickers:

| ticker   |      pnl |   days_held |   share_of_total |
|:---------|---------:|------------:|-----------------:|
| NIO      |  0.1717  |         502 |           0.5403 |
| AMC      |  0.1356  |         443 |           0.4268 |
| BA       |  0.07625 |         503 |           0.24   |
| UBER     |  0.06838 |         477 |           0.2152 |
| AMZN     |  0.05239 |         504 |           0.1649 |
| F        | -0.02294 |         469 |          -0.0722 |
| PYPL     | -0.05573 |         502 |          -0.1754 |
| GOOGL    | -0.06868 |         504 |          -0.2162 |
| AMD      | -0.08018 |         504 |          -0.2524 |
| BABA     | -0.08605 |         502 |          -0.2709 |

Every fixed signal again **without GME, AMC**:

| signal           |   gross_ann_return |   gross_sharpe |   net_ann_return |   net_sharpe |
|:-----------------|-------------------:|---------------:|-----------------:|-------------:|
| sent_mean        |           0.04687  |        0.3605  |          -0.3023 |       -2.105 |
| sent_change      |          -0.005736 |        0.05326 |          -0.3419 |       -2.312 |
| mentions_z       |           0.1285   |        0.8393  |          -0.1982 |       -1.307 |
| attention_x_sent |           0.08448  |        0.5131  |          -0.229  |       -1.231 |

## 8. Does Reddit add to market data? (model ladder)

Walk-forward ridge on daily ranks, refit every 20 days on the previous
60. `mean_ic` is the out-of-sample rank correlation of predictions with the
target. `ic_vs_M1` is the improvement over the market-only model on the same days, with
a Newey-West t-stat. Targets: `next_xret` market-adjusted next-day return;
`next_absret` size of tomorrow's move; `next_range` tomorrow's high-low range;
`next_abnvol` tomorrow's volume vs its 20-day norm.

| target      | model          |   days |   mean_ic |     t_nw |          p |    ic_vs_M1 |   t_vs_M1 |   p_vs_M1 |
|:------------|:---------------|-------:|----------:|---------:|-----------:|------------:|----------:|----------:|
| next_xret   | M0 random      |    445 |  0.003179 |   0.3338 | 0.7387     | nan         |  nan      | nan       |
| next_xret   | M1 market      |    445 |  0.007104 |   0.5544 | 0.5796     | nan         |  nan      | nan       |
| next_xret   | M2 +attention  |    445 |  0.0163   |   1.363  | 0.1735     |   0.009193  |    1.338  |   0.1815  |
| next_xret   | M3 +sentiment  |    445 | -0.002121 |  -0.175  | 0.8611     |  -0.009225  |   -1.768  |   0.07782 |
| next_xret   | M4 +all Reddit |    445 |  0.009662 |   0.8199 | 0.4127     |   0.002558  |    0.3159 |   0.7523  |
| next_absret | M0 random      |    445 |  0.009668 |   0.9827 | 0.3263     | nan         |  nan      | nan       |
| next_absret | M1 market      |    445 |  0.3827   |  35.06   | 5.529e-130 | nan         |  nan      | nan       |
| next_absret | M2 +attention  |    445 |  0.3825   |  36.19   | 1.598e-134 |  -0.0001566 |   -0.1101 |   0.9124  |
| next_absret | M3 +sentiment  |    445 |  0.3824   |  35.15   | 2.265e-130 |  -0.000332  |   -0.2395 |   0.8108  |
| next_absret | M4 +all Reddit |    445 |  0.3804   |  35.73   | 1.116e-132 |  -0.002331  |   -1.281  |   0.201   |
| next_range  | M0 random      |    445 |  0.02081  |   2.094  | 0.03685    | nan         |  nan      | nan       |
| next_range  | M1 market      |    445 |  0.7421   | 101.9    | 3.905e-310 | nan         |  nan      | nan       |
| next_range  | M2 +attention  |    445 |  0.7442   | 105.5    | 0          |   0.002111  |    2.493  |   0.01302 |
| next_range  | M3 +sentiment  |    445 |  0.7416   | 100.9    | 2.555e-308 |  -0.0005172 |   -0.9729 |   0.3311  |
| next_range  | M4 +all Reddit |    445 |  0.7442   | 104.2    | 0          |   0.002056  |    2.419  |   0.01595 |
| next_abnvol | M0 random      |    445 | -0.01268  |  -1.255  | 0.21       | nan         |  nan      | nan       |
| next_abnvol | M1 market      |    445 |  0.5231   |  38.21   | 1.821e-142 | nan         |  nan      | nan       |
| next_abnvol | M2 +attention  |    445 |  0.5243   |  38.81   | 9.279e-145 |   0.001177  |    0.6297 |   0.5292  |
| next_abnvol | M3 +sentiment  |    445 |  0.5226   |  38.48   | 1.727e-143 |  -0.0005449 |   -0.7689 |   0.4424  |
| next_abnvol | M4 +all Reddit |    445 |  0.5226   |  39.03   | 1.302e-145 |  -0.0005528 |   -0.2502 |   0.8026  |

## 9. Extreme-attention events

Event: `mentions_z >= 3` and at least 20 mentions, no repeat within 5 days.
45 events. Outcomes are event minus the same ticker's non-event average
(same prior-move bucket); 95% intervals from a bootstrap over calendar months.

| group      | outcome     |   n |   mean_abnormal |     ci_low |   ci_high | excludes_zero   |
|:-----------|:------------|----:|----------------:|-----------:|----------:|:----------------|
| all events | fwd_xret_1  |  44 |       0.0008194 | -0.01395   |   0.01535 | False           |
| all events | fwd_xret_3  |  44 |       0.009577  | -0.01327   |   0.02803 | False           |
| all events | fwd_xret_5  |  44 |       0.01779   | -0.01108   |   0.04428 | False           |
| all events | fwd_xret_10 |  44 |       0.0241    | -0.008699  |   0.05921 | False           |
| all events | fwd_xret_20 |  44 |       0.043     | -0.02875   |   0.1305  | False           |
| all events | next_absret |  44 |       0.008765  | -8.024e-05 |   0.0194  | False           |
| all events | next_abnvol |  44 |       0.7054    |  0.5078    |   0.8885  | True            |

By prior 5-day move and tone (intervals only for groups with 10+ events across 4+ months):

| group                     | outcome     |   n |   mean_abnormal |   ci_low |   ci_high |   excludes_zero |
|:--------------------------|:------------|----:|----------------:|---------:|----------:|----------------:|
| prior up, tone positive   | fwd_xret_1  |   6 |        0.01941  |      nan |       nan |             nan |
| prior up, tone positive   | fwd_xret_5  |   6 |        0.04719  |      nan |       nan |             nan |
| prior up, tone positive   | fwd_xret_20 |   6 |        0.2026   |      nan |       nan |             nan |
| prior up, tone positive   | next_absret |   6 |       -0.007972 |      nan |       nan |             nan |
| prior up, tone negative   | fwd_xret_1  |   1 |       -0.01508  |      nan |       nan |             nan |
| prior up, tone negative   | fwd_xret_5  |   1 |       -0.09139  |      nan |       nan |             nan |
| prior up, tone negative   | fwd_xret_20 |   1 |        0.1853   |      nan |       nan |             nan |
| prior up, tone negative   | next_absret |   1 |       -0.007055 |      nan |       nan |             nan |
| prior flat, tone positive | fwd_xret_1  |   1 |        0.00327  |      nan |       nan |             nan |
| prior flat, tone positive | fwd_xret_5  |   1 |        0.000197 |      nan |       nan |             nan |
| prior flat, tone positive | fwd_xret_20 |   1 |       -0.0492   |      nan |       nan |             nan |
| prior flat, tone positive | next_absret |   1 |       -0.004374 |      nan |       nan |             nan |
| prior flat, tone negative | fwd_xret_1  |   3 |        0.01127  |      nan |       nan |             nan |
| prior flat, tone negative | fwd_xret_5  |   3 |        0.0063   |      nan |       nan |             nan |
| prior flat, tone negative | fwd_xret_20 |   3 |       -0.005458 |      nan |       nan |             nan |
| prior flat, tone negative | next_absret |   3 |        0.02915  |      nan |       nan |             nan |
| prior down, tone positive | fwd_xret_1  |   0 |      nan        |      nan |       nan |             nan |
| prior down, tone positive | fwd_xret_5  |   0 |      nan        |      nan |       nan |             nan |
| prior down, tone positive | fwd_xret_20 |   0 |      nan        |      nan |       nan |             nan |
| prior down, tone positive | next_absret |   0 |      nan        |      nan |       nan |             nan |
| prior down, tone negative | fwd_xret_1  |   7 |       -0.01404  |      nan |       nan |             nan |
| prior down, tone negative | fwd_xret_5  |   7 |        0.08697  |      nan |       nan |             nan |
| prior down, tone negative | fwd_xret_20 |   7 |        0.2139   |      nan |       nan |             nan |
| prior down, tone negative | next_absret |   7 |        0.003505 |      nan |       nan |             nan |

## 10. Locked hold-out

**Locked.** The 0 days from 2021-01-01 have not been looked at. Run once with `--final` when development is finished.
