# Results: `reddit_2024_dev_next_open`

Source: **arctic**. Scorer: **vader**.
Execution: **next_open** (buy at tomorrow's open, sell at tomorrow's close); posts count only if written
30 minutes before the next day's open (overnight posts included)
(NYSE calendar, early closes included).
249,004 posts/comments, 53,317 ticker mentions, 30 tickers,
252 trading days. The whole period is development data (no hold-out).

All sections except the last use the development period only.

## 1. The trap: same-day vs next-day

Same-day information coefficient (sentiment today vs return today). This is
usually large, because **price moves sentiment**. It is not tradable.

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |         p |   pct_days_positive |      q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|----------:|--------------------:|----------:|
| sent_mean        | ret      |    252 |   0.05731 |   0.2231 |    4.078 | 6.091e-05 |              0.5992 | 8.527e-05 |
| sent_change      | ret      |    251 |   0.04184 |   0.2313 |    2.866 | 0.004509  |              0.5737 | 0.004509  |
| mentions_z       | ret      |    252 |   0.07002 |   0.2037 |    5.457 | 1.161e-07 |              0.619  | 2.709e-07 |
| attention_x_sent | ret      |    252 |   0.1023  |   0.1993 |    8.146 | 1.775e-14 |              0.7063 | 1.243e-13 |
| mentions         | ret      |    252 |   0.06181 |   0.2116 |    4.637 | 5.698e-06 |              0.5992 | 9.972e-06 |
| wiki_z           | ret      |    248 |   0.04069 |   0.2104 |    3.045 | 0.002576  |              0.5444 | 0.003005  |
| trends_z         | ret      |    248 |   0.09654 |   0.225  |    6.757 | 1.003e-10 |              0.6573 | 3.512e-10 |

Next-day IC (signal today vs the return a position opened today earns). This is what matters.

| signal           | target   |   days |    mean_ic |   ic_std |   t_stat |      p |   pct_days_positive |   q_bh |
|:-----------------|:---------|-------:|-----------:|---------:|---------:|-------:|--------------------:|-------:|
| sent_mean        | next_ret |    252 |  0.009269  |   0.2237 |   0.6579 | 0.5112 |              0.5119 | 0.7849 |
| sent_change      | next_ret |    251 |  0.01322   |   0.2235 |   0.9373 | 0.3495 |              0.5498 | 0.7849 |
| mentions_z       | next_ret |    252 | -0.01338   |   0.213  |  -0.9977 | 0.3194 |              0.4841 | 0.7849 |
| attention_x_sent | next_ret |    252 | -0.01469   |   0.2085 |  -1.118  | 0.2646 |              0.4683 | 0.7849 |
| mentions         | next_ret |    252 |  0.005556  |   0.2085 |   0.4229 | 0.6727 |              0.5317 | 0.7849 |
| wiki_z           | next_ret |    248 | -0.0004854 |   0.2203 |  -0.0347 | 0.9724 |              0.496  | 0.9724 |
| trends_z         | next_ret |    248 | -0.006376  |   0.2288 |  -0.4389 | 0.6611 |              0.5121 | 0.7849 |

## 2. Per-ticker tests and multiple comparisons

207 (ticker, signal) tests. **14** have raw p < 0.05
(about 10.4 would by pure chance). After Benjamini-Hochberg
correction, **0** survive at q < 0.05.

| ticker   | signal           |   n |     rho |        p |   q_bh |   p_bonferroni |
|:---------|:-----------------|----:|--------:|---------:|-------:|---------------:|
| AMC      | mentions_z       | 251 | -0.1695 | 0.007115 | 0.6691 |              1 |
| AMD      | trends_z         | 248 | -0.16   | 0.01163  | 0.6691 |              1 |
| INTC     | trends_z         | 248 | -0.1565 | 0.0136   | 0.6691 |              1 |
| RIVN     | trends_z         | 248 | -0.1473 | 0.02032  | 0.6691 |              1 |
| NFLX     | sent_mean        | 189 | -0.1618 | 0.02614  | 0.6691 |              1 |
| NIO      | mentions_z       | 252 |  0.1329 | 0.03497  | 0.6691 |              1 |
| AMD      | sent_mean        | 245 |  0.1348 | 0.03499  | 0.6691 |              1 |
| NFLX     | mentions_z       | 252 | -0.1329 | 0.03499  | 0.6691 |              1 |
| NFLX     | attention_x_sent | 252 | -0.1327 | 0.03531  | 0.6691 |              1 |
| AMC      | mentions         | 252 | -0.1276 | 0.04305  | 0.6691 |              1 |
| INTC     | wiki_z           | 248 | -0.128  | 0.04395  | 0.6691 |              1 |
| AMC      | attention_x_sent | 251 | -0.1263 | 0.04555  | 0.6691 |              1 |
| META     | attention_x_sent | 252 | -0.1253 | 0.04688  | 0.6691 |              1 |
| NIO      | mentions         | 252 |  0.1245 | 0.04829  | 0.6691 |              1 |
| SOFI     | trends_z         | 248 | -0.1233 | 0.05241  | 0.6691 |              1 |

## 3. Granger causality for `attention_x_sent` (best development-period signal)

| ticker   | signal           |   n |     min_p |      q_bh |
|:---------|:-----------------|----:|----------:|----------:|
| PLTR     | attention_x_sent | 252 | 5.135e-08 | 1.541e-06 |
| SMCI     | attention_x_sent | 252 | 0.00331   | 0.03416   |
| BA       | attention_x_sent | 252 | 0.003416  | 0.03416   |
| ARM      | attention_x_sent | 252 | 0.08493   | 0.6315    |
| LCID     | attention_x_sent | 252 | 0.1053    | 0.6315    |
| NVDA     | attention_x_sent | 252 | 0.1313    | 0.6432    |
| MU       | attention_x_sent | 252 | 0.1546    | 0.6432    |
| NIO      | attention_x_sent | 252 | 0.1715    | 0.6432    |
| SNAP     | attention_x_sent | 252 | 0.1945    | 0.6484    |
| TSLA     | attention_x_sent | 252 | 0.2909    | 0.7861    |

## 4. Does Reddit sentiment add anything beyond attention?

Daily cross-sectional regression of tomorrow's return rank on all of these at
once (Fama-MacBeth). Each coefficient is that signal's effect *holding the others
fixed*. If `sent_mean` stays significant next to the attention measures, Reddit
tone carries information that plain attention doesn't.

| signal     |   days |   mean_coef |   t_stat |      p |
|:-----------|-------:|------------:|---------:|-------:|
| sent_mean  |    248 |    0.01426  |   0.9669 | 0.3345 |
| mentions_z |    248 |   -0.01048  |  -0.7129 | 0.4766 |
| wiki_z     |    248 |    0.004101 |   0.2927 | 0.77   |
| trends_z   |    248 |    0.004946 |   0.3315 | 0.7406 |

## 5. Walk-forward backtest

Long top 20% / short bottom 20%, daily rebalance,
10 bps cost per unit turnover, train 60 days (purged 1 day) / trade 20 days.
Average daily turnover: 2.00 (1.0 = replacing half the book every day).

```
{
  "net": {
    "days": 192,
    "total_return": -0.23455872373480624,
    "ann_return": -0.29590000771096303,
    "ann_vol": 0.1626299755828798,
    "sharpe": -2.075292297872913,
    "max_drawdown": -0.3168355632755231,
    "hit_rate": 0.4114583333333333
  },
  "gross": {
    "days": 192,
    "total_return": 0.12381310498863662,
    "ann_return": 0.16556365318646815,
    "ann_vol": 0.16258978751131709,
    "sharpe": 1.0228507140075014,
    "max_drawdown": -0.09601976972702564,
    "hit_rate": 0.53125
  }
}
```

Signals chosen per block: {'mentions_z': 140, 'sent_change': 52}

Cost sensitivity (same trades, different cost per unit of turnover):

|   cost_bps |   ann_return |   sharpe |   max_drawdown |
|-----------:|-------------:|---------:|---------------:|
|          0 |      0.1656  |   1.023  |       -0.09602 |
|          2 |      0.05388 |   0.4031 |       -0.1436  |
|          5 |     -0.09398 |  -0.5264 |       -0.2132  |
|         10 |     -0.2959  |  -2.075  |       -0.3168  |
|         20 |     -0.5751  |  -5.172  |       -0.4886  |
|         50 |     -0.9072  | -14.45   |       -0.8376  |

Placebo (signal shuffled across tickers each day, 30 runs): real net Sharpe
-2.08 beats **97%** of placebo runs
(placebo median -4.14,
95th pct -2.35).

![equity](equity.png)

## 6. For comparison: each signal traded for the whole development period (hindsight, optimistic)

| signal           |   gross_ann_return |   gross_sharpe |   net_ann_return |   net_sharpe |   net_max_drawdown |
|:-----------------|-------------------:|---------------:|-----------------:|-------------:|-------------------:|
| sent_mean        |            0.3524  |         2.152  |          -0.183  |       -1.319 |            -0.2606 |
| sent_change      |            0.2011  |         1.547  |          -0.2731 |       -2.522 |            -0.2754 |
| mentions_z       |           -0.1335  |        -0.8141 |          -0.4769 |       -3.962 |            -0.5046 |
| attention_x_sent |            0.07362 |         0.4971 |          -0.3155 |       -2.104 |            -0.3388 |

## 7. Where the hindsight P&L came from

Attribution for the fixed `sent_mean` strategy above (gross, development period).
Total gross P&L 0.313; the best 10 of 252 days
contributed **78%** of it.

| side   |    pnl |
|:-------|-------:|
| long   | 0.1828 |
| short  | 0.1297 |

Top and bottom tickers:

| ticker   |      pnl |   days_held |   share_of_total |
|:---------|---------:|------------:|-----------------:|
| SMCI     |  0.08182 |         215 |          0.2618  |
| LCID     |  0.07811 |         153 |          0.2499  |
| AMD      |  0.06276 |         245 |          0.2008  |
| BA       |  0.04056 |         225 |          0.1298  |
| GME      |  0.04042 |         217 |          0.1293  |
| META     | -0.01351 |         236 |         -0.04324 |
| MU       | -0.01481 |         121 |         -0.0474  |
| SNAP     | -0.02123 |          77 |         -0.06792 |
| TSLA     | -0.02291 |         252 |         -0.0733  |
| NFLX     | -0.04307 |         189 |         -0.1378  |

Every fixed signal again **without GME, AMC**:

| signal           |   gross_ann_return |   gross_sharpe |   net_ann_return |   net_sharpe |
|:-----------------|-------------------:|---------------:|-----------------:|-------------:|
| sent_mean        |            0.1836  |        1.259   |          -0.2852 |       -2.294 |
| sent_change      |            0.2404  |        1.841   |          -0.2493 |       -2.307 |
| mentions_z       |           -0.00151 |        0.05831 |          -0.397  |       -3.577 |
| attention_x_sent |            0.1986  |        1.192   |          -0.2249 |       -1.479 |

## 8. Does Reddit add to market data? (model ladder)

Walk-forward ridge on daily ranks, refit every 20 days on the previous
60. `mean_ic` is the out-of-sample rank correlation of predictions with the
target. `ic_vs_M1` is the improvement over the market-only model on the same days, with
a Newey-West t-stat. Targets: `next_xret` market-adjusted next-day return;
`next_absret` size of tomorrow's move; `next_range` tomorrow's high-low range;
`next_abnvol` tomorrow's volume vs its 20-day norm.

| target      | model           |   days |   mean_ic |     t_nw |          p |    ic_vs_M1 |   t_vs_M1 |    p_vs_M1 |
|:------------|:----------------|-------:|----------:|---------:|-----------:|------------:|----------:|-----------:|
| next_xret   | M0 random       |    192 | -0.006012 |  -0.4448 | 0.657      | nan         | nan       | nan        |
| next_xret   | M1 market       |    192 |  0.03912  |   2.394  | 0.01761    | nan         | nan       | nan        |
| next_xret   | M2 +attention   |    192 |  0.03328  |   2.015  | 0.04531    |  -0.005835  |  -1.056   |   0.2923   |
| next_xret   | M3 +sentiment   |    192 |  0.04649  |   2.838  | 0.005027   |   0.007374  |   1.367   |   0.1731   |
| next_xret   | M4 +all Reddit  |    192 |  0.04281  |   2.748  | 0.006565   |   0.003698  |   0.5004  |   0.6174   |
| next_xret   | M5 +Wiki/Trends |    192 |  0.04261  |   2.798  | 0.005662   |   0.003497  |   0.45    |   0.6532   |
| next_absret | M0 random       |    192 |  0.01208  |   0.9732 | 0.3317     | nan         | nan       | nan        |
| next_absret | M1 market       |    192 |  0.4423   |  31.5    | 1.413e-77  | nan         | nan       | nan        |
| next_absret | M2 +attention   |    192 |  0.4413   |  31.58   | 9.763e-78  |  -0.000964  |  -0.584   |   0.5599   |
| next_absret | M3 +sentiment   |    192 |  0.4415   |  31.19   | 6.929e-77  |  -0.0008041 |  -0.7198  |   0.4725   |
| next_absret | M4 +all Reddit  |    192 |  0.4409   |  31.68   | 5.638e-78  |  -0.001342  |  -0.6784  |   0.4983   |
| next_absret | M5 +Wiki/Trends |    192 |  0.4393   |  31.54   | 1.169e-77  |  -0.002913  |  -1.311   |   0.1913   |
| next_range  | M0 random       |    192 |  0.009207 |   0.7204 | 0.4721     | nan         | nan       | nan        |
| next_range  | M1 market       |    192 |  0.7868   |  99.9    | 7.939e-167 | nan         | nan       | nan        |
| next_range  | M2 +attention   |    192 |  0.7878   | 101.5    | 3.719e-168 |   0.0009826 |   1.035   |   0.3018   |
| next_range  | M3 +sentiment   |    192 |  0.7865   |  99.36   | 2.177e-166 |  -0.0002642 |  -0.5256  |   0.5998   |
| next_range  | M4 +all Reddit  |    192 |  0.7868   | 100.6    | 2.313e-167 |  -6.952e-06 |  -0.00799 |   0.9936   |
| next_range  | M5 +Wiki/Trends |    192 |  0.7873   | 102.2    | 1.149e-168 |   0.0005423 |   0.4973  |   0.6195   |
| next_abnvol | M0 random       |    192 |  0.01562  |   1.123  | 0.2629     | nan         | nan       | nan        |
| next_abnvol | M1 market       |    192 |  0.501    |  29.43   | 6.91e-73   | nan         | nan       | nan        |
| next_abnvol | M2 +attention   |    192 |  0.5067   |  29.64   | 2.246e-73  |   0.005722  |   2.111   |   0.03603  |
| next_abnvol | M3 +sentiment   |    192 |  0.5015   |  29.3    | 1.397e-72  |   0.0004843 |   0.4624  |   0.6443   |
| next_abnvol | M4 +all Reddit  |    192 |  0.5054   |  29.72   | 1.447e-73  |   0.00435   |   1.424   |   0.156    |
| next_abnvol | M5 +Wiki/Trends |    192 |  0.5152   |  28.93   | 9.907e-72  |   0.01418   |   3.141   |   0.001952 |

## 9. Extreme-attention events

Event: `mentions_z >= 3` and at least 20 mentions, no repeat within 5 days.
33 events. Outcomes are event minus the same ticker's non-event average
(same prior-move bucket); 95% intervals from a bootstrap over calendar months.

| group      | outcome     |   n |   mean_abnormal |   ci_low |   ci_high | excludes_zero   |
|:-----------|:------------|----:|----------------:|---------:|----------:|:----------------|
| all events | fwd_xret_1  |  33 |       0.0007065 | -0.04324 |   0.05065 | False           |
| all events | fwd_xret_3  |  33 |      -0.01638   | -0.05585 |   0.03012 | False           |
| all events | fwd_xret_5  |  33 |      -0.01358   | -0.06252 |   0.04266 | False           |
| all events | fwd_xret_10 |  33 |      -0.009235  | -0.06498 |   0.04813 | False           |
| all events | fwd_xret_20 |  33 |      -0.008655  | -0.06547 |   0.057   | False           |
| all events | next_absret |  33 |       0.0668    |  0.03386 |   0.09707 | True            |
| all events | next_abnvol |  33 |       1.026     |  0.7946  |   1.217   | True            |

By prior 5-day move and tone (intervals only for groups with 10+ events across 4+ months):

| group                     | outcome     |   n |   mean_abnormal |   ci_low |   ci_high |   excludes_zero |
|:--------------------------|:------------|----:|----------------:|---------:|----------:|----------------:|
| prior up, tone positive   | fwd_xret_1  |   0 |       nan       |      nan |       nan |             nan |
| prior up, tone positive   | fwd_xret_5  |   0 |       nan       |      nan |       nan |             nan |
| prior up, tone positive   | fwd_xret_20 |   0 |       nan       |      nan |       nan |             nan |
| prior up, tone positive   | next_absret |   0 |       nan       |      nan |       nan |             nan |
| prior up, tone negative   | fwd_xret_1  |   1 |         0.02315 |      nan |       nan |             nan |
| prior up, tone negative   | fwd_xret_5  |   1 |         0.07887 |      nan |       nan |             nan |
| prior up, tone negative   | fwd_xret_20 |   1 |         0.04264 |      nan |       nan |             nan |
| prior up, tone negative   | next_absret |   1 |         0.01687 |      nan |       nan |             nan |
| prior flat, tone positive | fwd_xret_1  |   3 |         0.1117  |      nan |       nan |             nan |
| prior flat, tone positive | fwd_xret_5  |   3 |         0.1674  |      nan |       nan |             nan |
| prior flat, tone positive | fwd_xret_20 |   3 |         0.05748 |      nan |       nan |             nan |
| prior flat, tone positive | next_absret |   3 |         0.09916 |      nan |       nan |             nan |
| prior flat, tone negative | fwd_xret_1  |   8 |        -0.02559 |      nan |       nan |             nan |
| prior flat, tone negative | fwd_xret_5  |   8 |        -0.05834 |      nan |       nan |             nan |
| prior flat, tone negative | fwd_xret_20 |   8 |        -0.04552 |      nan |       nan |             nan |
| prior flat, tone negative | next_absret |   8 |         0.05826 |      nan |       nan |             nan |
| prior down, tone positive | fwd_xret_1  |   0 |       nan       |      nan |       nan |             nan |
| prior down, tone positive | fwd_xret_5  |   0 |       nan       |      nan |       nan |             nan |
| prior down, tone positive | fwd_xret_20 |   0 |       nan       |      nan |       nan |             nan |
| prior down, tone positive | next_absret |   0 |       nan       |      nan |       nan |             nan |
| prior down, tone negative | fwd_xret_1  |   3 |        -0.1172  |      nan |       nan |             nan |
| prior down, tone negative | fwd_xret_5  |   3 |        -0.1647  |      nan |       nan |             nan |
| prior down, tone negative | fwd_xret_20 |   3 |        -0.07825 |      nan |       nan |             nan |
| prior down, tone negative | next_absret |   3 |         0.09039 |      nan |       nan |             nan |

## 10. Locked hold-out

**Locked.** The 0 days from 2025-01-01 have not been looked at. Run once with `--final` when development is finished.
