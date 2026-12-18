"""Load Reddit posts and comments.

Three sources, all returning the same table with columns:
    id, subreddit, created_utc (int seconds), title, body, score, kind ("post"/"comment")

1. Arctic Shift API  - a free, public mirror of the community Reddit archive.
   Good for a few subreddits over a few months. No sign-up needed.
2. Local dump files  - the monthly .zst files from Academic Torrents / Arctic Shift.
   Best for years of history. Each file is newline-delimited JSON compressed with zstd.
3. Synthetic data    - see synthetic.py. Used for tests and offline demos.
"""

from __future__ import annotations

import io
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

ARCTIC_SHIFT = "https://arctic-shift.photon-reddit.com/api"
COLUMNS = ["id", "subreddit", "created_utc", "title", "body", "score", "kind"]


def _to_epoch(day: str) -> int:
    return int(datetime.fromisoformat(day).replace(tzinfo=timezone.utc).timestamp())


def _normalise(rec: dict, kind: str) -> dict:
    return {
        "id": rec.get("id"),
        "subreddit": (rec.get("subreddit") or "").lower(),
        "created_utc": int(float(rec.get("created_utc", 0))),
        "title": rec.get("title", "") if kind == "post" else "",
        "body": rec.get("selftext", "") if kind == "post" else rec.get("body", ""),
        "score": int(rec.get("score") or 0),
        "kind": kind,
    }


def fetch_arctic_shift(
    subreddit: str,
    start: str,
    end: str,
    kind: str = "post",
    page_size: int = 100,
    pause: float = 0.5,
    session: requests.Session | None = None,
) -> pd.DataFrame:
    """Page through the Arctic Shift search API, oldest first.

    kind="post" fetches submissions, kind="comment" fetches comments. Comments are
    10-50x more numerous than posts, so start with posts.
    """
    session = session or requests.Session()
    endpoint = f"{ARCTIC_SHIFT}/{'posts' if kind == 'post' else 'comments'}/search"
    fields = "id,subreddit,created_utc,score," + ("title,selftext" if kind == "post" else "body")
    after, before = _to_epoch(start), _to_epoch(end)
    rows: list[dict] = []
    while after < before:
        params = {
            "subreddit": subreddit, "after": after, "before": before,
            "limit": page_size, "sort": "asc", "fields": fields,
        }
        for attempt in range(5):
            try:
                resp = session.get(endpoint, params=params, timeout=60)
            except requests.exceptions.RequestException:
                # dropped connection, proxy reset, timeout: back off and retry
                time.sleep(2 ** attempt + 1)
                continue
            # 422 shows up occasionally under load; it succeeds on retry.
            if resp.status_code in (422, 429) or resp.status_code >= 500:
                time.sleep(2 ** attempt + 1)
                continue
            resp.raise_for_status()
            break
        else:
            raise RuntimeError(f"Arctic Shift kept failing for r/{subreddit} after={after}")
        batch = resp.json().get("data") or []
        if not batch:
            break
        rows.extend(_normalise(r, kind) for r in batch)
        newest = max(int(float(r["created_utc"])) for r in batch)
        if newest <= after:      # guard against an endless loop
            break
        after = newest
        time.sleep(pause)
    df = pd.DataFrame(rows, columns=COLUMNS)
    return df.drop_duplicates("id")


def read_dump(path: str | Path, kind: str, subreddits: list[str] | None = None,
              start: str | None = None, end: str | None = None) -> pd.DataFrame:
    """Read a monthly or per-subreddit .zst dump (or a plain .ndjson file).

    The dumps are big, so we stream them line by line and keep only what we need.
    Needs `pip install zstandard` for .zst files.
    """
    path = Path(path)
    keep = {s.lower() for s in subreddits} if subreddits else None
    lo = _to_epoch(start) if start else None
    hi = _to_epoch(end) if end else None

    if path.suffix == ".zst":
        import zstandard  # imported lazily: only needed for dumps

        raw = path.open("rb")
        # The dumps use a long window size, so max_window_size must be raised.
        reader = zstandard.ZstdDecompressor(max_window_size=2**31).stream_reader(raw)
        lines = io.TextIOWrapper(reader, encoding="utf-8", errors="ignore")
    else:
        lines = path.open(encoding="utf-8")

    rows = []
    with lines:
        for line in lines:
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if keep and (rec.get("subreddit") or "").lower() not in keep:
                continue
            t = int(float(rec.get("created_utc", 0)))
            if (lo and t < lo) or (hi and t >= hi):
                continue
            rows.append(_normalise(rec, kind))
    return pd.DataFrame(rows, columns=COLUMNS)


def _month_chunks(start: str, end: str) -> list[tuple[str, str]]:
    edges = list(pd.date_range(start, end, freq="MS").strftime("%Y-%m-%d"))
    edges = sorted(set([start, *edges, end]))
    return [(a, b) for a, b in zip(edges[:-1], edges[1:]) if a < b]


def load_reddit(subreddits: list[str], start: str, end: str, cache_dir: Path,
                include_comments: bool = False, workers: int = 3) -> pd.DataFrame:
    """Fetch from Arctic Shift one month at a time, caching each month to CSV.

    Re-runs only download months that aren't cached yet. A few months are fetched
    in parallel; keep `workers` small to be polite to a free service.
    """
    from concurrent.futures import ThreadPoolExecutor

    cache_dir.mkdir(parents=True, exist_ok=True)
    kinds = ["post", "comment"] if include_comments else ["post"]
    jobs = [(sub, kind, a, b) for sub in subreddits for kind in kinds for a, b in _month_chunks(start, end)]

    def one(job):
        sub, kind, a, b = job
        f = cache_dir / f"{sub}_{kind}_{a}_{b}.csv.gz"
        if f.exists():
            return pd.read_csv(f, keep_default_na=False)
        df = fetch_arctic_shift(sub, a, b, kind=kind)
        df.to_csv(f, index=False)
        print(f"  r/{sub} {kind}s {a} -> {b}: {len(df):,}", flush=True)
        return df

    with ThreadPoolExecutor(max_workers=workers) as pool:
        frames = list(pool.map(one, jobs))
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=COLUMNS)
