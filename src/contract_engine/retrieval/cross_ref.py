"""Cross-reference and exception expander (Requirement R5)."""

from __future__ import annotations

import re

from contract_engine.retrieval.base import Retriever
from contract_engine.schemas import RetrievedChunk, TextChunk

# Matches references like "Section 8.2", "Section 12", "Article IV", "Article 4"
_REF_RE = re.compile(
    r"\b(?:Section|Article)\s+([0-9]+(?:\.[0-9]+)*|[IVXLC]+)\b",
    flags=re.IGNORECASE,
)


def extract_section_refs(text: str) -> list[str]:
    """Return unique normalized section/article identifiers referenced in text."""
    seen: set[str] = set()
    refs: list[str] = []
    for match in _REF_RE.finditer(text):
        full = match.group(0).strip()
        key = full.lower()
        if key not in seen:
            seen.add(key)
            refs.append(full)
    return refs


class CrossRefRetriever:
    """Wraps a base Retriever and pulls in referenced section chunks (R5)."""

    def __init__(
        self,
        base_retriever: Retriever,
        chunks: list[TextChunk],
        max_extra: int = 2,
    ) -> None:
        self._base = base_retriever
        self._chunks = chunks
        self._max_extra = max_extra

    def _find_matching_chunk(self, ref: str, exclude_ids: set[str]) -> TextChunk | None:
        ref_lower = ref.lower()
        # Extract the numeric/roman identifier, e.g. "8.2" or "iv"
        parts = ref_lower.split()
        target_num = parts[-1] if parts else ref_lower

        for chunk in self._chunks:
            if chunk.chunk_id in exclude_ids:
                continue
            sec = (chunk.section_title or "").lower()
            if ref_lower in sec or sec.startswith(f"{target_num}.") or sec.startswith(
                f"{target_num} "
            ):
                return chunk

        # Fallback: look for the heading at the start of a line inside chunk text
        line_re = re.compile(rf"^\s*(?:{re.escape(ref)}|{re.escape(target_num)}\.?)\b", re.I | re.M)
        for chunk in self._chunks:
            if chunk.chunk_id in exclude_ids:
                continue
            if line_re.search(chunk.text):
                return chunk
        return None

    def retrieve(self, query: str, top_k: int = 5) -> list[RetrievedChunk]:
        base_results = self._base.retrieve(query, top_k=top_k)
        seen_ids = {item.chunk.chunk_id for item in base_results}
        extras: list[RetrievedChunk] = []

        for item in base_results:
            for ref in extract_section_refs(item.chunk.text):
                if len(extras) >= self._max_extra:
                    break
                match = self._find_matching_chunk(ref, seen_ids)
                if match is not None:
                    seen_ids.add(match.chunk_id)
                    extras.append(RetrievedChunk(chunk=match, score=0.0))
            if len(extras) >= self._max_extra:
                break

        return base_results + extras
