"""Buckwalter round trip on every Arabic word in the ARCD paragraphs.
This checks the implementation is lossless; it says nothing about how
readable the 'readable' scheme is (there is no gold set for that)."""

from __future__ import annotations

import re

from bench.data import load
from nass_mcp.translit import from_buckwalter, to_buckwalter

_AR_WORD = re.compile("[ء-ْٰٱ]+")


def run() -> dict:
    words = [w for r in load("arcd_validation") for w in _AR_WORD.findall(r["context"])]
    ok = sum(from_buckwalter(to_buckwalter(w)) == w for w in words)
    return {"n_words": len(words), "round_trip_exact": round(ok / len(words), 4)}


if __name__ == "__main__":
    print(run())
