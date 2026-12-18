"""Run the whole pipeline end to end.

    python -m redsent.run --source synthetic                 # offline demo, ~1 minute
    python -m redsent.run --source arctic --start 2024-01-01 --end 2024-07-01
    python -m redsent.run --source dump --dump-files RS_2024-01.zst RS_2024-02.zst ...

Writes everything to results/<name>/ including report.md.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import analysis, backtest
from .config import DEFAULT_SUBREDDITS, DEFAULT_TICKERS, BacktestConfig
from .events import event_study
from .features import assign_trading_day, daily_features, explode_mentions
from .market import VOL_TARGETS, market_panel
from .models import run_ladder
from .prices import fetch_prices, to_returns
from .sentiment import get_scorer
from .tickers import TickerTagger


def build_panel(posts: pd.DataFrame, prices: dict, tickers: list[str], scorer_name: str,
                execution: str = "moc", cutoff_minutes: int = 30):
    close = prices["close"]
    tagger = TickerTagger(tickers)
    print(f"[2/6] tagging tickers in {len(posts):,} posts/comments ...")
    m = explode_mentions(posts, tagger)
    print(f"      {len(m):,} ticker mentions")
    print(f"[3/6] scoring sentiment with {scorer_name} ...")
    m["sentiment"] = get_scorer(scorer_name).score(m["text"].tolist())
    m["date"] = assign_trading_day(m["created_utc"], close.index, cutoff_minutes, execution)
    feats = daily_features(m, close.index, tickers)
    feats["mentions_log"] = np.log1p(feats["mentions"])
    rets = to_returns(close, prices.get("open"), execution)
    panel = feats.merge(rets, on=["date", "ticker"], how="left")
    if all(k in prices for k in ("high", "low", "volume")):
        panel = panel.merge(market_panel(prices), on=["date", "ticker"], how="left")
    # Market-adjusted next-day return: minus SPY's return over the same holding
    # period (or the average ticker's, if SPY isn't in the universe).
    bench = (panel.loc[panel["ticker"] == "SPY"].set_index("date")["next_ret"]
             if "SPY" in tickers else panel.groupby("date")["next_ret"].mean())
    panel["next_xret"] = panel["next_ret"] - panel["date"].map(bench)
    return panel, m


def fmt(df: pd.DataFrame, n: int | None = None) -> str:
    if df is None or df.empty:
        return "_(none)_"
    d = df.head(n) if n else df
    return d.to_markdown(index=False, floatfmt=".4g")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", choices=["synthetic", "arctic", "dump"], default="synthetic")
    ap.add_argument("--subreddits", nargs="+", default=DEFAULT_SUBREDDITS)
    ap.add_argument("--tickers", nargs="+", default=DEFAULT_TICKERS)
    ap.add_argument("--start", default="2024-01-01")
    ap.add_argument("--end", default="2025-01-01")
    ap.add_argument("--comments", action="store_true", help="also pull comments (much more data)")
    ap.add_argument("--dump-files", nargs="*", default=[])
    ap.add_argument("--scorer", choices=["vader", "finbert"], default="vader")
    ap.add_argument("--execution", choices=["moc", "next_open"], default="moc",
                    help="moc: trade at today's close; next_open: buy tomorrow's open, sell its close")
    ap.add_argument("--cutoff-minutes", type=int, default=30,
                    help="posts must be this many minutes before the close to count for that day")
    ap.add_argument("--attention", nargs="*", default=[], choices=["wiki", "trends"],
                    help="add non-Reddit attention signals (real data only)")
    ap.add_argument("--edge", type=float, default=0.003, help="synthetic only: planted effect size")
    ap.add_argument("--days", type=int, default=400, help="synthetic only: number of trading days")
    ap.add_argument("--holdout", type=float, default=0.3, help="fraction of days locked away for the final check")
    ap.add_argument("--final", action="store_true",
                    help="unlock the hold-out and evaluate on it. Do this ONCE, when you're done developing.")
    ap.add_argument("--cost-bps", type=float, default=10.0)
    ap.add_argument("--train-days", type=int, default=60)
    ap.add_argument("--test-days", type=int, default=20)
    ap.add_argument("--placebos", type=int, default=30)
    ap.add_argument("--name", default=None)
    ap.add_argument("--data-dir", default="data")
    args = ap.parse_args(argv)

    name = args.name or args.source
    out = Path("results") / name
    out.mkdir(parents=True, exist_ok=True)
    cache = Path(args.data_dir)

    # ---- 1. data ---------------------------------------------------------
    print(f"[1/6] loading data from {args.source} ...")
    if args.source == "synthetic":
        from .synthetic import make_synthetic
        posts, prices = make_synthetic(args.tickers, start=args.start, days=args.days, edge=args.edge)
        study_end = prices["close"].index[-1] + pd.Timedelta(days=1)
    else:
        if args.source == "arctic":
            from .reddit_data import load_reddit
            posts = load_reddit(args.subreddits, args.start, args.end, cache / "reddit", args.comments)
        else:
            from .reddit_data import read_dump
            frames = []
            for f in args.dump_files:
                kind = "comment" if Path(f).name.startswith("RC") or "comment" in Path(f).name else "post"
                frames.append(read_dump(f, kind, args.subreddits, args.start, args.end))
            posts = pd.concat(frames, ignore_index=True)
        prices = fetch_prices(args.tickers, args.start, args.end, cache / "prices")
        keep = [t for t in args.tickers if t in prices["close"].columns]
        prices = {k: v[keep] for k, v in prices.items()}
        study_end = pd.Timestamp(args.end)
    close = prices["close"]
    tickers = list(close.columns)
    print(f"      {len(posts):,} items, {len(close)} trading days, {len(tickers)} tickers")

    panel, mentions = build_panel(posts, prices, tickers, args.scorer, args.execution, args.cutoff_minutes)
    extra = []
    if args.attention and args.source != "synthetic":
        from . import attention as att
        if "wiki" in args.attention:
            print("      fetching Wikipedia page views ...")
            raw = att.fetch_wikipedia(tickers, args.start, args.end, cache / "attention")
            panel = panel.merge(att.attention_features(raw, "wiki_views", close.index, "wiki",
                                                         execution=args.execution, cutoff_minutes=args.cutoff_minutes),
                                on=["date", "ticker"], how="left")
            extra.append("wiki_z")
        if "trends" in args.attention:
            print("      fetching Google Trends (slow: Google rate-limits) ...")
            raw = att.fetch_trends(tickers, args.start, args.end, cache / "attention")
            panel = panel.merge(att.attention_features(raw, "trends", close.index, "trends",
                                                         execution=args.execution, cutoff_minutes=args.cutoff_minutes),
                                on=["date", "ticker"], how="left")
            extra.append("trends_z")
    # Prices were fetched with padding on both sides (rolling features need history,
    # the last day needs a next-day return); trim the panel back to the study period.
    study_start = pd.Timestamp(args.start) if args.source != "synthetic" else close.index[0]
    panel = panel[(panel["date"] >= study_start) & (panel["date"] < study_end)].reset_index(drop=True)
    panel.to_csv(out / "panel.csv.gz", index=False)
    # Statistical tests need a realised return. The backtest does NOT drop missing
    # returns (that would tell it in advance which names can be traded tomorrow).
    labelled = panel.dropna(subset=["next_ret"])

    cfg = BacktestConfig(cost_bps=args.cost_bps, train_days=args.train_days, test_days=args.test_days)
    signals = cfg.candidate_signals + ["mentions"] + extra

    # ---- 2. split --------------------------------------------------------
    dates = np.sort(panel["date"].unique())
    # --holdout 0 treats the whole period as development data.
    cut_i = int(len(dates) * (1 - args.holdout))
    cut = dates[cut_i] if cut_i < len(dates) else dates[-1] + np.timedelta64(1, "D")
    dev_panel, hold_panel = panel[panel["date"] < cut], panel[panel["date"] >= cut]
    ins, hold = labelled[labelled["date"] < cut], labelled[labelled["date"] >= cut]
    print(f"[4/6] developing on {dev_panel['date'].nunique()} days; "
          f"{hold_panel['date'].nunique()} days from {pd.Timestamp(cut).date()} are locked"
          + (" (UNLOCKED with --final)" if args.final else ""))

    per_tkr = analysis.per_ticker_tests(ins, signals)
    per_tkr.to_csv(out / "per_ticker_tests.csv", index=False)
    ic_next = analysis.ic_summary(ins, signals, "next_ret")
    ic_same = analysis.ic_summary(ins, signals, "ret")
    best = ic_next.loc[ic_next["mean_ic"].abs().idxmax(), "signal"] if not ic_next.empty else signals[0]
    granger = analysis.granger_tests(ins, best)
    fm_cols = ["sent_mean", "mentions_z"] + extra
    fm_ins = analysis.fama_macbeth(ins, fm_cols)

    # ---- 3. backtest (development period only) ----------------------------
    print("[5/6] walk-forward backtest ...")
    plan = backtest.walk_forward_plan(dev_panel, cfg)
    wf = backtest.run_rule(dev_panel, plan, cfg, args.execution)
    wf_metrics = {"net": backtest.metrics(wf["net"]), "gross": backtest.metrics(wf["gross"])} if len(wf) else {}
    if len(wf):
        wf.to_csv(out / "walk_forward_pnl.csv")
        avg_turnover = wf["turnover"].mean()
    else:
        avg_turnover = float("nan")
    cost_rows = []
    if len(wf):
        for bps in (0, 2, 5, 10, 20, 50):
            net = wf["gross"] - wf["turnover"] * bps / 1e4
            m = backtest.metrics(net)
            cost_rows.append({"cost_bps": bps, "ann_return": m["ann_return"], "sharpe": m["sharpe"],
                              "max_drawdown": m["max_drawdown"]})
    cost_table = pd.DataFrame(cost_rows)
    placebo = backtest.placebo_sharpes(dev_panel, plan, cfg, n=args.placebos, execution=args.execution) if len(wf) and args.placebos else np.array([])
    fixed_rows = []
    for s in cfg.candidate_signals:
        r = backtest.run_rule(dev_panel, backtest.fixed_plan(dev_panel, s), cfg, args.execution)
        if len(r):
            fixed_rows.append({"signal": s, **{f"gross_{k}": v for k, v in backtest.metrics(r["gross"]).items() if k in ("sharpe", "ann_return")},
                               **{f"net_{k}": v for k, v in backtest.metrics(r["net"]).items() if k in ("sharpe", "ann_return", "max_drawdown")}})
    fixed = pd.DataFrame(fixed_rows)

    # Where did the hindsight P&L come from? Attribution for the best fixed signal,
    # and every fixed signal again without the two biggest meme stocks.
    print("      attribution, model ladder, event study ...")
    attr_sig = fixed.loc[fixed["gross_sharpe"].idxmax(), "signal"] if not fixed.empty else None
    attr = {}
    if attr_sig:
        contribs = []
        backtest.run_rule(dev_panel, backtest.fixed_plan(dev_panel, attr_sig), cfg, args.execution, contribs)
        attr = backtest.attribution(contribs)
    memes = [t for t in ("GME", "AMC") if t in tickers]
    no_meme_rows = []
    if memes:
        dp = dev_panel[~dev_panel["ticker"].isin(memes)]
        for s_ in cfg.candidate_signals:
            r = backtest.run_rule(dp, backtest.fixed_plan(dp, s_), cfg, args.execution)
            if len(r):
                g, n_ = backtest.metrics(r["gross"]), backtest.metrics(r["net"])
                no_meme_rows.append({"signal": s_, "gross_ann_return": g["ann_return"], "gross_sharpe": g["sharpe"],
                                     "net_ann_return": n_["ann_return"], "net_sharpe": n_["sharpe"]})
    no_meme = pd.DataFrame(no_meme_rows)

    # Model ladder: does Reddit add to market data, for direction and for size of move?
    has_market = "ret_5d" in dev_panel.columns
    lad = (run_ladder(dev_panel, ["next_xret"] + VOL_TARGETS, extra, cfg.train_days, cfg.test_days)
           if has_market else pd.DataFrame())
    if not lad.empty:
        lad.to_csv(out / "model_ladder.csv", index=False)

    # Extreme-attention event study (development period).
    ev_table, ev_summary = event_study(dev_panel) if has_market else (pd.DataFrame(), pd.DataFrame())
    if len(ev_table):
        ev_table.to_csv(out / "events.csv", index=False)

    # ---- 4. locked hold-out ------------------------------------------------
    if args.final:
        ic_hold = analysis.ic_summary(hold, signals, "next_ret")
        fm_hold = analysis.fama_macbeth(hold, fm_cols)
        full_plan = backtest.walk_forward_plan(panel, cfg)       # training may use dev days
        wf_hold = backtest.run_rule(panel, full_plan[full_plan.index >= cut], cfg, args.execution)
        hold_metrics = {"net": backtest.metrics(wf_hold["net"]), "gross": backtest.metrics(wf_hold["gross"])} if len(wf_hold) else {}
        final_section = f"""Evaluated once with `--final`. Everything above was decided without it.

Next-day IC on the hold-out:

{fmt(ic_hold)}

Sentiment vs attention on the hold-out (Fama-MacBeth):

{fmt(fm_hold)}

Walk-forward backtest on the hold-out days:

```
{json.dumps(hold_metrics, indent=2, default=lambda x: round(float(x), 4))}
```
"""
    else:
        final_section = (f"**Locked.** The {hold_panel['date'].nunique()} days from {pd.Timestamp(cut).date()} "
                         "have not been looked at. Run once with `--final` when development is finished.")

    # ---- 5. report -------------------------------------------------------
    print("[6/6] writing report ...")
    _plot(wf, out)
    sig_bh = per_tkr[per_tkr["q_bh"] < 0.05] if not per_tkr.empty else per_tkr
    raw_sig = int((per_tkr["p"] < 0.05).sum()) if not per_tkr.empty else 0
    real_sharpe = wf_metrics.get("net", {}).get("sharpe", np.nan)
    pct_beaten = float(np.mean(placebo < real_sharpe)) if len(placebo) else np.nan
    exec_text = ("order in before today's close, exit at tomorrow's close" if args.execution == "moc"
                 else "buy at tomorrow's open, sell at tomorrow's close")

    report = f"""# Results: `{name}`

Source: **{args.source}**{f" (planted edge = {args.edge})" if args.source == "synthetic" else ""}. Scorer: **{args.scorer}**.
Execution: **{args.execution}** ({exec_text}); posts count only if written
{args.cutoff_minutes} minutes before {"that day's close" if args.execution == "moc" else "the next day's open (overnight posts included)"}
(NYSE calendar, early closes included).
{len(posts):,} posts/comments, {len(mentions):,} ticker mentions, {len(tickers)} tickers,
{len(dates)} trading days. {f"Development period ends {pd.Timestamp(cut).date()}; the rest is locked." if args.holdout > 0 else "The whole period is development data (no hold-out)."}

All sections except the last use the development period only.

## 1. The trap: same-day vs next-day

Same-day information coefficient (sentiment today vs return today). This is
usually large, because **price moves sentiment**. It is not tradable.

{fmt(ic_same)}

Next-day IC (signal today vs the return a position opened today earns). This is what matters.

{fmt(ic_next)}

## 2. Per-ticker tests and multiple comparisons

{len(per_tkr)} (ticker, signal) tests. **{raw_sig}** have raw p < 0.05
(about {0.05 * len(per_tkr):.1f} would by pure chance). After Benjamini-Hochberg
correction, **{len(sig_bh)}** survive at q < 0.05.

{fmt(per_tkr, 15)}

## 3. Granger causality for `{best}` (best development-period signal)

{fmt(granger, 10)}

## 4. Does Reddit sentiment add anything beyond attention?

Daily cross-sectional regression of tomorrow's return rank on all of these at
once (Fama-MacBeth). Each coefficient is that signal's effect *holding the others
fixed*. If `sent_mean` stays significant next to the attention measures, Reddit
tone carries information that plain attention doesn't.

{fmt(fm_ins)}

## 5. Walk-forward backtest

Long top {cfg.quantile:.0%} / short bottom {cfg.quantile:.0%}, daily rebalance,
{cfg.cost_bps:g} bps cost per unit turnover, train {cfg.train_days} days (purged {cfg.purge_days} day) / trade {cfg.test_days} days.
Average daily turnover: {avg_turnover:.2f} (1.0 = replacing half the book every day).

```
{json.dumps(wf_metrics, indent=2, default=lambda x: round(float(x), 4))}
```

Signals chosen per block: {plan["signal"].value_counts().to_dict() if len(plan) else {}}

Cost sensitivity (same trades, different cost per unit of turnover):

{fmt(cost_table)}

Placebo (signal shuffled across tickers each day, {len(placebo)} runs): real net Sharpe
{real_sharpe:.2f} beats **{pct_beaten:.0%}** of placebo runs
(placebo median {np.nanmedian(placebo) if len(placebo) else float("nan"):.2f},
95th pct {np.nanpercentile(placebo, 95) if len(placebo) else float("nan"):.2f}).

![equity](equity.png)

## 6. For comparison: each signal traded for the whole development period (hindsight, optimistic)

{fmt(fixed)}

## 7. Where the hindsight P&L came from

Attribution for the fixed `{attr_sig}` strategy above (gross, development period).
Total gross P&L {attr.get("total", float("nan")):.3f}; the best 10 of {attr.get("n_days", 0)} days
contributed **{attr.get("top_days_share", float("nan")):.0%}** of it.

{fmt(attr.get("by_side"))}

Top and bottom tickers:

{fmt(pd.concat([attr["by_ticker"].head(5), attr["by_ticker"].tail(5)]) if attr else None)}

Every fixed signal again **without {", ".join(memes) or "meme stocks"}**:

{fmt(no_meme)}

## 8. Does Reddit add to market data? (model ladder)

Walk-forward ridge on daily ranks, refit every {cfg.test_days} days on the previous
{cfg.train_days}. `mean_ic` is the out-of-sample rank correlation of predictions with the
target. `ic_vs_M1` is the improvement over the market-only model on the same days, with
a Newey-West t-stat. Targets: `next_xret` market-adjusted next-day return;
`next_absret` size of tomorrow's move; `next_range` tomorrow's high-low range;
`next_abnvol` tomorrow's volume vs its 20-day norm.

{fmt(lad)}

## 9. Extreme-attention events

Event: `mentions_z >= 3` and at least 20 mentions, no repeat within 5 days.
{len(ev_table)} events. Outcomes are event minus the same ticker's non-event average
(same prior-move bucket); 95% intervals from a bootstrap over calendar months.

{fmt(ev_summary[ev_summary["group"] == "all events"]) if not ev_summary.empty else "_(none)_"}

By prior 5-day move and tone (intervals only for groups with 10+ events across 4+ months):

{fmt(ev_summary[(ev_summary["group"] != "all events") & ev_summary["outcome"].isin(["fwd_xret_1", "fwd_xret_5", "fwd_xret_20", "next_absret"])]) if not ev_summary.empty else "_(none)_"}

## 10. Locked hold-out

{final_section}
"""
    (out / "report.md").write_text(report)
    print(f"done -> {out/'report.md'}")
    return out


def _plot(wf: pd.DataFrame, out: Path):
    if wf is None or wf.empty:
        return
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.plot((1 + wf["gross"]).cumprod(), label="before costs", color="#888888")
    ax.plot((1 + wf["net"]).cumprod(), label="after costs", color="#2a6fdb")
    ax.axhline(1, color="black", lw=0.5)
    ax.set_title("Walk-forward long/short equity (out of sample)")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(out / "equity.png", dpi=120)
    plt.close(fig)


if __name__ == "__main__":
    main()
