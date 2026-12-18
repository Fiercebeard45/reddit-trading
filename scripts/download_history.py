"""Download several years of posts from Arctic Shift into data/reddit/, one
subreddit-month per file, in a chosen order. Safe to stop and restart: finished
months are skipped.

    python scripts/download_history.py 2025 2023 2022 2019 2020 2021
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from redsent.config import DEFAULT_SUBREDDITS  # noqa: E402
from redsent.reddit_data import fetch_arctic_shift  # noqa: E402

CACHE = Path("data/reddit")


def months(year: int):
    starts = pd.date_range(f"{year}-01-01", f"{year + 1}-01-01", freq="MS")
    return [(a.strftime("%Y-%m-%d"), b.strftime("%Y-%m-%d")) for a, b in zip(starts[:-1], starts[1:])]


def job(args):
    sub, a, b = args
    f = CACHE / f"{sub}_post_{a}_{b}.csv.gz"
    if f.exists():
        return
    df = fetch_arctic_shift(sub, a, b, kind="post")
    tmp = f.with_suffix(".tmp")
    df.to_csv(tmp, index=False, compression="gzip")
    tmp.rename(f)
    print(f"r/{sub} {a}: {len(df):,}", flush=True)


if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True)
    years = [int(y) for y in sys.argv[1:]] or [2025]
    jobs = [(s, a, b) for y in years for (a, b) in months(y) for s in DEFAULT_SUBREDDITS]
    def safe(args):
        # One bad month shouldn't kill the whole download; rerun the script to retry it.
        try:
            job(args)
        except Exception as e:
            print(f"FAILED r/{args[0]} {args[1]}: {e}", flush=True)

    with ThreadPoolExecutor(max_workers=4) as pool:
        for _ in pool.map(safe, jobs):
            pass
