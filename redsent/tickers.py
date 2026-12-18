"""Find which tickers a post talks about.

Rules (in order of confidence):
  1. Cashtags: "$TSLA" always counts, if TSLA is in our universe.
  2. Bare uppercase words: "TSLA" counts, unless the ticker is also a common word
     (F, ALL, IT, ...). Those need the $ to count.
  3. Company names: "tesla", "nvidia" map to their tickers.
"""

from __future__ import annotations

import re

from .config import AMBIGUOUS_TICKERS, COMPANY_ALIASES

CASHTAG = re.compile(r"\$([A-Za-z]{1,5})\b")
BARE = re.compile(r"(?<![$\w])([A-Z]{2,5})\b")


class TickerTagger:
    def __init__(self, universe: list[str], aliases: dict[str, str] | None = None,
                 ambiguous: set[str] | None = None):
        self.universe = {t.upper() for t in universe}
        self.ambiguous = AMBIGUOUS_TICKERS if ambiguous is None else ambiguous
        aliases = COMPANY_ALIASES if aliases is None else aliases
        self.aliases = {k: v for k, v in aliases.items() if v in self.universe}
        self.alias_re = (
            re.compile(r"\b(" + "|".join(map(re.escape, self.aliases)) + r")\b", re.I)
            if self.aliases else None
        )

    def tag(self, text: str) -> set[str]:
        if not text:
            return set()
        found = {m.upper() for m in CASHTAG.findall(text)} & self.universe
        for m in BARE.findall(text):
            if m in self.universe and m not in self.ambiguous:
                found.add(m)
        if self.alias_re:
            found |= {self.aliases[m.lower()] for m in self.alias_re.findall(text)}
        return found
