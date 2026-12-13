"""Arabic-aware BM25 search over a folder of .txt / .md files."""

from __future__ import annotations

from pathlib import Path

from .bm25 import BM25
from .normalize import tokenize

EXTS = {".txt", ".md"}
MAX_FILES = 5000
MAX_BYTES = 2_000_000
CHUNK_WORDS = 120


def _chunks(text: str, size: int = CHUNK_WORDS) -> list[str]:
    words = text.split()
    return [" ".join(words[i : i + size]) for i in range(0, len(words), size)] or [""]


def load_folder(folder: str | Path) -> list[tuple[str, str]]:
    root = Path(folder).expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"not a folder: {root}")
    docs: list[tuple[str, str]] = []
    files = [p for p in sorted(root.rglob("*")) if p.suffix.lower() in EXTS and p.is_file()]
    for p in files[:MAX_FILES]:
        if p.stat().st_size <= MAX_BYTES:
            text = p.read_text(encoding="utf-8", errors="replace")
            docs += [(str(p.relative_to(root)), c) for c in _chunks(text)]
    return docs


class Index:
    """BM25 over (name, text) chunks; build once, query many times."""

    def __init__(self, docs: list[tuple[str, str]], **tok):
        self.docs, self.tok = docs, tok
        self.bm25 = BM25([tokenize(text, **tok) for _, text in docs]) if docs else None

    def search(self, query: str, k: int = 5) -> list[dict]:
        if self.bm25 is None:
            return []
        return [
            {"file": self.docs[i][0], "score": round(s, 3), "snippet": self.docs[i][1][:300]}
            for i, s in self.bm25.top_k(tokenize(query, **self.tok), k)
        ]


def search_texts(docs: list[tuple[str, str]], query: str, k: int = 5, **tok) -> list[dict]:
    return Index(docs, **tok).search(query, k)


def search_folder(folder: str, query: str, k: int = 5) -> list[dict]:
    return search_texts(load_folder(folder), query, k)
