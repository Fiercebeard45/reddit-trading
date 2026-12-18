"""Default settings for the pipeline. Override any of these from the command line."""

from dataclasses import dataclass, field

DEFAULT_SUBREDDITS = ["wallstreetbets", "stocks", "investing"]

# The universe of tickers we look for. Keeping a fixed, liquid universe avoids
# two problems: penny stocks with huge spreads, and false matches on random
# capitalised words. Extend it as you like.
DEFAULT_TICKERS = [
    "AAPL", "MSFT", "NVDA", "AMD", "TSLA", "AMZN", "GOOGL", "META", "NFLX", "INTC",
    "PLTR", "GME", "AMC", "SOFI", "BABA", "DIS", "BA", "F", "NIO", "COIN",
    "SPY", "QQQ", "UBER", "PYPL", "SNAP", "RIVN", "LCID", "SMCI", "ARM", "MU",
]

# Tickers that are also everyday words. We only count these when written as a
# cashtag ($F, $ALL), never as a bare word.
AMBIGUOUS_TICKERS = {
    "F", "A", "ALL", "IT", "ON", "ARE", "CAN", "FOR", "NOW", "ONE", "SO", "BE", "DD",
    "GO", "HAS", "OR", "RUN", "SEE", "TWO", "WELL", "YOU", "ANY", "BIG", "CEO", "EV",
    "AI", "OPEN", "LOVE", "REAL", "MAIN", "ARM", "MU", "BA", "DIS", "SNAP", "COIN",
}

# Company names and nicknames that map to a ticker (matched case-insensitively).
COMPANY_ALIASES = {
    "apple": "AAPL", "microsoft": "MSFT", "nvidia": "NVDA", "tesla": "TSLA",
    "amazon": "AMZN", "google": "GOOGL", "alphabet": "GOOGL", "facebook": "META",
    "netflix": "NFLX", "intel": "INTC", "palantir": "PLTR", "gamestop": "GME",
    "disney": "DIS", "boeing": "BA", "coinbase": "COIN", "paypal": "PYPL",
    "rivian": "RIVN", "lucid": "LCID", "supermicro": "SMCI", "micron": "MU",
    "alibaba": "BABA", "snapchat": "SNAP",
}


@dataclass
class BacktestConfig:
    quantile: float = 0.2          # long the top 20%, short the bottom 20%
    cost_bps: float = 10.0         # cost per unit of turnover, in basis points (1 bp = 0.01%)
    train_days: int = 120          # walk-forward: days used to choose the signal
    test_days: int = 20            # walk-forward: days traded before re-choosing
    min_names: int = 5             # skip a day if fewer tickers than this have a signal
    purge_days: int = 1            # gap between training labels and the first traded day
    min_ic_days: int = 20          # a candidate needs at least this many daily ICs in training
    candidate_signals: list = field(default_factory=lambda: [
        # sent_weighted is left out on purpose: it uses archived upvote counts that
        # weren't visible at decision time (look-ahead).
        "sent_mean", "sent_change", "mentions_z", "attention_x_sent",
    ])
