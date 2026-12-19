"""Download several years of posts from Arctic Shift into data/reddit/.

Work is split into one-week parts (data/reddit/parts/), so a run that's
stopped part-way loses at most a week per worker. When every week of a
subreddit-month is present, they're joined into the month file that
`redsent.run --source arctic` reads. Safe to stop and restart any time.

    python scripts/download_history.py 2023 2022 2019 2020 2021
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from redsent.config import DEFAULT_SUBREDDITS  # noqa: E402
from redsent.reddit_data import fetch_arctic_shift  # noqa: E402

CACHE = Path("data/reddit")
PARTS = CACHE / "parts"


def months(year: int):
    starts = pd.date_range(f"{year}-01-01", f"{year + 1}-01-01", freq="MS")
    return [(a, b) for a, b in zip(starts[:-1], starts[1:])]


def weeks(a: pd.Timestamp, b: pd.Timestamp):
    edges = list(pd.date_range(a, b, freq="7D")) + [b]
    edges = sorted(set(edges))
    return [(x.strftime("%Y-%m-%d"), y.strftime("%Y-%m-%d")) for x, y in zip(edges[:-1], edges[1:])]


def month_file(sub, a, b):
    return CACHE / f"{sub}_post_{a:%Y-%m-%d}_{b:%Y-%m-%d}.csv.gz"


def part_file(sub, a, b):
    return PARTS / f"{sub}_{a}_{b}.csv.gz"


def fetch_part(args):
    sub, a, b = args
    f = part_file(sub, a, b)
    if f.exists():
        return
    try:
        df = fetch_arctic_shift(sub, a, b, kind="post")
    except Exception as e:  # one bad week shouldn't stop the rest; rerun to retry it
        print(f"FAILED r/{sub} {a}: {e}", flush=True)
        return
    tmp = f.with_suffix(".tmp")
    df.to_csv(tmp, index=False, compression="gzip")
    tmp.rename(f)
    print(f"r/{sub} {a}: {len(df):,}", flush=True)


def assemble(sub, a, b):
    out = month_file(sub, a, b)
    if out.exists():
        return True
    parts = [part_file(sub, x, y) for x, y in weeks(a, b)]
    if not all(p.exists() for p in parts):
        return False
    df = pd.concat([pd.read_csv(p, keep_default_na=False) for p in parts]).drop_duplicates("id")
    df.to_csv(out, index=False, compression="gzip")
    for p in parts:
        p.unlink()
    print(f"== r/{sub} {a:%Y-%m}: {len(df):,} posts", flush=True)
    return True


if __name__ == "__main__":
    PARTS.mkdir(parents=True, exist_ok=True)
    years = [int(y) for y in sys.argv[1:]] or [2025]
    todo = [(s, a, b) for y in years for (a, b) in months(y) for s in DEFAULT_SUBREDDITS
            if not month_file(s, a, b).exists()]
    jobs = [(s, x, y) for (s, a, b) in todo for (x, y) in weeks(a, b)]
    for s, a, b in todo:          # months whose parts all exist from an earlier run
        assemble(s, a, b)
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i, _ in enumerate(pool.map(fetch_part, jobs)):
            if i % 4 == 3:        # join finished months as we go
                for s, a, b in todo:
                    assemble(s, a, b)
    done = sum(assemble(s, a, b) for s, a, b in todo)
    print(f"{done} of {len(todo)} subreddit-months complete", flush=True)
