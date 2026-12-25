"""Shared Retriever protocol so any retrieval strategy can plug into QA and eval."""

from __future__ import annotations

from typing import Protocol

from contract_engine.schemas import RetrievedChunk


class Retriever(Protocol):
    """Interface implemented by all single-contract retrievers."""

    def retrieve(self, query: str, top_k: int = 5) -> list[RetrievedChunk]:
        """Return up to ``top_k`` relevant chunks ordered by descending relevance."""
        ...
