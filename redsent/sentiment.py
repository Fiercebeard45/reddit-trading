"""Score the sentiment of a piece of text on a scale from -1 (bearish) to +1 (bullish).

Two scorers:
  * "vader"   - a fast word-list model. We add Reddit trading slang to its
                dictionary ("moon", "puts", "bagholder"...). Runs anywhere, no GPU.
  * "finbert" - a BERT model fine-tuned on financial news (ProsusAI/finbert).
                Better on formal text, slower, and needs `pip install transformers torch`
                plus a one-time model download from huggingface.co.

Neither is great at sarcasm, which r/wallstreetbets is full of. That noise is one
reason the daily *average* over many posts is more useful than any single score.
"""

from __future__ import annotations

import numpy as np

# Words VADER doesn't know or gets wrong in a trading context. Values are on
# VADER's -4..+4 scale.
WSB_LEXICON = {
    "moon": 3.0, "mooning": 3.0, "rocket": 2.5, "🚀": 2.5, "tendies": 2.5,
    "bullish": 2.5, "bull": 1.5, "calls": 1.5, "long": 1.0, "buy": 1.5, "buying": 1.5,
    "undervalued": 2.0, "breakout": 2.0, "squeeze": 1.5, "rip": 0.0, "diamond": 1.5,
    "bearish": -2.5, "bear": -1.5, "puts": -1.5, "short": -1.0, "sell": -1.5,
    "selling": -1.5, "overvalued": -2.0, "bagholder": -2.5, "bagholding": -2.5,
    "dump": -2.5, "dumping": -2.5, "crash": -3.0, "tank": -2.5, "tanking": -2.5,
    "rugpull": -3.0, "bankrupt": -3.0, "dilution": -2.0, "guh": -2.5, "drilling": -2.0,
}


class VaderScorer:
    name = "vader"

    def __init__(self):
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

        self.sia = SentimentIntensityAnalyzer()
        self.sia.lexicon.update(WSB_LEXICON)

    def score(self, texts: list[str]) -> np.ndarray:
        return np.array([self.sia.polarity_scores(t or "")["compound"] for t in texts])


class FinbertScorer:
    name = "finbert"

    def __init__(self, model: str = "ProsusAI/finbert", batch_size: int = 32):
        from transformers import pipeline

        self.pipe = pipeline("text-classification", model=model, top_k=None, truncation=True)
        self.batch_size = batch_size

    def score(self, texts: list[str]) -> np.ndarray:
        out = self.pipe([t or "" for t in texts], batch_size=self.batch_size)
        # score = P(positive) - P(negative)
        res = []
        for labels in out:
            p = {d["label"].lower(): d["score"] for d in labels}
            res.append(p.get("positive", 0.0) - p.get("negative", 0.0))
        return np.array(res)


def get_scorer(name: str):
    if name == "vader":
        return VaderScorer()
    if name == "finbert":
        return FinbertScorer()
    raise ValueError(f"unknown scorer {name!r}")
