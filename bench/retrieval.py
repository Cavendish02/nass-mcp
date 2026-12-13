"""Ablation of the search pipeline on ARCD (validation): each question must
retrieve its own paragraph out of all 234 paragraphs. Shows what each
normalization step buys, on data nobody here wrote."""

from __future__ import annotations

from bench.data import load
from nass_mcp.search import Index

VARIANTS = {
    "raw tokens": dict(norm=False, stem=False, stopwords=False),
    "+ normalize": dict(norm=True, stem=False, stopwords=False),
    "+ stopwords": dict(norm=True, stem=False, stopwords=True),
    "+ prefix stripping (shipped)": dict(norm=True, stem=True, stopwords=True),
}


def run() -> dict:
    rows = load("arcd_validation")
    contexts = sorted({r["context"] for r in rows})
    docs = [(str(i), c) for i, c in enumerate(contexts)]
    gold = [str(contexts.index(r["context"])) for r in rows]
    out = {"n_questions": len(rows), "n_paragraphs": len(contexts)}
    for name, tok in VARIANTS.items():
        index = Index(docs, **tok)
        hits5 = mrr = 0.0
        for r, g in zip(rows, gold, strict=True):
            ranked = [h["file"] for h in index.search(r["question"], k=10)]
            hits5 += g in ranked[:5]
            mrr += 1 / (ranked.index(g) + 1) if g in ranked else 0
        out[name] = {"recall@5": round(hits5 / len(rows), 3), "mrr@10": round(mrr / len(rows), 3)}
    return out


if __name__ == "__main__":
    print(run())
