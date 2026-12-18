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


def test_trading_day_assignment_respects_close():
    days = pd.bdate_range("2024-01-01", periods=5)     # Mon 1 Jan .. Fri 5 Jan
    et = lambda s: pd.Timestamp(s, tz="America/New_York").tz_convert("UTC").timestamp()
    posts = pd.Series([
        et("2024-01-02 15:59"),   # before Tue close -> Tue
        et("2024-01-02 16:01"),   # after Tue close  -> Wed
        et("2024-01-06 12:00"),   # Saturday         -> beyond range -> NaT
        et("2023-12-31 12:00"),   # Sunday before    -> Mon
    ]).astype(int)
    got = assign_trading_day(posts, days)
    assert got.iloc[0] == pd.Timestamp("2024-01-02")
    assert got.iloc[1] == pd.Timestamp("2024-01-03")
    assert pd.isna(got.iloc[2])
    assert got.iloc[3] == pd.Timestamp("2024-01-01")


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
    posts, close = make_synthetic(tickers, days=250, edge=0.004, seed=1)
    panel, _ = build_panel(posts, close, tickers, "vader")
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
