"""Download the public benchmark files (Hugging Face parquet exports) once."""

from __future__ import annotations

import os
import time
import urllib.request
from pathlib import Path

import pyarrow.parquet as pq

CACHE = Path(os.environ.get("NASS_BENCH_CACHE", Path(__file__).resolve().parent.parent / ".cache"))
BASE = "https://huggingface.co/api/datasets/{repo}/parquet/{config}/{split}/0.parquet"
FILES = {
    "aoc_validation": ("arbml/AOC_ALDi", "default", "validation"),
    "aoc_test": ("arbml/AOC_ALDi", "default", "test"),
    "arcd_validation": ("hsseinmz/arcd", "plain_text", "validation"),
}


def load(name: str) -> list[dict]:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"{name}.parquet"
    if not path.exists():
        repo, config, split = FILES[name]
        url = BASE.format(repo=repo, config=config, split=split)
        for attempt in range(5):
            try:
                urllib.request.urlretrieve(url, path)
                break
            except Exception:
                if attempt == 4:
                    raise
                time.sleep(3 * (attempt + 1))
    return pq.read_table(path).to_pylist()
