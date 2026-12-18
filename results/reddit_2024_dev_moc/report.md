# Results: `reddit_2024_dev_moc`

Source: **arctic**. Scorer: **vader**.
Execution: **moc** (order in before today's close, exit at tomorrow's close); posts count only if written
30 minutes before that day's close
(NYSE calendar, early closes included).
249,004 posts/comments, 53,317 ticker mentions, 30 tickers,
252 trading days. The whole period is development data (no hold-out).

All sections except the last use the development period only.

## 1. The trap: same-day vs next-day

Same-day information coefficient (sentiment today vs return today). This is
usually large, because **price moves sentiment**. It is not tradable.

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |         p |   pct_days_positive |     q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|----------:|--------------------:|---------:|
| sent_mean        | ret      |    252 |   0.02861 |   0.2143 |   2.119  | 0.03509   |              0.5873 | 0.0614   |
| sent_change      | ret      |    250 |   0.01473 |   0.2191 |   1.063  | 0.2889    |              0.5    | 0.3901   |
| mentions_z       | ret      |    251 |   0.02706 |   0.1994 |   2.151  | 0.03246   |              0.5339 | 0.0614   |
| attention_x_sent | ret      |    251 |   0.04309 |   0.2019 |   3.38   | 0.0008401 |              0.5857 | 0.005881 |
| mentions         | ret      |    252 |   0.02875 |   0.21   |   2.174  | 0.03063   |              0.5476 | 0.0614   |
| wiki_z           | ret      |    247 |   0.01407 |   0.2286 |   0.9672 | 0.3344    |              0.5344 | 0.3901   |
| trends_z         | ret      |    247 |   0.01076 |   0.2272 |   0.7446 | 0.4572    |              0.5263 | 0.4572   |

Next-day IC (signal today vs the return a position opened today earns). This is what matters.

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |      p |   pct_days_positive |   q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|-------:|--------------------:|-------:|
| sent_mean        | next_ret |    252 |  0.008488 |   0.2286 |   0.5895 | 0.5561 |              0.4881 | 0.6213 |
| sent_change      | next_ret |    250 |  0.0114   |   0.2411 |   0.7472 | 0.4556 |              0.476  | 0.6213 |
| mentions_z       | next_ret |    251 |  0.006053 |   0.1939 |   0.4946 | 0.6213 |              0.4861 | 0.6213 |
| attention_x_sent | next_ret |    251 |  0.01264  |   0.1864 |   1.074  | 0.2838 |              0.506  | 0.6213 |
| mentions         | next_ret |    252 |  0.01088  |   0.2085 |   0.8287 | 0.4081 |              0.5476 | 0.6213 |
| wiki_z           | next_ret |    247 |  0.01782  |   0.2102 |   1.333  | 0.1839 |              0.5547 | 0.6213 |
| trends_z         | next_ret |    247 |  0.006703 |   0.2035 |   0.5176 | 0.6052 |              0.5061 | 0.6213 |

## 2. Per-ticker tests and multiple comparisons

207 (ticker, signal) tests. **13** have raw p < 0.05
(about 10.4 would by pure chance). After Benjamini-Hochberg
correction, **0** survive at q < 0.05.

| ticker   | signal           |   n |     rho |         p |    q_bh |   p_bonferroni |
|:---------|:-----------------|----:|--------:|----------:|--------:|---------------:|
| SMCI     | trends_z         | 238 |  0.2297 | 0.0003521 | 0.07289 |        0.07289 |
| SNAP     | attention_x_sent | 251 | -0.1845 | 0.003355  | 0.195   |        0.6946  |
| NFLX     | sent_mean        | 203 | -0.2036 | 0.003567  | 0.195   |        0.7383  |
| AMC      | mentions_z       | 251 | -0.1777 | 0.00475   | 0.195   |        0.9832  |
| GME      | mentions         | 252 | -0.174  | 0.005611  | 0.195   |        1       |
| GME      | mentions_z       | 251 | -0.1742 | 0.005652  | 0.195   |        1       |
| SOFI     | mentions         | 252 | -0.1511 | 0.0164    | 0.4203  |        1       |
| SMCI     | wiki_z           | 247 |  0.1503 | 0.01807   | 0.4203  |        1       |
| BA       | attention_x_sent | 250 |  0.1492 | 0.01827   | 0.4203  |        1       |
| SOFI     | mentions_z       | 251 | -0.1426 | 0.02386   | 0.4883  |        1       |
| AMD      | mentions         | 252 | -0.1403 | 0.02595   | 0.4883  |        1       |
| SNAP     | mentions         | 252 | -0.1355 | 0.0316    | 0.545   |        1       |
| AMC      | mentions         | 252 | -0.1251 | 0.04731   | 0.7533  |        1       |
| SNAP     | sent_mean        |  77 | -0.2134 | 0.06238   | 0.8439  |        1       |
| LCID     | wiki_z           | 247 |  0.1151 | 0.07093   | 0.8439  |        1       |

## 3. Granger causality for `wiki_z` (best development-period signal)

| ticker   | signal   |   n |    min_p |    q_bh |
|:---------|:---------|----:|---------:|--------:|
| GME      | wiki_z   | 252 | 0.001899 | 0.05697 |
| ARM      | wiki_z   | 252 | 0.01597  | 0.1837  |
| AMC      | wiki_z   | 252 | 0.01837  | 0.1837  |
| MSFT     | wiki_z   | 252 | 0.05082  | 0.3812  |
| SMCI     | wiki_z   | 252 | 0.158    | 0.9479  |
| LCID     | wiki_z   | 252 | 0.2241   | 1       |
| QQQ      | wiki_z   | 252 | 0.2352   | 1       |
| UBER     | wiki_z   | 252 | 0.4834   | 1       |
| F        | wiki_z   | 252 | 0.5362   | 1       |
| SOFI     | wiki_z   | 252 | 0.546    | 1       |

## 4. Does Reddit sentiment add anything beyond attention?

Daily cross-sectional regression of tomorrow's return rank on all of these at
once (Fama-MacBeth). Each coefficient is that signal's effect *holding the others
fixed*. If `sent_mean` stays significant next to the attention measures, Reddit
tone carries information that plain attention doesn't.

| signal     |   days |   mean_coef |   t_stat |      p |
|:-----------|-------:|------------:|---------:|-------:|
| sent_mean  |    247 |   0.00723   |  0.5003  | 0.6173 |
| mentions_z |    247 |   0.01054   |  0.8393  | 0.4021 |
| wiki_z     |    247 |   0.02204   |  1.633   | 0.1038 |
| trends_z   |    247 |   0.0006333 |  0.04696 | 0.9626 |

## 5. Walk-forward backtest

Long top 20% / short bottom 20%, daily rebalance,
10 bps cost per unit turnover, train 60 days (purged 1 day) / trade 20 days.
Average daily turnover: 1.52 (1.0 = replacing half the book every day).

```
{
  "net": {
    "days": 192,
    "total_return": -0.30379515972757587,
    "ann_return": -0.37828354385533525,
    "ann_vol": 0.17779322741459744,
    "sharpe": -2.5818340367218986,
    "max_drawdown": -0.34686140021373113,
    "hit_rate": 0.4114583333333333
  },
  "gross": {
    "days": 192,
    "total_return": -0.06724761408613267,
    "ann_return": -0.08732036761920303,
    "ann_vol": 0.17756900682686425,
    "sharpe": -0.4259108546266213,
    "max_drawdown": -0.19109453155685152,
    "hit_rate": 0.4739583333333333
  }
}
```

Signals chosen per block: {'sent_change': 72, 'mentions_z': 60, 'sent_mean': 40, 'attention_x_sent': 20}

Cost sensitivity (same trades, different cost per unit of turnover):

|   cost_bps |   ann_return |   sharpe |   max_drawdown |
|-----------:|-------------:|---------:|---------------:|
|          0 |     -0.08732 |  -0.4259 |        -0.1911 |
|          2 |     -0.1547  |  -0.8576 |        -0.2231 |
|          5 |     -0.2467  |  -1.505  |        -0.2688 |
|         10 |     -0.3783  |  -2.582  |        -0.3469 |
|         20 |     -0.5767  |  -4.728  |        -0.4928 |
|         50 |     -0.867   | -11.05   |        -0.7849 |

Placebo (signal shuffled across tickers each day, 30 runs): real net Sharpe
-2.58 beats **27%** of placebo runs
(placebo median -2.07,
95th pct -0.54).

![equity](equity.png)

## 6. For comparison: each signal traded for the whole development period (hindsight, optimistic)

| signal           |   gross_ann_return |   gross_sharpe |   net_ann_return |   net_sharpe |   net_max_drawdown |
|:-----------------|-------------------:|---------------:|-----------------:|-------------:|-------------------:|
| sent_mean        |            0.1816  |        0.9913  |          -0.2159 |      -1.216  |            -0.275  |
| sent_change      |            0.2191  |        1.131   |          -0.1889 |      -0.9954 |            -0.2505 |
| mentions_z       |           -0.03112 |       -0.06645 |          -0.3119 |      -1.831  |            -0.3661 |
| attention_x_sent |            0.6111  |        2.215   |           0.1373 |       0.6815 |            -0.1207 |

## 7. Where the hindsight P&L came from

Attribution for the fixed `attention_x_sent` strategy above (gross, development period).
Total gross P&L 0.503; the best 10 of 251 days
contributed **72%** of it.

| side   |    pnl |
|:-------|-------:|
| long   | 0.2579 |
| short  | 0.2454 |

Top and bottom tickers:

| ticker   |      pnl |   days_held |   share_of_total |
|:---------|---------:|------------:|-----------------:|
| GME      |  0.1152  |         251 |          0.2289  |
| NIO      |  0.1111  |         251 |          0.2207  |
| BA       |  0.0956  |         250 |          0.19    |
| PLTR     |  0.06593 |         251 |          0.131   |
| NFLX     |  0.05375 |         251 |          0.1068  |
| INTC     | -0.0252  |         251 |         -0.05007 |
| ARM      | -0.03301 |         223 |         -0.0656  |
| SNAP     | -0.03619 |         251 |         -0.07192 |
| DIS      | -0.04669 |         251 |         -0.09278 |
| SMCI     | -0.06877 |         247 |         -0.1366  |

Every fixed signal again **without GME, AMC**:

| signal           |   gross_ann_return |   gross_sharpe |   net_ann_return |   net_sharpe |
|:-----------------|-------------------:|---------------:|-----------------:|-------------:|
| sent_mean        |            0.1378  |         0.7962 |        -0.2429   |      -1.426  |
| sent_change      |            0.05208 |         0.3611 |        -0.3023   |      -1.779  |
| mentions_z       |            0.2902  |         1.578  |        -0.08355  |      -0.4261 |
| attention_x_sent |            0.4172  |         1.748  |         0.006777 |       0.1387 |

## 8. Does Reddit add to market data? (model ladder)

Walk-forward ridge on daily ranks, refit every 20 days on the previous
60. `mean_ic` is the out-of-sample rank correlation of predictions with the
target. `ic_vs_M1` is the improvement over the market-only model on the same days, with
a Newey-West t-stat. Targets: `next_xret` market-adjusted next-day return;
`next_absret` size of tomorrow's move; `next_range` tomorrow's high-low range;
`next_abnvol` tomorrow's volume vs its 20-day norm.

| target      | model           |   days |   mean_ic |     t_nw |          p |    ic_vs_M1 |   t_vs_M1 |    p_vs_M1 |
|:------------|:----------------|-------:|----------:|---------:|-----------:|------------:|----------:|-----------:|
| next_xret   | M0 random       |    192 |  0.01284  |   1.063  | 0.289      | nan         |  nan      | nan        |
| next_xret   | M1 market       |    192 |  0.03532  |   1.915  | 0.05698    | nan         |  nan      | nan        |
| next_xret   | M2 +attention   |    192 |  0.04034  |   2.471  | 0.01433    |   0.005016  |    0.7515 |   0.4533   |
| next_xret   | M3 +sentiment   |    192 |  0.02886  |   1.637  | 0.1034     |  -0.006461  |   -0.895  |   0.3719   |
| next_xret   | M4 +all Reddit  |    192 |  0.0288   |   1.821  | 0.07012    |  -0.006522  |   -0.6832 |   0.4953   |
| next_xret   | M5 +Wiki/Trends |    192 |  0.02081  |   1.291  | 0.1982     |  -0.01451   |   -1.549  |   0.1231   |
| next_absret | M0 random       |    192 |  0.01208  |   0.9732 | 0.3317     | nan         |  nan      | nan        |
| next_absret | M1 market       |    192 |  0.4423   |  31.5    | 1.413e-77  | nan         |  nan      | nan        |
| next_absret | M2 +attention   |    192 |  0.4407   |  31.19   | 6.951e-77  |  -0.001523  |   -1.023  |   0.3074   |
| next_absret | M3 +sentiment   |    192 |  0.4411   |  31.3    | 4.038e-77  |  -0.001143  |   -1.046  |   0.2971   |
| next_absret | M4 +all Reddit  |    192 |  0.4411   |  31.54   | 1.158e-77  |  -0.00114   |   -0.6726 |   0.502    |
| next_absret | M5 +Wiki/Trends |    192 |  0.4402   |  31.47   | 1.689e-77  |  -0.00209   |   -1.154  |   0.2501   |
| next_range  | M0 random       |    192 |  0.009207 |   0.7204 | 0.4721     | nan         |  nan      | nan        |
| next_range  | M1 market       |    192 |  0.7868   |  99.9    | 7.939e-167 | nan         |  nan      | nan        |
| next_range  | M2 +attention   |    192 |  0.7873   | 101.3    | 5.798e-168 |   0.0005029 |    0.5941 |   0.5532   |
| next_range  | M3 +sentiment   |    192 |  0.7869   | 100.1    | 5.239e-167 |   0.0001483 |    0.3079 |   0.7585   |
| next_range  | M4 +all Reddit  |    192 |  0.7869   | 101.3    | 5.662e-168 |   0.0001622 |    0.1821 |   0.8557   |
| next_range  | M5 +Wiki/Trends |    192 |  0.7863   | 100.7    | 1.822e-167 |  -0.0005284 |   -0.5514 |   0.582    |
| next_abnvol | M0 random       |    192 |  0.01562  |   1.123  | 0.2629     | nan         |  nan      | nan        |
| next_abnvol | M1 market       |    192 |  0.501    |  29.43   | 6.91e-73   | nan         |  nan      | nan        |
| next_abnvol | M2 +attention   |    192 |  0.5075   |  29.37   | 9.282e-73  |   0.006482  |    3.029  |   0.002791 |
| next_abnvol | M3 +sentiment   |    192 |  0.5005   |  29.58   | 3.092e-73  |  -0.0005423 |   -0.6736 |   0.5014   |
| next_abnvol | M4 +all Reddit  |    192 |  0.507    |  29.21   | 2.204e-72  |   0.006025  |    2.698  |   0.007599 |
| next_abnvol | M5 +Wiki/Trends |    192 |  0.5087   |  28.43   | 1.502e-70  |   0.007673  |    2.449  |   0.01524  |

## 9. Extreme-attention events

Event: `mentions_z >= 3` and at least 20 mentions, no repeat within 5 days.
33 events. Outcomes are event minus the same ticker's non-event average
(same prior-move bucket); 95% intervals from a bootstrap over calendar months.

| group      | outcome     |   n |   mean_abnormal |    ci_low |   ci_high | excludes_zero   |
|:-----------|:------------|----:|----------------:|----------:|----------:|:----------------|
| all events | fwd_xret_1  |  33 |        0.02675  | -0.01132  |   0.07035 | False           |
| all events | fwd_xret_3  |  33 |       -0.004189 | -0.04351  |   0.04603 | False           |
| all events | fwd_xret_5  |  33 |       -0.02323  | -0.07558  |   0.0247  | False           |
| all events | fwd_xret_10 |  33 |       -0.009111 | -0.07665  |   0.05578 | False           |
| all events | fwd_xret_20 |  33 |       -0.01714  | -0.06041  |   0.04085 | False           |
| all events | next_absret |  33 |        0.04232  |  0.001528 |   0.09223 | True            |
| all events | next_abnvol |  33 |        0.6697   |  0.3505   |   0.9731  | True            |

By prior 5-day move and tone (intervals only for groups with 10+ events across 4+ months):

| group                     | outcome     |   n |   mean_abnormal |   ci_low |   ci_high |   excludes_zero |
|:--------------------------|:------------|----:|----------------:|---------:|----------:|----------------:|
| prior up, tone positive   | fwd_xret_1  |   1 |       -0.08586  |      nan |       nan |             nan |
| prior up, tone positive   | fwd_xret_5  |   1 |       -0.1911   |      nan |       nan |             nan |
| prior up, tone positive   | fwd_xret_20 |   1 |       -0.1382   |      nan |       nan |             nan |
| prior up, tone positive   | next_absret |   1 |        0.05687  |      nan |       nan |             nan |
| prior up, tone negative   | fwd_xret_1  |   2 |        0.3074   |      nan |       nan |             nan |
| prior up, tone negative   | fwd_xret_5  |   2 |       -0.1314   |      nan |       nan |             nan |
| prior up, tone negative   | fwd_xret_20 |   2 |       -0.01651  |      nan |       nan |             nan |
| prior up, tone negative   | next_absret |   2 |        0.2803   |      nan |       nan |             nan |
| prior flat, tone positive | fwd_xret_1  |   1 |       -0.006267 |      nan |       nan |             nan |
| prior flat, tone positive | fwd_xret_5  |   1 |        0.09225  |      nan |       nan |             nan |
| prior flat, tone positive | fwd_xret_20 |   1 |       -0.036    |      nan |       nan |             nan |
| prior flat, tone positive | next_absret |   1 |       -0.009535 |      nan |       nan |             nan |
| prior flat, tone negative | fwd_xret_1  |   4 |       -0.002377 |      nan |       nan |             nan |
| prior flat, tone negative | fwd_xret_5  |   4 |       -0.01512  |      nan |       nan |             nan |
| prior flat, tone negative | fwd_xret_20 |   4 |       -0.02096  |      nan |       nan |             nan |
| prior flat, tone negative | next_absret |   4 |       -0.006069 |      nan |       nan |             nan |
| prior down, tone positive | fwd_xret_1  |   0 |      nan        |      nan |       nan |             nan |
| prior down, tone positive | fwd_xret_5  |   0 |      nan        |      nan |       nan |             nan |
| prior down, tone positive | fwd_xret_20 |   0 |      nan        |      nan |       nan |             nan |
| prior down, tone positive | next_absret |   0 |      nan        |      nan |       nan |             nan |
| prior down, tone negative | fwd_xret_1  |   5 |       -0.03124  |      nan |       nan |             nan |
| prior down, tone negative | fwd_xret_5  |   5 |       -0.1438   |      nan |       nan |             nan |
| prior down, tone negative | fwd_xret_20 |   5 |       -0.03767  |      nan |       nan |             nan |
| prior down, tone negative | next_absret |   5 |        0.01962  |      nan |       nan |             nan |

## 10. Locked hold-out

**Locked.** The 0 days from 2025-01-01 have not been looked at. Run once with `--final` when development is finished.
