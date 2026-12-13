"""detect_dialect on AOC-ALDi: sentences where all annotators agreed, labels
msa / egyptian / gulf. validation = dev (tuning), test = hidden (report only)."""

from __future__ import annotations

import ast
from collections import Counter

from bench.data import load
from nass_mcp.dialect import detect_dialect

LABELS = ("msa", "egyptian", "gulf")


def rows(split: str) -> list[tuple[str, str]]:
    out = []
    for r in load(f"aoc_{split}"):
        if r["same_label"] != "True":
            continue
        label = ast.literal_eval(r["dialect"])[0]
        if label in LABELS and r["sentence"]:
            out.append((r["sentence"], label))
    return out


def f1s(gold: list[str], pred: list[str]) -> dict:
    res = {}
    for c in LABELS:
        tp = sum(g == p == c for g, p in zip(gold, pred, strict=True))
        fp = sum(p == c != g for g, p in zip(gold, pred, strict=True))
        fn = sum(g == c != p for g, p in zip(gold, pred, strict=True))
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        res[c] = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    res["macro_f1"] = sum(res[c] for c in LABELS) / 3
    res["accuracy"] = sum(g == p for g, p in zip(gold, pred, strict=True)) / len(gold)
    return res


def run(split: str) -> dict:
    data = rows(split)
    gold = [g for _, g in data]
    pred = [detect_dialect(t)["dialect"] for t, _ in data]
    majority = Counter(gold).most_common(1)[0][0]
    return {
        "n": len(data),
        "counts": dict(Counter(gold)),
        "rules": {k: round(v, 3) for k, v in f1s(gold, pred).items()},
        "majority_baseline": {k: round(v, 3) for k, v in f1s(gold, [majority] * len(gold)).items()},
    }


if __name__ == "__main__":
    import sys

    print(run(sys.argv[1] if len(sys.argv) > 1 else "validation"))
