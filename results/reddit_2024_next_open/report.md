# Results: `reddit_2024_next_open`

Source: **arctic**. Scorer: **vader**.
Execution: **next_open** (buy at tomorrow's open, sell at tomorrow's close); posts count for a day only if written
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
| sent_mean        | next_ret |    176 | -0.004525 |   0.2317 | -0.2591  | 0.7959 |              0.5    | 0.9293 |
| sent_change      | next_ret |    174 | -0.00155  |   0.23   | -0.08891 | 0.9293 |              0.5057 | 0.9293 |
| mentions_z       | next_ret |    171 | -0.01949  |   0.2131 | -1.196   | 0.2335 |              0.5029 | 0.9293 |
| attention_x_sent | next_ret |    171 | -0.01614  |   0.1993 | -1.059   | 0.2912 |              0.4854 | 0.9293 |
| mentions         | next_ret |    176 |  0.002031 |   0.2091 |  0.1289  | 0.8976 |              0.5455 | 0.9293 |
| wiki_z           | next_ret |    171 |  0.01279  |   0.219  |  0.7636  | 0.4462 |              0.5263 | 0.9293 |
| trends_z         | next_ret |    171 |  0.002615 |   0.2187 |  0.1563  | 0.876  |              0.5439 | 0.9293 |

## 2. Per-ticker tests and multiple comparisons

207 (ticker, signal) tests. **10** have raw p < 0.05
(about 10.4 would by pure chance). After Benjamini-Hochberg
correction, **0** survive at q < 0.05.

| ticker   | signal           |   n |     rho |        p |   q_bh |   p_bonferroni |
|:---------|:-----------------|----:|--------:|---------:|-------:|---------------:|
| NFLX     | sent_mean        | 145 | -0.2195 | 0.007995 | 0.8988 |              1 |
| AAPL     | sent_mean        | 176 | -0.1774 | 0.01848  | 0.8988 |              1 |
| NFLX     | trends_z         | 171 | -0.168  | 0.02805  | 0.8988 |              1 |
| AAPL     | sent_change      | 174 | -0.1646 | 0.02999  | 0.8988 |              1 |
| GOOGL    | sent_mean        | 176 | -0.1635 | 0.03015  | 0.8988 |              1 |
| AMC      | attention_x_sent | 171 | -0.16   | 0.03659  | 0.8988 |              1 |
| QQQ      | trends_z         | 171 | -0.1584 | 0.03855  | 0.8988 |              1 |
| AMC      | trends_z         | 171 | -0.1559 | 0.04171  | 0.8988 |              1 |
| SNAP     | attention_x_sent | 171 | -0.1559 | 0.04174  | 0.8988 |              1 |
| NIO      | attention_x_sent | 171 |  0.1546 | 0.04342  | 0.8988 |              1 |
| SNAP     | sent_change      |  40 | -0.3071 | 0.05389  | 0.9864 |              1 |
| RIVN     | sent_change      | 146 | -0.1512 | 0.06842  | 0.9864 |              1 |
| BABA     | mentions_z       | 171 |  0.1386 | 0.07053  | 0.9864 |              1 |
| NIO      | sent_change      |  93 |  0.1848 | 0.07621  | 0.9864 |              1 |
| SNAP     | sent_mean        |  61 | -0.2183 | 0.09103  | 0.9864 |              1 |

## 3. Granger causality for `mentions_z` (best development-period signal)

| ticker   | signal     |   n |   min_p |   q_bh |
|:---------|:-----------|----:|--------:|-------:|
| SNAP     | mentions_z | 175 | 0.01178 | 0.3533 |
| ARM      | mentions_z | 175 | 0.07104 | 0.7443 |
| PLTR     | mentions_z | 175 | 0.08429 | 0.7443 |
| SPY      | mentions_z | 175 | 0.09924 | 0.7443 |
| NVDA     | mentions_z | 175 | 0.1505  | 0.9029 |
| SOFI     | mentions_z | 175 | 0.3417  | 1      |
| TSLA     | mentions_z | 175 | 0.3539  | 1      |
| AMC      | mentions_z | 175 | 0.3545  | 1      |
| BABA     | mentions_z | 175 | 0.4177  | 1      |
| UBER     | mentions_z | 175 | 0.4695  | 1      |

## 4. Does Reddit sentiment add anything beyond attention?

Daily cross-sectional regression of tomorrow's return rank on all of these at
once (Fama-MacBeth). Each coefficient is that signal's effect *holding the others
fixed*. If `sent_mean` stays significant next to the attention measures, Reddit
tone carries information that plain attention doesn't.

| signal     |   days |   mean_coef |   t_stat |      p |
|:-----------|-------:|------------:|---------:|-------:|
| sent_mean  |    171 |   -0.003494 |  -0.1931 | 0.8471 |
| mentions_z |    171 |   -0.01385  |  -0.8097 | 0.4193 |
| wiki_z     |    171 |    0.02076  |   1.229  | 0.2208 |
| trends_z   |    171 |    0.003053 |   0.1779 | 0.859  |

## 5. Walk-forward backtest

Long top 20% / short bottom 20%, daily rebalance,
10 bps cost per unit turnover, train 60 days (purged 1 day) / trade 20 days.
Average daily turnover: 1.40 (1.0 = replacing half the book every day).

```
{
  "net": {
    "days": 116,
    "total_return": 0.005838245413751331,
    "ann_return": 0.012726506250974046,
    "ann_vol": 0.2002826847372435,
    "sharpe": 0.1611565859157746,
    "max_drawdown": -0.13662694779765472,
    "hit_rate": 0.4051724137931034
  },
  "gross": {
    "days": 116,
    "total_return": 0.18283364260881907,
    "ann_return": 0.44019196322451815,
    "ann_vol": 0.2003649371079615,
    "sharpe": 1.9197831551991082,
    "max_drawdown": -0.07163599585704916,
    "hit_rate": 0.49137931034482757
  }
}
```

Signals chosen per block: {'mentions_z': 80, 'attention_x_sent': 36}

Cost sensitivity (same trades, different cost per unit of turnover):

|   cost_bps |   ann_return |   sharpe |   max_drawdown |
|-----------:|-------------:|---------:|---------------:|
|          0 |      0.4402  |   1.92   |       -0.07164 |
|          2 |      0.3423  |   1.568  |       -0.07426 |
|          5 |      0.2078  |   1.041  |       -0.0908  |
|         10 |      0.01273 |   0.1612 |       -0.1366  |
|         20 |     -0.2882  |  -1.598  |       -0.2268  |
|         50 |     -0.7537  |  -6.843  |       -0.4839  |

Placebo (signal shuffled across tickers each day, 30 runs): real net Sharpe
0.16 beats **100%** of placebo runs
(placebo median -2.57,
95th pct -0.95).

![equity](equity.png)

## 6. For comparison: each signal traded for the whole development period (hindsight, optimistic)

| signal           |   gross_ann_return |   gross_sharpe |   net_ann_return |   net_sharpe |   net_max_drawdown |
|:-----------------|-------------------:|---------------:|-----------------:|-------------:|-------------------:|
| sent_mean        |            0.06284 |         0.4769 |          -0.2959 |       -2.235 |            -0.264  |
| sent_change      |            0.0957  |         0.6451 |          -0.2708 |       -1.87  |            -0.2521 |
| mentions_z       |           -0.2366  |        -1.439  |          -0.4513 |       -3.296 |            -0.3884 |
| attention_x_sent |            0.03768 |         0.2879 |          -0.2632 |       -1.472 |            -0.2507 |

## 7. Locked hold-out

Evaluated once with `--final`. Everything above was decided without it.

Next-day IC on the hold-out:

| signal           | target   |   days |   mean_ic |   ic_std |   t_stat |      p |   pct_days_positive |   q_bh |
|:-----------------|:---------|-------:|----------:|---------:|---------:|-------:|--------------------:|-------:|
| sent_mean        | next_ret |     76 |  0.006734 |   0.2304 |   0.2548 | 0.7996 |              0.4605 | 0.7996 |
| sent_change      | next_ret |     76 |  0.02564  |   0.2514 |   0.8893 | 0.3767 |              0.5    | 0.7996 |
| mentions_z       | next_ret |     76 |  0.01323  |   0.2269 |   0.5081 | 0.6129 |              0.5658 | 0.7996 |
| attention_x_sent | next_ret |     76 |  0.01514  |   0.1954 |   0.6754 | 0.5015 |              0.5395 | 0.7996 |
| mentions         | next_ret |     76 |  0.01698  |   0.2181 |   0.6787 | 0.4994 |              0.5132 | 0.7996 |
| wiki_z           | next_ret |     76 |  0.0148   |   0.1989 |   0.6488 | 0.5185 |              0.5789 | 0.7996 |
| trends_z         | next_ret |     76 | -0.009418 |   0.2032 |  -0.4041 | 0.6873 |              0.5    | 0.7996 |

Sentiment vs attention on the hold-out (Fama-MacBeth):

| signal     |   days |   mean_coef |   t_stat |      p |
|:-----------|-------:|------------:|---------:|-------:|
| sent_mean  |     76 |    0.01437  |   0.5358 | 0.5937 |
| mentions_z |     76 |    0.006686 |   0.2425 | 0.8091 |
| wiki_z     |     76 |    0.021    |   0.8765 | 0.3836 |
| trends_z   |     76 |   -0.01214  |  -0.5055 | 0.6147 |

Walk-forward backtest on the hold-out days:

```
{
  "net": {
    "days": 76,
    "total_return": -0.1602619011477583,
    "ann_return": -0.4396272587599426,
    "ann_vol": 0.1400793573307491,
    "sharpe": -4.060280921468526,
    "max_drawdown": -0.16430869498003153,
    "hit_rate": 0.40789473684210525
  },
  "gross": {
    "days": 76,
    "total_return": -0.06704745182878813,
    "ann_return": -0.20556086388093142,
    "ann_vol": 0.14007884025004863,
    "sharpe": -1.5726939285181638,
    "max_drawdown": -0.1240812635944415,
    "hit_rate": 0.4868421052631579
  }
}
```

