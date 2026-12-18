import numpy as np
import pandas as pd
import pytest

from redsent import analysis, backtest
from redsent.config import BacktestConfig
from redsent.features import assign_trading_day, daily_features
from redsent.tickers import TickerTagger


def test_tagger_rules():
    t = TickerTagger(["TSLA", "F", "NVDA", "AAPL"])
    assert t.tag("$TSLA to the moon") == {"TSLA"}
    assert t.tag("TSLA puts") == {"TSLA"}
    assert t.tag("F this market") == set()          # ambiguous: needs a $
    assert t.tag("loading $F calls") == {"F"}
    assert t.tag("nvidia and Apple earnings") == {"NVDA", "AAPL"}
    assert t.tag("$XYZ is not in the universe") == set()


def test_trading_day_assignment_respects_cutoff():
    days = pd.bdate_range("2024-01-01", periods=5)     # Mon 1 Jan .. Fri 5 Jan
    et = lambda s: pd.Timestamp(s, tz="America/New_York").tz_convert("UTC").timestamp()
    posts = pd.Series([
        et("2024-01-02 15:29"),   # before Tue 3:30pm cutoff -> Tue
        et("2024-01-02 15:45"),   # after the cutoff, before close -> Wed
        et("2024-01-06 12:00"),   # Saturday         -> beyond range -> NaT
        et("2023-12-31 12:00"),   # Sunday before    -> Mon
    ]).astype(int)
    got = assign_trading_day(posts, days, cutoff_minutes=30)
    assert got.iloc[0] == pd.Timestamp("2024-01-02")
    assert got.iloc[1] == pd.Timestamp("2024-01-03")
    assert pd.isna(got.iloc[2])
    assert got.iloc[3] == pd.Timestamp("2024-01-01")


def test_early_close_uses_exchange_calendar():
    pytest.importorskip("exchange_calendars")
    days = pd.DatetimeIndex(["2024-11-29", "2024-12-02"])   # day after Thanksgiving closes at 1pm
    et = lambda s: pd.Timestamp(s, tz="America/New_York").tz_convert("UTC").timestamp()
    got = assign_trading_day(pd.Series([et("2024-11-29 12:15"), et("2024-11-29 12:45")]).astype(int), days, 30)
    assert got.tolist() == [pd.Timestamp("2024-11-29"), pd.Timestamp("2024-12-02")]


def test_multi_ticker_posts_are_scored_per_sentence():
    from redsent.features import explode_mentions
    t = TickerTagger(["NVDA", "AMD"])
    posts = pd.DataFrame({"title": ["NVDA is overvalued, selling it all."],
                          "body": ["Buying AMD instead, great products."]})
    m = explode_mentions(posts, t).set_index("ticker")["text"]
    assert "AMD" not in m["NVDA"] and "NVDA" not in m["AMD"]


def test_features_use_only_the_past():
    days = pd.bdate_range("2024-01-01", periods=40)
    counts = np.tile([1, 2, 3], 14)[:40]               # varying chatter so the std isn't zero
    m = pd.DataFrame({"date": days.repeat(counts), "ticker": "AAA", "sentiment": 0.1, "score": 1})
    f1 = daily_features(m, days, ["AAA"])
    # Add a giant spike on the last day: earlier z-scores must not change.
    spike = pd.DataFrame({"date": [days[-1]] * 200, "ticker": "AAA", "sentiment": 0.9, "score": 1})
    f2 = daily_features(pd.concat([m, spike]), days, ["AAA"])
    pd.testing.assert_series_equal(f1["mentions_z"].iloc[:-1], f2["mentions_z"].iloc[:-1])
    assert f2["mentions_z"].iloc[-1] > 5


def test_benjamini_hochberg_matches_statsmodels():
    from statsmodels.stats.multitest import multipletests
    p = np.array([0.001, 0.008, 0.039, 0.041, 0.042, 0.06, 0.074, 0.205, 0.212, 0.216])
    ours = analysis.benjamini_hochberg(p)
    theirs = multipletests(p, method="fdr_bh")[1]
    np.testing.assert_allclose(ours, theirs)


def test_tied_signals_dont_depend_on_sort_order():
    day = pd.DataFrame({"ticker": list("ABCDEF"), "s": [1.0, 2.0, 3.0, 3.0, 5.0, 6.0]})
    w = backtest.target_weights(day, "s", quantile=0.5, min_names=5)   # k = 3, C and D tie at the edge
    assert w["C"] == 0 and w["D"] == 0
    assert w.sum() == pytest.approx(0.0)


def test_weights_are_market_neutral():
    day = pd.DataFrame({"ticker": list("ABCDEFGHIJ"), "s": np.arange(10.0)})
    w = backtest.target_weights(day, "s", quantile=0.2, min_names=5)
    assert w.sum() == pytest.approx(0.0)
    assert w[w > 0].index.tolist() == ["I", "J"]
    assert w[w < 0].index.tolist() == ["A", "B"]


@pytest.fixture(scope="module")
def synthetic_panel():
    from redsent.run import build_panel
    from redsent.synthetic import make_synthetic
    tickers = ["AAPL", "MSFT", "NVDA", "AMD", "TSLA", "AMZN", "GOOGL", "META", "NFLX", "INTC"]
    posts, prices = make_synthetic(tickers, days=250, edge=0.004, seed=1)
    panel, _ = build_panel(posts, prices, tickers, "vader")
    return panel.dropna(subset=["next_ret"])


def test_pipeline_finds_planted_signal(synthetic_panel):
    ic = analysis.ic_summary(synthetic_panel, ["sent_mean"], "next_ret").iloc[0]
    assert ic["mean_ic"] > 0 and ic["p"] < 0.01


def test_walk_forward_never_trades_training_days(synthetic_panel):
    cfg = BacktestConfig(train_days=60, test_days=20, cost_bps=0)
    plan = backtest.walk_forward_plan(synthetic_panel, cfg)
    dates = np.sort(synthetic_panel["date"].unique())
    assert plan.index.min() == dates[60]
    pnl = backtest.run_rule(synthetic_panel, plan, cfg)
    assert backtest.metrics(pnl["gross"])["sharpe"] > 0


def test_future_returns_dont_change_earlier_decisions(synthetic_panel):
    cfg = BacktestConfig(train_days=60, test_days=20, cost_bps=0)
    dates = np.sort(synthetic_panel["date"].unique())
    k = 100                                  # a block starts here (60 + 2*20)
    plan_a = backtest.walk_forward_plan(synthetic_panel, cfg)
    scrambled = synthetic_panel.copy()
    late = scrambled["date"] >= dates[k - cfg.purge_days]   # labels not yet known at dates[k]
    rng = np.random.default_rng(0)
    scrambled.loc[late, "next_ret"] = rng.normal(0, 0.05, late.sum())
    plan_b = backtest.walk_forward_plan(scrambled, cfg)
    early = plan_a.index <= dates[k]
    pd.testing.assert_frame_equal(plan_a[early], plan_b[plan_b.index <= dates[k]])


def test_attention_day_maps_to_next_trading_day():
    from redsent.attention import attention_features
    days = pd.bdate_range("2024-01-01", periods=40)
    raw = pd.DataFrame({"day": pd.date_range("2024-01-01", periods=50), "ticker": "AAA",
                        "views": np.tile([100, 200, 300], 17)[:50]})
    a = attention_features(raw, "views", days, "wiki").dropna()
    # Monday 8 Jan (UTC) ends after Monday's close, so it belongs to Tuesday 9 Jan.
    assert pd.Timestamp("2024-01-08") not in set(a["date"]) or a["date"].min() > pd.Timestamp("2024-01-08")
    raw2 = raw.copy()
    raw2.loc[raw2["day"] == "2024-01-22", "views"] = 10**6     # spike on Monday 22 Jan
    b = attention_features(raw2, "views", days, "wiki").set_index("date")["wiki_z"]
    assert b[pd.Timestamp("2024-01-23")] > 5                # shows up Tuesday
    assert b[pd.Timestamp("2024-01-22")] < 5                # not Monday


def test_next_open_pays_full_round_trip_every_day():
    dates = pd.bdate_range("2024-01-01", periods=3)
    panel = pd.DataFrame({"date": dates.repeat(4), "ticker": list("ABCD") * 3,
                          "s": [1.0, 2.0, 3.0, 4.0] * 3, "next_ret": 0.0})
    cfg = BacktestConfig(quantile=0.25, min_names=4, cost_bps=10)
    plan = backtest.fixed_plan(panel, "s")
    moc = backtest.run_rule(panel, plan, cfg, "moc")
    nxo = backtest.run_rule(panel, plan, cfg, "next_open")
    # Same book every day: holding overnight costs nothing after day 1,
    # but opening and closing it every day costs 2x the book each day.
    assert moc["turnover"].iloc[1:].sum() == pytest.approx(0.0)
    assert nxo["turnover"].tolist() == pytest.approx([2.0, 2.0, 2.0])


def test_next_open_counts_overnight_posts():
    days = pd.bdate_range("2024-01-01", periods=5)          # Mon .. Fri
    et = lambda s: pd.Timestamp(s, tz="America/New_York").tz_convert("UTC").timestamp()
    posts = pd.Series([et("2024-01-02 20:00"), et("2024-01-03 08:45"), et("2024-01-03 09:15")]).astype(int)
    got = assign_trading_day(posts, days, cutoff_minutes=30, execution="next_open")
    # Row "Tue" trades Wed open->close; Tue evening and Wed 8:45am posts count for it.
    assert got.tolist()[:2] == [pd.Timestamp("2024-01-02")] * 2
    assert got.iloc[2] == pd.Timestamp("2024-01-03")      # after the 9:00 cutoff -> next row


def test_events_are_deduplicated():
    from redsent.events import find_events
    d = pd.bdate_range("2024-01-01", periods=30)
    p = pd.DataFrame({"date": d, "ticker": "A", "mentions": 50, "mentions_z": 0.0})
    p.loc[[10, 11, 13, 20], "mentions_z"] = 4.0
    ev = find_events(p)
    assert ev.loc[ev["event"], "date"].tolist() == [d[10], d[20]]


def test_ladder_finds_attention_predicting_volume(synthetic_panel):
    # In the synthetic world volume rises with attention, so Reddit attention
    # should add to the market-only model for tomorrow's abnormal volume.
    from redsent.models import run_ladder
    res = run_ladder(synthetic_panel, ["next_abnvol"], [], 60, 20).set_index("model")
    assert res.loc["M2 +attention", "ic_vs_M1"] > 0
    assert res.loc["M2 +attention", "p_vs_M1"] < 0.01
