# Results: `reddit_2022_2024_dev_moc`

Source: **arctic**. Scorer: **vader**.
Execution: **moc** (order in before today's close, exit at tomorrow's close); posts count only if written
30 minutes before that day's close
(NYSE calendar, early closes included).
755,419 posts/comments, 128,380 ticker mentions, 30 tickers,
753 trading days. The whole period is development data (no hold-out).

All sections except the last use the development period only.

## 1. The trap: same-day vs next-day

Same-day information coefficient (sentiment today vs return today). This is
usually large, because **price moves sentiment**. It is not tradable.

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |         p |   pct_days_positive |      q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|----------:|--------------------:|----------:|
| sent_mean        | ret      |    753 |   0.03041 |   0.2274 |    3.671 | 0.000259  |              0.5777 | 0.0006474 |
| sent_change      | ret      |    751 |   0.02223 |   0.2381 |    2.558 | 0.01072   |              0.5206 | 0.01787   |
| mentions_z       | ret      |    752 |   0.01004 |   0.2115 |    1.302 | 0.1933    |              0.5106 | 0.1933    |
| attention_x_sent | ret      |    752 |   0.03068 |   0.2073 |    4.059 | 5.442e-05 |              0.5598 | 0.0002721 |
| mentions         | ret      |    753 |   0.01668 |   0.2126 |    2.153 | 0.0316    |              0.5392 | 0.0395    |

Next-day IC (signal today vs the return a position opened today earns). This is what matters.

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |      p |   pct_days_positive |   q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|-------:|--------------------:|-------:|
| sent_mean        | next_ret |    753 |  0.008844 |   0.2329 |   1.042  | 0.2978 |              0.506  | 0.6685 |
| sent_change      | next_ret |    751 |  0.001808 |   0.2424 |   0.2044 | 0.8381 |              0.4887 | 0.8381 |
| mentions_z       | next_ret |    752 |  0.004533 |   0.2002 |   0.621  | 0.5348 |              0.4973 | 0.6685 |
| attention_x_sent | next_ret |    752 |  0.00757  |   0.1969 |   1.055  | 0.292  |              0.5253 | 0.6685 |
| mentions         | next_ret |    753 |  0.005892 |   0.21   |   0.77   | 0.4415 |              0.5312 | 0.6685 |

## 2. Per-ticker tests and multiple comparisons

148 (ticker, signal) tests. **13** have raw p < 0.05
(about 7.4 would by pure chance). After Benjamini-Hochberg
correction, **0** survive at q < 0.05.

| ticker   | signal           |   n |      rho |         p |    q_bh |   p_bonferroni |
|:---------|:-----------------|----:|---------:|----------:|--------:|---------------:|
| BA       | attention_x_sent | 750 |  0.1275  | 0.0004639 | 0.06865 |        0.06865 |
| AMC      | mentions         | 753 | -0.09567 | 0.008617  | 0.3954  |        1       |
| SPY      | mentions_z       | 752 | -0.09467 | 0.009388  | 0.3954  |        1       |
| BA       | sent_mean        | 413 |  0.1255  | 0.01069   | 0.3954  |        1       |
| SPY      | attention_x_sent | 752 | -0.0855  | 0.01903   | 0.4351  |        1       |
| PLTR     | sent_mean        | 574 |  0.09441 | 0.0237    | 0.4351  |        1       |
| UBER     | sent_mean        | 196 |  0.1594  | 0.02568   | 0.4351  |        1       |
| AMC      | mentions_z       | 752 | -0.08108 | 0.0262    | 0.4351  |        1       |
| GME      | mentions         | 753 | -0.08088 | 0.02646   | 0.4351  |        1       |
| PLTR     | attention_x_sent | 752 |  0.07709 | 0.03455   | 0.4835  |        1       |
| UBER     | attention_x_sent | 732 |  0.07696 | 0.03736   | 0.4835  |        1       |
| NVDA     | sent_mean        | 728 | -0.07644 | 0.0392    | 0.4835  |        1       |
| SPY      | mentions         | 753 | -0.07323 | 0.04456   | 0.5073  |        1       |
| RIVN     | sent_change      | 526 | -0.08433 | 0.05325   | 0.5629  |        1       |
| RIVN     | sent_mean        | 553 | -0.07744 | 0.06881   | 0.6607  |        1       |

## 3. Granger causality for `sent_mean` (best development-period signal)

| ticker   | signal    |   n |   min_p |   q_bh |
|:---------|:----------|----:|--------:|-------:|
| UBER     | sent_mean | 753 | 0.02727 | 0.4453 |
| NVDA     | sent_mean | 753 | 0.02969 | 0.4453 |
| BA       | sent_mean | 753 | 0.06903 | 0.6903 |
| NIO      | sent_mean | 753 | 0.1384  | 0.7892 |
| PLTR     | sent_mean | 753 | 0.167   | 0.7892 |
| F        | sent_mean | 753 | 0.1902  | 0.7892 |
| QQQ      | sent_mean | 753 | 0.1943  | 0.7892 |
| TSLA     | sent_mean | 753 | 0.2105  | 0.7892 |
| RIVN     | sent_mean | 753 | 0.308   | 1      |
| AAPL     | sent_mean | 753 | 0.7511  | 1      |

## 4. Does Reddit sentiment add anything beyond attention?

Daily cross-sectional regression of tomorrow's return rank on all of these at
once (Fama-MacBeth). Each coefficient is that signal's effect *holding the others
fixed*. If `sent_mean` stays significant next to the attention measures, Reddit
tone carries information that plain attention doesn't.

| signal     |   days |   mean_coef |   t_stat |      p |
|:-----------|-------:|------------:|---------:|-------:|
| sent_mean  |    752 |    0.009532 |   1.129  | 0.2592 |
| mentions_z |    752 |    0.003224 |   0.4359 | 0.663  |

## 5. Walk-forward backtest

Long top 20% / short bottom 20%, daily rebalance,
10 bps cost per unit turnover, train 60 days (purged 1 day) / trade 20 days.
Average daily turnover: 1.54 (1.0 = replacing half the book every day).

```
{
  "net": {
    "days": 693,
    "total_return": -0.6540110702926224,
    "ann_return": -0.3201920239886785,
    "ann_vol": 0.21126946937746835,
    "sharpe": -1.7227076459047423,
    "max_drawdown": -0.6878367682289083,
    "hit_rate": 0.4199134199134199
  },
  "gross": {
    "days": 693,
    "total_return": 0.005903002066363738,
    "ann_return": 0.0021425274339785805,
    "ann_vol": 0.21107888328253105,
    "sharpe": 0.11255055539203306,
    "max_drawdown": -0.257437389491194,
    "hit_rate": 0.48917748917748916
  }
}
```

Signals chosen per block: {'mentions_z': 260, 'sent_mean': 240, 'sent_change': 113, 'attention_x_sent': 80}

Cost sensitivity (same trades, different cost per unit of turnover):

|   cost_bps |   ann_return |   sharpe |   max_drawdown |
|-----------:|-------------:|---------:|---------------:|
|          0 |     0.002143 |   0.1126 |        -0.2574 |
|          2 |    -0.07265  |  -0.2548 |        -0.3613 |
|          5 |    -0.1745   |  -0.8055 |        -0.4916 |
|         10 |    -0.3202   |  -1.723  |        -0.6878 |
|         20 |    -0.5391   |  -3.553  |        -0.8864 |
|         50 |    -0.8569   |  -8.989  |        -0.9952 |

Placebo (signal shuffled across tickers each day, 30 runs): real net Sharpe
-1.72 beats **90%** of placebo runs
(placebo median -2.41,
95th pct -1.60).

![equity](equity.png)

## 6. For comparison: each signal traded for the whole development period (hindsight, optimistic)

| signal           |   gross_ann_return |   gross_sharpe |   net_ann_return |   net_sharpe |   net_max_drawdown |
|:-----------------|-------------------:|---------------:|-----------------:|-------------:|-------------------:|
| sent_mean        |            0.165   |         0.9579 |         -0.2322  |      -1.419  |            -0.5854 |
| sent_change      |            0.03281 |         0.2662 |         -0.3205  |      -1.97   |            -0.7242 |
| mentions_z       |           -0.05995 |        -0.2661 |         -0.334   |      -2.237  |            -0.7302 |
| attention_x_sent |            0.4906  |         1.602  |          0.04212 |       0.2841 |            -0.2891 |

## 7. Where the hindsight P&L came from

Attribution for the fixed `attention_x_sent` strategy above (gross, development period).
Total gross P&L 1.301; the best 10 of 752 days
contributed **60%** of it.

| side   |    pnl |
|:-------|-------:|
| long   | 0.5697 |
| short  | 0.7312 |

Top and bottom tickers:

| ticker   |      pnl |   days_held |   share_of_total |
|:---------|---------:|------------:|-----------------:|
| GME      |  0.2964  |         752 |          0.2278  |
| META     |  0.2554  |         752 |          0.1963  |
| PLTR     |  0.2057  |         752 |          0.1581  |
| BA       |  0.2011  |         750 |          0.1545  |
| COIN     |  0.1572  |         752 |          0.1208  |
| ARM      | -0.03889 |         291 |         -0.02989 |
| PYPL     | -0.04289 |         752 |         -0.03297 |
| SMCI     | -0.05452 |         574 |         -0.04191 |
| AMC      | -0.07331 |         752 |         -0.05635 |
| TSLA     | -0.09735 |         752 |         -0.07483 |

Every fixed signal again **without GME, AMC**:

| signal           |   gross_ann_return |   gross_sharpe |   net_ann_return |   net_sharpe |
|:-----------------|-------------------:|---------------:|-----------------:|-------------:|
| sent_mean        |            0.1787  |         1.045  |        -0.2229   |     -1.387   |
| sent_change      |            0.00664 |         0.1301 |        -0.3401   |     -2.082   |
| mentions_z       |            0.1034  |         0.6748 |        -0.2233   |     -1.439   |
| attention_x_sent |            0.4201  |         1.617  |        -0.003658 |      0.09891 |

## 8. Does Reddit add to market data? (model ladder)

Walk-forward ridge on daily ranks, refit every 20 days on the previous
60. `mean_ic` is the out-of-sample rank correlation of predictions with the
target. `ic_vs_M1` is the improvement over the market-only model on the same days, with
a Newey-West t-stat. Targets: `next_xret` market-adjusted next-day return;
`next_absret` size of tomorrow's move; `next_range` tomorrow's high-low range;
`next_abnvol` tomorrow's volume vs its 20-day norm.

| target      | model          |   days |   mean_ic |     t_nw |          p |    ic_vs_M1 |   t_vs_M1 |    p_vs_M1 |
|:------------|:---------------|-------:|----------:|---------:|-----------:|------------:|----------:|-----------:|
| next_xret   | M0 random      |    693 | -0.0034   |  -0.5027 | 0.6153     | nan         | nan       | nan        |
| next_xret   | M1 market      |    693 |  0.01293  |   1.307  | 0.1918     | nan         | nan       | nan        |
| next_xret   | M2 +attention  |    693 |  0.01509  |   1.534  | 0.1255     |   0.002157  |   0.6658  |   0.5058   |
| next_xret   | M3 +sentiment  |    693 |  0.01041  |   1.09   | 0.2761     |  -0.00252   |  -0.6772  |   0.4985   |
| next_xret   | M4 +all Reddit |    693 |  0.01255  |   1.329  | 0.1844     |  -0.0003827 |  -0.08536 |   0.932    |
| next_absret | M0 random      |    693 | -0.009849 |  -1.278  | 0.2017     | nan         | nan       | nan        |
| next_absret | M1 market      |    693 |  0.409    |  45.14   | 2.248e-208 | nan         | nan       | nan        |
| next_absret | M2 +attention  |    693 |  0.4093   |  45.48   | 4.164e-210 |   0.0002978 |   0.3741  |   0.7085   |
| next_absret | M3 +sentiment  |    693 |  0.4093   |  45.42   | 8.313e-210 |   0.0003046 |   0.4189  |   0.6755   |
| next_absret | M4 +all Reddit |    693 |  0.4081   |  45.87   | 5.073e-212 |  -0.0009135 |  -0.9096  |   0.3634   |
| next_range  | M0 random      |    693 | -0.00274  |  -0.3836 | 0.7014     | nan         | nan       | nan        |
| next_range  | M1 market      |    693 |  0.7766   | 168.1    | 0          | nan         | nan       | nan        |
| next_range  | M2 +attention  |    693 |  0.7778   | 169.7    | 0          |   0.001228  |   2.686   |   0.00741  |
| next_range  | M3 +sentiment  |    693 |  0.7768   | 167.5    | 0          |   0.0002402 |   0.8426  |   0.3997   |
| next_range  | M4 +all Reddit |    693 |  0.7772   | 170.7    | 0          |   0.0005954 |   1.245   |   0.2134   |
| next_abnvol | M0 random      |    693 | -0.005079 |  -0.71   | 0.478      | nan         | nan       | nan        |
| next_abnvol | M1 market      |    693 |  0.5104   |  55.52   | 3.935e-257 | nan         | nan       | nan        |
| next_abnvol | M2 +attention  |    693 |  0.5115   |  55.52   | 4.157e-257 |   0.001115  |   1.028   |   0.3044   |
| next_abnvol | M3 +sentiment  |    693 |  0.5088   |  55.21   | 9.16e-256  |  -0.001583  |  -2.953   |   0.003254 |
| next_abnvol | M4 +all Reddit |    693 |  0.5091   |  54.65   | 3.028e-253 |  -0.001295  |  -1.07    |   0.2852   |

## 9. Extreme-attention events

Event: `mentions_z >= 3` and at least 20 mentions, no repeat within 5 days.
86 events. Outcomes are event minus the same ticker's non-event average
(same prior-move bucket); 95% intervals from a bootstrap over calendar months.

| group      | outcome     |   n |   mean_abnormal |    ci_low |   ci_high | excludes_zero   |
|:-----------|:------------|----:|----------------:|----------:|----------:|:----------------|
| all events | fwd_xret_1  |  86 |        0.005082 | -0.01183  |  0.02588  | False           |
| all events | fwd_xret_3  |  86 |       -0.004745 | -0.02317  |  0.01765  | False           |
| all events | fwd_xret_5  |  86 |       -0.01501  | -0.03913  |  0.008441 | False           |
| all events | fwd_xret_10 |  86 |       -0.01883  | -0.04699  |  0.009199 | False           |
| all events | fwd_xret_20 |  86 |       -0.02762  | -0.05964  |  0.007717 | False           |
| all events | next_absret |  86 |        0.02016  |  0.003562 |  0.0451   | True            |
| all events | next_abnvol |  86 |        0.599    |  0.4426   |  0.7572   | True            |

By prior 5-day move and tone (intervals only for groups with 10+ events across 4+ months):

| group                     | outcome     |   n |   mean_abnormal |     ci_low |    ci_high |   excludes_zero |
|:--------------------------|:------------|----:|----------------:|-----------:|-----------:|----------------:|
| prior up, tone positive   | fwd_xret_1  |   6 |      -0.01023   | nan        | nan        |             nan |
| prior up, tone positive   | fwd_xret_5  |   6 |      -0.03745   | nan        | nan        |             nan |
| prior up, tone positive   | fwd_xret_20 |   6 |       0.01901   | nan        | nan        |             nan |
| prior up, tone positive   | next_absret |   6 |       0.007391  | nan        | nan        |             nan |
| prior up, tone negative   | fwd_xret_1  |   2 |       0.02375   | nan        | nan        |             nan |
| prior up, tone negative   | fwd_xret_5  |   2 |       0.02274   | nan        | nan        |             nan |
| prior up, tone negative   | fwd_xret_20 |   2 |       0.02391   | nan        | nan        |             nan |
| prior up, tone negative   | next_absret |   2 |       0.01217   | nan        | nan        |             nan |
| prior flat, tone positive | fwd_xret_1  |   6 |       0.0221    | nan        | nan        |             nan |
| prior flat, tone positive | fwd_xret_5  |   6 |       0.0516    | nan        | nan        |             nan |
| prior flat, tone positive | fwd_xret_20 |   6 |       0.009349  | nan        | nan        |             nan |
| prior flat, tone positive | next_absret |   6 |       0.02122   | nan        | nan        |             nan |
| prior flat, tone negative | fwd_xret_1  |   5 |       0.0002572 | nan        | nan        |             nan |
| prior flat, tone negative | fwd_xret_5  |   5 |      -0.008245  | nan        | nan        |             nan |
| prior flat, tone negative | fwd_xret_20 |   5 |      -0.02215   | nan        | nan        |             nan |
| prior flat, tone negative | next_absret |   5 |      -0.004215  | nan        | nan        |             nan |
| prior down, tone positive | fwd_xret_1  |   0 |     nan         | nan        | nan        |             nan |
| prior down, tone positive | fwd_xret_5  |   0 |     nan         | nan        | nan        |             nan |
| prior down, tone positive | fwd_xret_20 |   0 |     nan         | nan        | nan        |             nan |
| prior down, tone positive | next_absret |   0 |     nan         | nan        | nan        |             nan |
| prior down, tone negative | fwd_xret_1  |  10 |      -0.01106   |  -0.03221  |   0.009802 |               0 |
| prior down, tone negative | fwd_xret_5  |  10 |      -0.04688   |  -0.1485   |   0.05423  |               0 |
| prior down, tone negative | fwd_xret_20 |  10 |       0.01376   |  -0.05423  |   0.08397  |               0 |
| prior down, tone negative | next_absret |  10 |       0.013     |  -0.002002 |   0.02547  |               0 |

## 10. Locked hold-out

**Locked.** The 0 days from 2025-01-01 have not been looked at. Run once with `--final` when development is finished.
