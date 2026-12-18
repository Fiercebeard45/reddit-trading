# Results: `synthetic_edge`

Source: **synthetic** (planted edge = 0.003). Scorer: **vader**.
Execution: **moc** (order in before today's close, exit at tomorrow's close); posts count only if written
30 minutes before that day's close
(NYSE calendar, early closes included).
138,286 posts/comments, 129,040 ticker mentions, 30 tickers,
401 trading days. Development period ends 2025-01-27; the rest is locked.

All sections except the last use the development period only.

## 1. The trap: same-day vs next-day

Same-day information coefficient (sentiment today vs return today). This is
usually large, because **price moves sentiment**. It is not tradable.

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |         p |   pct_days_positive |      q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|----------:|--------------------:|----------:|
| sent_mean        | ret      |    279 |   0.2708  |   0.1682 |   26.89  | 2.583e-79 |              0.9498 | 1.292e-78 |
| sent_change      | ret      |    277 |   0.2277  |   0.1699 |   22.3   | 1.037e-63 |              0.917  | 2.592e-63 |
| mentions_z       | ret      |    275 |  -0.02733 |   0.1952 |   -2.322 | 0.02099   |              0.4327 | 0.02624   |
| attention_x_sent | ret      |    275 |   0.2632  |   0.1961 |   22.26  | 2.192e-63 |              0.9055 | 3.654e-63 |
| mentions         | ret      |    279 |  -0.02387 |   0.1979 |   -2.014 | 0.04496   |              0.4229 | 0.04496   |

Next-day IC (signal today vs the return a position opened today earns). This is what matters.

| signal           | target   |   days |    mean_ic |   ic_std |   t_stat |         p |   pct_days_positive |     q_bh |
|:-----------------|:---------|-------:|-----------:|---------:|---------:|----------:|--------------------:|---------:|
| sent_mean        | next_ret |    279 |  0.06018   |   0.1833 |  5.485   | 9.301e-08 |              0.6129 | 4.65e-07 |
| sent_change      | next_ret |    277 |  0.03218   |   0.1898 |  2.821   | 0.005135  |              0.5451 | 0.01284  |
| mentions_z       | next_ret |    275 | -0.0002031 |   0.1925 | -0.01749 | 0.9861    |              0.5055 | 0.9861   |
| attention_x_sent | next_ret |    275 |  0.03072   |   0.1924 |  2.648   | 0.008567  |              0.5709 | 0.01428  |
| mentions         | next_ret |    279 |  0.001295  |   0.1911 |  0.1132  | 0.91      |              0.5125 | 0.9861   |

## 2. Per-ticker tests and multiple comparisons

150 (ticker, signal) tests. **7** have raw p < 0.05
(about 7.5 would by pure chance). After Benjamini-Hochberg
correction, **0** survive at q < 0.05.

| ticker   | signal           |   n |      rho |       p |   q_bh |   p_bonferroni |
|:---------|:-----------------|----:|---------:|--------:|-------:|---------------:|
| NVDA     | attention_x_sent | 275 |  0.146   | 0.01542 | 0.9402 |              1 |
| F        | sent_mean        | 272 |  0.1368  | 0.02408 | 0.9402 |              1 |
| F        | sent_change      | 270 |  0.1272  | 0.03675 | 0.9402 |              1 |
| NVDA     | sent_mean        | 276 |  0.1256  | 0.03701 | 0.9402 |              1 |
| NIO      | mentions_z       | 275 | -0.1254  | 0.03766 | 0.9402 |              1 |
| MSFT     | sent_mean        | 276 | -0.1239  | 0.03975 | 0.9402 |              1 |
| MSFT     | sent_change      | 274 | -0.1187  | 0.0496  | 0.9402 |              1 |
| AMC      | sent_mean        | 279 |  0.1122  | 0.06133 | 0.9402 |              1 |
| GME      | sent_mean        | 276 |  0.106   | 0.07879 | 0.9402 |              1 |
| AMC      | mentions         | 280 |  0.1048  | 0.07987 | 0.9402 |              1 |
| LCID     | mentions         | 280 | -0.1018  | 0.08906 | 0.9402 |              1 |
| SMCI     | attention_x_sent | 275 |  0.1015  | 0.09283 | 0.9402 |              1 |
| NIO      | mentions         | 280 | -0.1002  | 0.0941  | 0.9402 |              1 |
| BABA     | sent_mean        | 277 |  0.09759 | 0.1051  | 0.9402 |              1 |
| SMCI     | sent_mean        | 276 |  0.09636 | 0.1102  | 0.9402 |              1 |

## 3. Granger causality for `sent_mean` (best development-period signal)

| ticker   | signal    |   n |    min_p |    q_bh |
|:---------|:----------|----:|---------:|--------:|
| INTC     | sent_mean | 279 | 0.001924 | 0.05772 |
| NIO      | sent_mean | 279 | 0.04045  | 0.5775  |
| GME      | sent_mean | 279 | 0.05775  | 0.5775  |
| MSFT     | sent_mean | 279 | 0.0797   | 0.5953  |
| AMC      | sent_mean | 279 | 0.09921  | 0.5953  |
| F        | sent_mean | 279 | 0.1286   | 0.6429  |
| NVDA     | sent_mean | 279 | 0.1557   | 0.6672  |
| BABA     | sent_mean | 279 | 0.1783   | 0.6687  |
| NFLX     | sent_mean | 279 | 0.2203   | 0.6706  |
| AAPL     | sent_mean | 279 | 0.2343   | 0.6706  |

## 4. Does Reddit sentiment add anything beyond attention?

Daily cross-sectional regression of tomorrow's return rank on all of these at
once (Fama-MacBeth). Each coefficient is that signal's effect *holding the others
fixed*. If `sent_mean` stays significant next to the attention measures, Reddit
tone carries information that plain attention doesn't.

| signal     |   days |   mean_coef |   t_stat |         p |
|:-----------|-------:|------------:|---------:|----------:|
| sent_mean  |    275 |    0.06192  |   5.51   | 8.271e-08 |
| mentions_z |    275 |    0.004828 |   0.4074 | 0.6841    |

## 5. Walk-forward backtest

Long top 20% / short bottom 20%, daily rebalance,
10 bps cost per unit turnover, train 60 days (purged 1 day) / trade 20 days.
Average daily turnover: 1.41 (1.0 = replacing half the book every day).

```
{
  "net": {
    "days": 220,
    "total_return": 0.017435919836418456,
    "ann_return": 0.019997254754202,
    "ann_vol": 0.08928366880087751,
    "sharpe": 0.2662015076896278,
    "max_drawdown": -0.08356445053628625,
    "hit_rate": 0.5
  },
  "gross": {
    "days": 220,
    "total_return": 0.38803385999055284,
    "ann_return": 0.4558371469775755,
    "ann_vol": 0.08957506391196637,
    "sharpe": 4.240556555826605,
    "max_drawdown": -0.026852024630458438,
    "hit_rate": 0.6090909090909091
  }
}
```

Signals chosen per block: {'sent_mean': 220}

Cost sensitivity (same trades, different cost per unit of turnover):

|   cost_bps |   ann_return |   sharpe |   max_drawdown |
|-----------:|-------------:|---------:|---------------:|
|          0 |       0.4558 |   4.241  |       -0.02685 |
|          2 |       0.3559 |   3.448  |       -0.02948 |
|          5 |       0.2187 |   2.257  |       -0.03928 |
|         10 |       0.02   |   0.2662 |       -0.08356 |
|         20 |      -0.2857 |  -3.727  |       -0.256   |
|         50 |      -0.7555 | -15.58   |       -0.7076  |

Placebo (signal shuffled across tickers each day, 30 runs): real net Sharpe
0.27 beats **100%** of placebo runs
(placebo median -4.25,
95th pct -2.62).

![equity](equity.png)

## 6. For comparison: each signal traded for the whole development period (hindsight, optimistic)

| signal           |   gross_ann_return |   gross_sharpe |   net_ann_return |   net_sharpe |   net_max_drawdown |
|:-----------------|-------------------:|---------------:|-----------------:|-------------:|-------------------:|
| sent_mean        |            0.5105  |         4.627  |          0.06094 |       0.7022 |           -0.08356 |
| sent_change      |            0.2859  |         2.86   |         -0.1119  |      -1.281  |           -0.1752  |
| mentions_z       |            0.05811 |         0.6757 |         -0.2022  |      -2.466  |           -0.2394  |
| attention_x_sent |            0.2841  |         2.644  |         -0.06634 |      -0.6627 |           -0.1696  |

## 7. Where the hindsight P&L came from

Attribution for the fixed `sent_mean` strategy above (gross, development period).
Total gross P&L 0.463; the best 10 of 279 days
contributed **31%** of it.

| side   |    pnl |
|:-------|-------:|
| long   | 0.3388 |
| short  | 0.1244 |

Top and bottom tickers:

| ticker   |       pnl |   days_held |   share_of_total |
|:---------|----------:|------------:|-----------------:|
| AMC      |  0.0499   |         279 |          0.1077  |
| NVDA     |  0.04296  |         276 |          0.09275 |
| F        |  0.04233  |         272 |          0.09139 |
| AMZN     |  0.03437  |         279 |          0.07421 |
| NFLX     |  0.03352  |         277 |          0.07238 |
| AMD      |  0.004057 |         276 |          0.00876 |
| MU       |  0.00113  |         272 |          0.00244 |
| SOFI     | -0.01764  |         276 |         -0.03808 |
| INTC     | -0.02048  |         277 |         -0.04422 |
| MSFT     | -0.03308  |         276 |         -0.07141 |

Every fixed signal again **without GME, AMC**:

| signal           |   gross_ann_return |   gross_sharpe |   net_ann_return |   net_sharpe |
|:-----------------|-------------------:|---------------:|-----------------:|-------------:|
| sent_mean        |            0.4288  |         3.914  |         0.001373 |      0.06092 |
| sent_change      |            0.2165  |         2.117  |        -0.1642   |     -1.837   |
| mentions_z       |            0.03115 |         0.3835 |        -0.218    |     -2.655   |
| attention_x_sent |            0.278   |         2.525  |        -0.06845  |     -0.6653  |

## 8. Does Reddit add to market data? (model ladder)

Walk-forward ridge on daily ranks, refit every 20 days on the previous
60. `mean_ic` is the out-of-sample rank correlation of predictions with the
target. `ic_vs_M1` is the improvement over the market-only model on the same days, with
a Newey-West t-stat. Targets: `next_xret` market-adjusted next-day return;
`next_absret` size of tomorrow's move; `next_range` tomorrow's high-low range;
`next_abnvol` tomorrow's volume vs its 20-day norm.

| target      | model          |   days |    mean_ic |     t_nw |          p |    ic_vs_M1 |   t_vs_M1 |     p_vs_M1 |
|:------------|:---------------|-------:|-----------:|---------:|-----------:|------------:|----------:|------------:|
| next_xret   | M0 random      |    220 | -0.007283  | -0.5444  | 0.5867     | nan         |  nan      | nan         |
| next_xret   | M1 market      |    220 |  0.03748   |  3.126   | 0.002012   | nan         |  nan      | nan         |
| next_xret   | M2 +attention  |    220 |  0.0399    |  3.465   | 0.0006376  |   0.002419  |    0.4558 |   0.649     |
| next_xret   | M3 +sentiment  |    220 |  0.05336   |  4.44    | 1.429e-05  |   0.01588   |    1.861  |   0.06405   |
| next_xret   | M4 +all Reddit |    220 |  0.0519    |  4.159   | 4.596e-05  |   0.01442   |    1.411  |   0.1598    |
| next_absret | M0 random      |    220 |  0.01389   |  1.084   | 0.2796     | nan         |  nan      | nan         |
| next_absret | M1 market      |    220 |  0.007681  |  0.5951  | 0.5524     | nan         |  nan      | nan         |
| next_absret | M2 +attention  |    220 |  0.01208   |  0.9209  | 0.3581     |   0.004397  |    0.5332 |   0.5944    |
| next_absret | M3 +sentiment  |    220 |  0.01163   |  0.8804  | 0.3796     |   0.003944  |    0.5133 |   0.6083    |
| next_absret | M4 +all Reddit |    220 |  0.01617   |  1.223   | 0.2226     |   0.008492  |    0.8077 |   0.4201    |
| next_range  | M0 random      |    220 | -0.0006735 | -0.05277 | 0.958      | nan         |  nan      | nan         |
| next_range  | M1 market      |    220 | -0.01507   | -1.31    | 0.1916     | nan         |  nan      | nan         |
| next_range  | M2 +attention  |    220 | -0.01379   | -1.093   | 0.2756     |   0.00128   |    0.1875 |   0.8515    |
| next_range  | M3 +sentiment  |    220 | -0.005865  | -0.4842  | 0.6287     |   0.009202  |    0.9073 |   0.3652    |
| next_range  | M4 +all Reddit |    220 | -0.01027   | -0.8635  | 0.3888     |   0.004797  |    0.4364 |   0.6629    |
| next_abnvol | M0 random      |    220 |  0.0126    |  1.039   | 0.3001     | nan         |  nan      | nan         |
| next_abnvol | M1 market      |    220 |  0.3899    | 33.16    | 2.55e-87   | nan         |  nan      | nan         |
| next_abnvol | M2 +attention  |    220 |  0.4613    | 44.93    | 1.659e-112 |   0.07142   |   10.26   |   1.962e-20 |
| next_abnvol | M3 +sentiment  |    220 |  0.3904    | 32.65    | 4.143e-86  |   0.0005137 |    0.4918 |   0.6234    |
| next_abnvol | M4 +all Reddit |    220 |  0.4594    | 44.26    | 3.325e-111 |   0.06948   |    9.659  |   1.295e-18 |

## 9. Extreme-attention events

Event: `mentions_z >= 3` and at least 20 mentions, no repeat within 5 days.
25 events. Outcomes are event minus the same ticker's non-event average
(same prior-move bucket); 95% intervals from a bootstrap over calendar months.

| group      | outcome     |   n |   mean_abnormal |    ci_low |   ci_high | excludes_zero   |
|:-----------|:------------|----:|----------------:|----------:|----------:|:----------------|
| all events | fwd_xret_1  |  25 |       -0.004439 | -0.01879  |  0.007412 | False           |
| all events | fwd_xret_3  |  25 |       -0.006443 | -0.03141  |  0.02694  | False           |
| all events | fwd_xret_5  |  25 |       -0.01243  | -0.04903  |  0.02671  | False           |
| all events | fwd_xret_10 |  25 |       -0.01684  | -0.06789  |  0.02267  | False           |
| all events | fwd_xret_20 |  25 |       -0.02996  | -0.09072  |  0.02724  | False           |
| all events | next_absret |  25 |       -0.002415 | -0.007049 |  0.003249 | False           |
| all events | next_abnvol |  25 |        0.4685   |  0.3698   |  0.6211   | True            |

By prior 5-day move and tone (intervals only for groups with 10+ events across 4+ months):

| group                     | outcome     |   n |   mean_abnormal |   ci_low |   ci_high |   excludes_zero |
|:--------------------------|:------------|----:|----------------:|---------:|----------:|----------------:|
| prior up, tone positive   | fwd_xret_1  |   6 |       -0.006868 |      nan |       nan |             nan |
| prior up, tone positive   | fwd_xret_5  |   6 |       -0.008725 |      nan |       nan |             nan |
| prior up, tone positive   | fwd_xret_20 |   6 |       -0.04529  |      nan |       nan |             nan |
| prior up, tone positive   | next_absret |   6 |        0.003764 |      nan |       nan |             nan |
| prior up, tone negative   | fwd_xret_1  |   0 |      nan        |      nan |       nan |             nan |
| prior up, tone negative   | fwd_xret_5  |   0 |      nan        |      nan |       nan |             nan |
| prior up, tone negative   | fwd_xret_20 |   0 |      nan        |      nan |       nan |             nan |
| prior up, tone negative   | next_absret |   0 |      nan        |      nan |       nan |             nan |
| prior flat, tone positive | fwd_xret_1  |   2 |       -0.007584 |      nan |       nan |             nan |
| prior flat, tone positive | fwd_xret_5  |   2 |       -0.08448  |      nan |       nan |             nan |
| prior flat, tone positive | fwd_xret_20 |   2 |        0.0858   |      nan |       nan |             nan |
| prior flat, tone positive | next_absret |   2 |       -0.004698 |      nan |       nan |             nan |
| prior flat, tone negative | fwd_xret_1  |   7 |       -0.001156 |      nan |       nan |             nan |
| prior flat, tone negative | fwd_xret_5  |   7 |        0.02292  |      nan |       nan |             nan |
| prior flat, tone negative | fwd_xret_20 |   7 |        0.0586   |      nan |       nan |             nan |
| prior flat, tone negative | next_absret |   7 |       -0.009178 |      nan |       nan |             nan |
| prior down, tone positive | fwd_xret_1  |   1 |        0.03503  |      nan |       nan |             nan |
| prior down, tone positive | fwd_xret_5  |   1 |        0.0279   |      nan |       nan |             nan |
| prior down, tone positive | fwd_xret_20 |   1 |        0.006382 |      nan |       nan |             nan |
| prior down, tone positive | next_absret |   1 |        0.006128 |      nan |       nan |             nan |
| prior down, tone negative | fwd_xret_1  |   3 |        0.009905 |      nan |       nan |             nan |
| prior down, tone negative | fwd_xret_5  |   3 |       -0.04657  |      nan |       nan |             nan |
| prior down, tone negative | fwd_xret_20 |   3 |       -0.1639   |      nan |       nan |             nan |
| prior down, tone negative | next_absret |   3 |       -0.0115   |      nan |       nan |             nan |

## 10. Locked hold-out

Evaluated once with `--final`. Everything above was decided without it.

Next-day IC on the hold-out:

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |        p |   pct_days_positive |    q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|---------:|--------------------:|--------:|
| sent_mean        | next_ret |    120 |  0.04525  |   0.18   |  2.754   | 0.006821 |              0.5917 | 0.03411 |
| sent_change      | next_ret |    120 |  0.0322   |   0.169  |  2.087   | 0.039    |              0.6083 | 0.0975  |
| mentions_z       | next_ret |    120 |  0.01214  |   0.1957 |  0.6794  | 0.4982   |              0.55   | 0.6227  |
| attention_x_sent | next_ret |    120 |  0.02752  |   0.1908 |  1.58    | 0.1168   |              0.5917 | 0.1947  |
| mentions         | next_ret |    120 | -0.001696 |   0.1957 | -0.09495 | 0.9245   |              0.475  | 0.9245  |

Sentiment vs attention on the hold-out (Fama-MacBeth):

| signal     |   days |   mean_coef |   t_stat |       p |
|:-----------|-------:|------------:|---------:|--------:|
| sent_mean  |    120 |    0.04468  |   2.605  | 0.01036 |
| mentions_z |    120 |    0.009971 |   0.5367 | 0.5925  |

Walk-forward backtest on the hold-out days:

```
{
  "net": {
    "days": 121,
    "total_return": -0.03859863189046431,
    "ann_return": -0.07870940037297813,
    "ann_vol": 0.09535455617596243,
    "sharpe": -0.812341911691181,
    "max_drawdown": -0.12054139774920047,
    "hit_rate": 0.4793388429752066
  },
  "gross": {
    "days": 121,
    "total_return": 0.13553575694901898,
    "ann_return": 0.3030577973843098,
    "ann_vol": 0.09560577399922515,
    "sharpe": 2.8175726250908433,
    "max_drawdown": -0.0674333494955599,
    "hit_rate": 0.5454545454545454
  }
}
```

