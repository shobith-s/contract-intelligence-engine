"""Baseline BM25 lexical retriever."""

from __future__ import annotations

import re

from rank_bm25 import BM25Okapi

from contract_engine.schemas import RetrievedChunk, TextChunk

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def _tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


class BM25Retriever:
    """In-memory BM25 retriever over a single contract's chunks."""

    def __init__(self, chunks: list[TextChunk]) -> None:
        self._chunks = chunks
        tokenized = [_tokenize(c.text) for c in chunks]
        self._bm25 = BM25Okapi(tokenized) if chunks else None

    def retrieve(self, query: str, top_k: int = 5) -> list[RetrievedChunk]:
        """Return top-k chunks ranked by BM25 score."""
        if not self._chunks or self._bm25 is None or top_k <= 0:
            return []

        tokens = _tokenize(query)
        scores = self._bm25.get_scores(tokens)
        ranked_indices = sorted(
            range(len(scores)),
            key=lambda i: float(scores[i]),
            reverse=True,
        )[:top_k]

        return [
            RetrievedChunk(chunk=self._chunks[i], score=float(scores[i]))
            for i in ranked_indices
        ]
