# From a correlation to a trading strategy

This guide follows the pipeline in this repo step by step. For each step it says
what we do, why, and which mistake it protects you from. The synthetic reports in
`results/` are the running example, because there we know the right answer.

---

## Step 0. Ask a question a trade can answer

"Is Reddit sentiment correlated with stock price?" is the wrong question. Price
levels trend, sentiment trends, and two trending series correlate with each other
whether or not they're related (a *spurious regression*).

The tradable question is:

> If I know the sentiment **as of today's close**, can I predict the return from
> today's close to **tomorrow's close** better than chance, across many stocks,
> by enough to cover trading costs?

Every later step is a way of answering that honestly.

## Step 1. Get the timing right

`features.py: assign_trading_day`

A post at 3:59pm ET Monday can't really inform a trade at Monday's close. You
still have to fetch it, score it, decide, and get an order in, and orders to trade
at the close (market-on-close) are due around 3:50pm. So each post is assigned to
the first **information cutoff** after it was written: 30 minutes before the
close by default (`--cutoff-minutes`). The cutoff uses the real NYSE calendar,
including early closes such as 1pm the day after Thanksgiving. Weekend posts go to
Monday.

There's also a more conservative way to trade (`--execution next_open`): decide
after the close, buy at the next day's open, sell at that day's close. It misses
the overnight move but needs no rush.

This is the most common source of fake results. If you bucket posts by calendar
date instead, any after-hours post about a big after-hours move (earnings!) gets
credited with "predicting" a move it actually reacted to. The test
`test_trading_day_assignment_respects_close` pins this behaviour down.

The same rule applies to attention data from Wikipedia and Google Trends. They
report per UTC day, which ends at 7-8pm New York time, so a day's value counts
for the next trading day.

**Upvotes are a trap too.** Archived posts carry their score as of when they were
archived, which can be hours or days later. Weighting posts by upvotes would let
the backtest see popularity that didn't exist at decision time. `sent_weighted`
is still computed for reference but is never traded or tested.

The same rule applies to every rolling statistic: `mentions_z` compares today's
chatter with the *previous* 20 days, never including today
(`test_features_use_only_the_past`).

## Step 2. Build several candidate signals, up front

`features.py: daily_features`

| Signal | Meaning |
|---|---|
| `sent_mean` | average sentiment of today's mentions |
| `sent_weighted` | same, weighted by upvotes. **Reference only** (look-ahead, see step 1) |
| `sent_change` | today's sentiment minus the ticker's 5-day average (a *surprise* in mood) |
| `mentions_z` | how unusual today's mention count is for this ticker (abnormal attention) |
| `attention_x_sent` | loud *and* positive (or loud and negative) |
| `mentions` | raw mention count |

Each ticker is scored on the sentences that mention it, not the whole post.
"NVDA is overvalued, selling. Buying AMD instead." is bearish NVDA and bullish
AMD; scoring the whole post would give both the same mixed score.

Write the list down **before** looking at results. Every signal you try is
another lottery ticket (see step 4), and a list you keep adding to after peeking
at the results is how people fool themselves.

## Step 3. The trap: same-day vs next-day

Look at section 1 of [`results/synthetic_no_edge/report.md`](../results/synthetic_no_edge/report.md).
There is **no** predictive effect planted in that data, yet same-day sentiment and
same-day return have an information coefficient of about 0.27 with a t-stat over
25. That's because in the fake world, as in the real one, people cheer when the
stock goes up. **Price moves sentiment.**

A same-day correlation is real but useless: by the time you can measure the
sentiment, the return has happened. Only the next-day test (`target = next_ret`)
is about trading.

## Step 4. Test properly and correct for multiple comparisons

`analysis.py`

**Per-ticker tests.** For each ticker and each signal we compute the Spearman
(rank) correlation between signal today and return tomorrow. Ranks are used
because returns have fat tails and one crazy GME day shouldn't dominate.

With 30 tickers x 6 signals = 180 tests, about 9 will come out at p < 0.05 even
if nothing is going on. In the no-edge report, several do. So we adjust:

* **Bonferroni**: multiply each p-value by the number of tests. Very strict:
  controls the chance of *even one* false positive.
* **Benjamini-Hochberg (BH)**: controls the *false discovery rate*, the expected
  fraction of your "discoveries" that are flukes. Less strict, more useful when you
  expect a few real effects among many tests. Report the q-value; q < 0.05 means
  "among things this strong, at most ~5% are expected to be false".

In both synthetic runs nothing survives per-ticker correction, *even in the one
with a real effect*. A single stock over a year is too noisy to detect a small
effect. That leads to the more powerful test:

**Cross-sectional IC.** Each day, rank all tickers by signal and by tomorrow's
return, and correlate the ranks. That gives one number per day (the *information
coefficient*). Average it over days and t-test the average. This pools every
ticker into one test per signal, which is far more powerful, and it is
**exactly what a long/short strategy monetises**: if high-signal stocks
beat low-signal stocks on average, buying one group and shorting the other makes
money. In the edge report, `sent_mean` has a mean IC of 0.059 (t = 5.4).
An IC of 0.05 sounds tiny, but in finance it's a strong signal.

**Granger causality.** For each ticker: does adding yesterday's sentiment to a
model that already uses yesterday's return improve the forecast of today's
return? It's another angle on "does sentiment lead price, or follow it?". It's
also per-ticker, so the same power problem applies.

**Fama-MacBeth: sentiment beyond attention.** Busy stocks get talked about, so a
sentiment "effect" might just be an attention effect. Each day, regress the
ranks of tomorrow's returns on the ranks of several signals at once: Reddit
sentiment, Reddit mention volume, Wikipedia views and Google Trends. Average each
coefficient over days and t-test it. A significant `sent_mean` coefficient would
mean Reddit's *tone* adds something that plain attention doesn't.

## Step 5. Keep a hold-out and touch it once

`run.py --holdout 0.3`, `--final`

Every table in the report, backtest included, uses only the first 70% of days.
The last 30% is **locked**: the report doesn't show it until you run with
`--final`. In the edge run, `sent_mean` holds up there (IC 0.045, q = 0.03). In
the no-edge run, nothing does.

The rule that makes this work: **if you look at the hold-out, change something,
and look again, it's no longer a hold-out.** If you need to iterate, carve out a
new one from fresh data (for example, a later year).

## Step 6. Turn the signal into an explicit trading rule

`backtest.py: target_weights`

> At each close, rank the tickers with a signal. Buy the top 20%, short the bottom
> 20%, equal-weighted, half of capital on each side. Hold one day. Repeat.

Why long/short? It cancels out the market's overall direction, so what's left is
the part of returns the signal explains. Why equal-weight ranks? Robust to
outliers, and it matches the IC test.

## Step 7. Backtest walk-forward, with costs

`backtest.py: walk_forward_plan, run_rule`

**Walk-forward** means: use the previous 60 days to pick which candidate
signal (and which direction) to trade, trade it for the next 20 days, slide
forward, repeat. Training stops one day short of the first traded day (a
*purge*): the last training day's label is tomorrow's return, which isn't known
when you have to decide. The P&L you report is the stitched-together 20-day blocks, each
traded with a choice made only from the past. This is the honest version of
"I picked the best signal". The table in section 6 of the report shows the
dishonest version (every signal over the whole period, picked with hindsight)
for contrast.

Two details that make the simulation honest: a name whose next-day return is
missing (halt, delisting, bad data) stays in the book and is booked at zero,
because you couldn't have known in advance. And turnover is measured against
yesterday's positions *after* they drifted with yesterday's returns, since that's
what you'd actually have to trade.

**Costs.** Every day we pay `cost_bps` (default 10 bps = 0.10%) on the fraction of
the book we trade. This is the step that most often kills a strategy, and it does
here: the edge run's walk-forward is a **4.2 Sharpe before costs and 0.27 after**.
The average daily turnover is 1.4, meaning the strategy replaces most of its
positions every day: at 10 bps that's about 35% a year in costs. The report's
cost-sensitivity table shows the same trades at 0 to 50 bps. Typical fixes, all things to try next:

* smooth the signal (e.g. a 3-5 day average) so positions change slowly,
* rebalance weekly instead of daily,
* only trade when the signal crosses a threshold,
* trade only the most liquid names, where real costs are lower.

**Metrics to read:**

* **Sharpe ratio**: annualised average return / annualised volatility. Above 1
  after costs is good for a real strategy; above 3 in a backtest usually means a
  bug or look-ahead.
* **Max drawdown**: worst peak-to-trough loss. Ask whether you'd have held on.
* **Hit rate**: fraction of winning days. Long/short daily strategies often win
  only 51-55% of days.

## Step 8. Placebo test

`backtest.py: placebo_sharpes`

Run the exact same rule, same turnover and costs, but shuffle the signal across
tickers each day so it carries no information. Do it 30+ times. That's the
distribution of results from luck. If your real Sharpe isn't far in the right
tail, you have nothing. In the edge run, the real strategy beats every placebo;
in the no-edge run it beats 80%, which is not convincing.

## Step 9. Paper trade

A backtest is still a simulation. Before real money:

1. Run the pipeline every day after the close with live data (the official
   Reddit API, or a data vendor, since the archives lag by weeks).
2. Record the positions it *would* take, and the prices you could have got.
3. After a few months, compare realised paper P&L with what the backtest
   predicted for the same period. If they diverge, find out why before going live.

Most brokers (Alpaca, Interactive Brokers) offer free paper-trading accounts with
an API, which makes step 2 easy to automate.

## What 2024 real data said

Nothing survived. No Reddit signal, and neither Wikipedia views nor Google
Trends, predicted next-day returns for these 30 large, liquid tickers, in the
development period or the hold-out. Holding attention fixed, Reddit sentiment
added nothing.

One lesson worth keeping: an early version of the pipeline found `sent_mean`
"nearly significant" (p = 0.017). Scoring each ticker on its own sentences and
moving posts from the last 30 minutes before the close to the next day made it
vanish (p = 0.82). **A result that depends on details like that was never
real.** Checking robustness to reasonable changes is a test in its own right.

Step 10's tests (below) then showed that market data alone predicts the size of
tomorrow's move well and Reddit adds nothing to it. Reddit attention does add a
little to predicting tomorrow's trading volume, which is real but small.

## Step 10. Ask whether it beats what the market already tells you

`models.py`, `events.py`

A Reddit signal that "predicts" something is only useful if price and volume
data didn't already predict it. A stock that just jumped 15% on huge volume is
both talked about *and* likely to stay volatile. So the real test is a ladder of
otherwise identical models:

1. M0: random predictions (the floor).
2. M1: market data only (past returns, volatility, volume, range).
3. M2-M5: M1 plus Reddit attention, sentiment, both, then Wikipedia and Trends.

Each is a walk-forward ridge regression on daily ranks. The number that matters
is `ic_vs_M1`: how much better the model with Reddit is than M1 on the same days.

The same ladder works for targets other than direction: tomorrow's absolute
return, its high-low range, and its abnormal volume. Retail attention may say
more about *how much* a stock will move or trade than about which way.

An **event study** looks only at extreme days (here: abnormal mentions of 3+
standard deviations and 20+ mentions) and follows the stock for 1 to 20 days.
Events cluster in time, so confidence intervals come from resampling whole
months, and small groups get no interval at all.

Finally, **attribute the P&L**. If most of a backtest's profit came from ten days
or one ticker, you have an anecdote, not a strategy.

## What the research generally finds

So you know what to expect from real data:

* Effects are mostly **attention**, not tone: abnormal mention volume predicts a
  short-term rise (retail buying pressure), often followed by a reversal.
* They fade within **one or two days**.
* They're strongest in **small, volatile, retail-heavy stocks**, which are
  exactly the ones that are expensive to trade and hard to short.
* Sarcasm and memes make text sentiment noisy; aggregating many posts helps.

A null result on real data is a perfectly good outcome. It means the pipeline
protected you from a strategy that would have lost money.
